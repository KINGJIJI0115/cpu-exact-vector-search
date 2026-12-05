"""Serial four-arm ablation, D calibration repeats, reuse and cold-cache probes."""
import argparse
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
HERE = Path(__file__).resolve().parent
from integrated_build import ensure_build, sha

CONFIGS = [['glove25', 1, 10], ['glove25', 128, 10],
           ['sift1m', 1, 10], ['sift1m', 8, 10], ['sift1m', 8, 100], ['sift1m', 128, 100]]
ARMS = {'A': dict(layout='legacy', strategy='full'), 'B': dict(layout='compact', strategy='full'),
        'C': dict(layout='legacy', strategy='halving'), 'D': dict(layout='compact', strategy='halving')}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    a.out.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    build = ensure_build()
    (a.out / 'build.json').write_text(json.dumps(dict(seconds=time.perf_counter() - start, **build), indent=2))
    order = list(ARMS)
    random.Random(2026120510).shuffle(order)
    plan = dict(configs=CONFIGS, arms=ARMS, order=order, stability_repetitions=3,
                cold_configs=[['sift1m', 1, 10], ['glove25', 8, 10]], cpu=a.cpu,
                sources={p.name: sha(p) for p in HERE.glob('*.py')},
                scope='Six-config full-database development ablation; A preserves v2 layout/full selection using common v3 driver. All arms share policy/query splits and cached builds. Independent cold probes cover two configs only.')
    (a.out / 'plan.json').write_text(json.dumps(plan, indent=2))
    steps = []

    def calibrate(name, arm, configs, cache, reuse=False):
        folder = a.out / name
        folder.mkdir(exist_ok=True)
        stage = 'reuse' if reuse else 'calibration'
        command = [sys.executable, str(HERE / 'calibrate_integrated.py'), '--data', str(a.data),
                   '--profile', str(folder / 'profile.json'), '--oracle-cache', str(cache),
                   '--out', str(folder / stage), '--layout', arm['layout'], '--strategy', arm['strategy'],
                   '--configs', ','.join(f'{d}:{q}:{k}' for d, q, k in configs), '--cpu', str(a.cpu)]
        if not reuse:
            command.append('--force')
        print('START', name, stage, flush=True)
        start = time.perf_counter()
        with (folder / (stage + '.log')).open('w') as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        result = json.loads((folder / stage / 'SUCCESS.json').read_text())
        assert result['status'] == 'passed'
        if reuse:
            assert result['newly_calibrated'] == 0 and result['reused'] == len(configs)
            assert result['oracle_calls'] == []
        else:
            assert result['newly_calibrated'] == len(configs) and result['reused'] == 0
        steps.append(dict(name=name, stage=stage, process_seconds=time.perf_counter() - start,
                          calibration_seconds=result['elapsed_seconds'], command=command))
        (a.out / 'steps.json').write_text(json.dumps(steps, indent=2))
        print('COMPLETE', name, stage, steps[-1]['process_seconds'], flush=True)

    for name in order:
        calibrate(name, ARMS[name], CONFIGS, a.cache)
        calibrate(name, ARMS[name], CONFIGS, a.cache, reuse=True)
    for name in ['D2', 'D3']:
        calibrate(name, ARMS['D'], CONFIGS, a.cache)
    for name in ['A', 'D']:
        calibrate('cold-' + name, ARMS[name], plan['cold_configs'], a.out / ('cold-' + name) / 'oracle-cache')
    with (a.out / 'comparison.log').open('w') as log:
        subprocess.run([sys.executable, str(HERE / 'compare_integrated.py'), '--data', str(a.data),
                        '--run', str(a.out), '--cache', str(a.cache), '--cpu', str(a.cpu)],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', steps=len(steps),
                                                       full_scope=False, configs=CONFIGS), indent=2))
    print('ROUND2 PASSED', flush=True)


if __name__ == '__main__':
    main()
