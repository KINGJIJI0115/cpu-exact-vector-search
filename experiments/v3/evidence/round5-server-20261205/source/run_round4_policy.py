"""Paired old/new preparation experiment; same native code and public worker."""
import argparse
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for name in ['old-root', 'data', 'cache', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    a.out.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', OPENBLAS_CORETYPE='Haswell')
    versions = {'old': a.old_root.resolve(), 'new': ROOT}
    changed = ['halving_policy.py', 'calibrate_integrated.py']
    unchanged = ['compact.py', 'integrated.py', 'application_worker.py', 'build/compact.so']
    for name in unchanged:
        assert sha(versions['old'] / 'experiments/v3' / name) == sha(ROOT / 'experiments/v3' / name), name
    plan = dict(seed=2026120507, repeats=3, cpu=a.cpu,
                sources={v: {n: sha(r / 'experiments/v3' / n) for n in changed + unchanged} for v, r in versions.items()},
                source_sha256=sha(__file__), parent_revision='91703b9', configs=[['sift1m', 1, 10], ['glove25', 8, 10]])
    (a.out / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    tasks = []
    for dataset, nq, k in plan['configs']:
        label = f'{dataset}_q{nq}_k{k}'
        case = a.out / label
        case.mkdir()
        oldcase = a.old_root / 'round3-application' / label
        for name in ['queries.json', 'answers.npz']:
            shutil.copy2(oldcase / name, case / name)
        for repeat in range(3):
            for version in versions:
                tasks.append((dataset, nq, k, repeat, version))
    random.Random(plan['seed']).shuffle(tasks)
    rows = []
    for dataset, nq, k, repeat, version in tasks:
        case = a.out / f'{dataset}_q{nq}_k{k}'
        name = f'{version}-{repeat}'
        cmd = [sys.executable, str(versions[version] / 'experiments/v3/application_worker.py'),
               '--data', str(a.data), '--profile', str(case / (name + '-profile.json')),
               '--cache', str(a.cache), '--queries', str(case / 'queries.json'),
               '--answers', str(case / 'answers.npz'), '--out', str(case / name),
               '--method', 'D', '--state', 'warm_answers', '--dataset', dataset,
               '--nq', str(nq), '--k', str(k), '--cpu', str(a.cpu), '--checkpoints', '1,10,100']
        started = time.perf_counter_ns()
        cmd += ['--parent-start-ns', str(started)]
        with (case / (name + '.log')).open('w') as log:
            subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        result = json.loads((case / name / 'SUCCESS.json').read_text())
        calibration = json.loads((case / name / 'calibration/SUCCESS.json').read_text())
        screening = json.loads((case / name / 'calibration' / f'{case.name}_screening.json').read_text())
        assert result['status'] == 'passed' and all(r['correct'] for r in result['checks'])
        if version == 'new': assert screening['strategy'] == 'direct_fine' and screening['kept'] == screening['all_modes']
        rows.append(dict(label=case.name, version=version, repeat=repeat, result=f'{case.name}/{name}/SUCCESS.json',
                         calibration_seconds=calibration['elapsed_seconds'], phases=calibration['exclusive_seconds'],
                         total100=result['checkpoints'][-1]['total_seconds'], mode=result['mode'], screening=screening['strategy']))
        (a.out / 'rows.json').write_text(json.dumps(rows, indent=2) + '\n')
        print(case.name, version, repeat, round(rows[-1]['calibration_seconds'], 3), round(rows[-1]['total100'], 3), flush=True)
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', workers=len(rows)), indent=2) + '\n')


if __name__ == '__main__':
    main()
