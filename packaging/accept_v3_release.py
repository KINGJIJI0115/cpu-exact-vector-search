"""Independently unpack and accept a complete v3 release; preserve logs and results."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ['archive', 'workdir', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--wheel-cache', type=Path, help='Optional external cache of the pinned software wheels; no workload data')
    ap.add_argument('--cpu', type=int, default=0)
    a = ap.parse_args(); work = a.workdir.resolve(); out = a.out.resolve()
    assert not work.exists() and not out.exists(), 'Fresh extraction and evidence directories required'
    work.mkdir(parents=True); out.mkdir(parents=True)
    with zipfile.ZipFile(a.archive) as z:
        assert len(z.namelist()) == len(set(z.namelist()))
        for info in z.infolist():
            assert (work / info.filename).resolve().is_relative_to(work), info.filename
            assert not info.filename.startswith(('/', '\\')) and '\\' not in info.filename
        z.extractall(work)
    assert not (work / 'baseline/.deps').exists()
    env = os.environ.copy(); env.pop('PYTHONPATH', None); env.pop('OPENBLAS_CORETYPE', None)
    env.update(PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    if a.wheel_cache:
        env.update(PIP_NO_INDEX='1', PIP_FIND_LINKS=str(a.wheel_cache.resolve()))
    steps = []

    def step(name, command, deps=False):
        e = dict(env)
        if deps:
            e['PYTHONPATH'] = str(work / 'baseline/.deps')
        started = time.perf_counter()
        with (out / (name + '.log')).open('w') as log:
            result = subprocess.run(list(map(str, command)), cwd=work, env=e, stdout=log, stderr=subprocess.STDOUT)
        row = dict(name=name, command=list(map(str, command)), exit_code=result.returncode, seconds=time.perf_counter() - started)
        steps.append(row); (out / 'steps.json').write_text(json.dumps(steps, indent=2) + '\n')
        print(json.dumps(row), flush=True)
        result.check_returncode()

    python = sys.executable
    step('manifest_before', [python, 'verify_bundle.py'])
    step('raw_workloads', [python, 'tools/verify_workloads.py'])
    step('importer_regression', [python, 'packaging/test_v3_packaging.py'])
    quick = work / 'results/acceptance-quick-v3'
    step('quick', ['bash', 'reproduce.sh', '--quick', '--cpu', a.cpu, '--out', quick])
    step('check_environment', ['bash', 'reproduce.sh', '--check-env'])
    # Exercise all preparation scripts with outbound socket/URL operations disabled.
    offline = """import runpy,socket,urllib.request
def denied(*args,**kwargs):raise RuntimeError('Network disabled for workload preparation acceptance')
socket.socket.connect=denied
socket.socket.connect_ex=denied
socket.create_connection=denied
urllib.request.urlopen=denied
for name in ['prepare_data.py','prepare_sift1m.py','prepare_glove.py']:
    runpy.run_path('baseline/'+name,run_name='__main__')
"""
    step('offline_prepare_all_workloads', [python, '-c', offline], deps=True)
    step('prepared_workloads', [python, 'tools/verify_workloads.py', '--prepared'])
    v3 = work / 'experiments/v3'; data = work / 'baseline/data'
    profile = v3 / 'runs/acceptance-selection.json'; cache = v3 / 'runs/.oracle_cache'
    configs = 'sift1m:1:10,glove25:8:10'
    common = [python, v3 / 'calibrate_integrated.py', '--data', data, '--profile', profile,
              '--oracle-cache', cache, '--configs', configs, '--cpu', a.cpu]
    cal = work / 'results/acceptance-calibration'; reuse = work / 'results/acceptance-reuse'
    step('two_config_calibration', common + ['--out', cal], deps=True)
    step('two_config_reuse', common + ['--out', reuse], deps=True)
    assert read(cal / 'SUCCESS.json')['newly_calibrated'] == 2
    assert read(reuse / 'SUCCESS.json')['reused'] == 2
    app = work / 'results/acceptance-application'; app.mkdir()
    for dataset, nq, method in [('sift1m', 1, 'faiss_sq8'), ('glove25', 8, 'faiss_blas')]:
        label = f'{dataset}_q{nq}_k10'
        evidence = v3 / 'evidence/round6-local-20261206/round6' / label
        for chosen in ['D', method]:
            target = app / (label + '-' + chosen)
            command = [python, v3 / 'application_worker.py', '--data', data, '--profile', profile,
                       '--cache', cache, '--queries', evidence / 'queries.json', '--answers', evidence / 'answers.npz',
                       '--out', target, '--method', chosen, '--state', 'reuse', '--dataset', dataset,
                       '--nq', nq, '--k', 10, '--cpu', a.cpu, '--checkpoints', '1,3', '--parent-start-ns', time.perf_counter_ns()]
            step('application_' + label + '_' + chosen, command, deps=True)
            result = read(target / 'SUCCESS.json')
            assert result['status'] == 'passed' and all(c['correct'] for c in result['checks'])
    step('manifest_after', [python, 'verify_bundle.py'])
    success = read(quick / 'SUCCESS.json')
    assert success['status'] == 'passed' and success['mode'] == 'quick'
    assert success['selection_entries'] == 0 and success['performance']['status'] == 'not_evaluated'
    for source, name in [(quick, 'quick-result'), (cal, 'calibration'), (reuse, 'reuse'), (app, 'application')]:
        shutil.copytree(source, out / name, ignore=shutil.ignore_patterns('reproduction_evidence.zip'))
    shutil.copy2(profile, out / 'two-config-profile.json')
    shutil.copy2(Path(__file__), out / 'accept_v3_release.py')
    record = dict(status='passed', archive_sha256=sha(a.archive), archive_bytes=a.archive.stat().st_size,
                  independent_extraction=True, fresh_dependency_directory=True,
                  software_install='pinned wheels from external software cache' if a.wheel_cache else 'configured software repositories',
                  bundled_raw_workloads=3, workload_preparation_network_disabled=True,
                  prepared_files_verified=8, calibration_configs=2, reuse_configs=2, application_processes=4,
                  quick=success, steps=steps, full_78_repeated=False,
                  performance_scope='Packaging acceptance only. Formal 312-case results remain in round5 evidence; no packaging-smoke timing replaces them.',
                  root_entry='reproduce.sh -> reproduce_v3.sh -> reproduce_v3.py')
    (out / 'SUBMISSION_VERIFIED.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(status='passed', archive_sha256=record['archive_sha256'], steps=len(steps), quick_seconds=success['total_seconds'])), flush=True)


if __name__ == '__main__':
    main()
