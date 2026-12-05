"""Measure either side of each estimated first-use recovery point, without tuning."""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path

from run_application_e2e import ROOT, sha
from summarize_application import summarize


def main():
    ap = argparse.ArgumentParser()
    for name in ['data', 'cache', 'prior', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    summary = summarize(a.prior)
    selected = []
    for row in summary['crossovers']:
        if row['state'] != 'warm_answers' or row['reference_blas'] != 'default': continue
        n = row['estimated_recovery_batches']
        reason = None
        if n is None or row['extra_ready_seconds'] <= 0:
            reason = 'No positive recovery point: slower steady search or already lower startup cost'
        else:
            lower, upper = max(2, math.floor(n * .75)), max(3, math.ceil(n * 1.25))
            ref = next(r for r in summary['summary'] if r['label'] == row['label'] and r['method'] == row['reference'] and r['blas'] == 'default')
            if upper > 5000 or upper * ref['steady_batch_seconds'] > 120:
                reason = 'Outside follow-up budget: 5000 batches or 120 seconds reference search per process'
        selected.append(dict(row, skipped_reason=reason,
                             checkpoints=None if reason else sorted(set([1, lower, upper]))))
    plan = dict(source_sha256=sha(__file__), worker_sha256=sha(ROOT / 'experiments/v3/application_worker.py'),
                summary_source_sha256=sha(ROOT / 'experiments/v3/summarize_application.py'),
                prior_plan_sha256=sha(a.prior / 'plan.json'), cases=selected, repeats=3,
                protocol='All positive first-use recovery estimates within a fixed budget; measure 0.75x and 1.25x estimate, 3 independent paired processes. D recalibrates only on the unchanged training split, then confirms on unchanged held-out stream. Comparison does not modify production profiles.')
    (a.out / 'plan.json').write_text(json.dumps(plan, indent=2))
    steps = []
    rng = random.Random(2026120506)
    for row in selected:
        if row['skipped_reason']: continue
        dataset, qpart, kpart = row['label'].split('_')
        nq, k = int(qpart[1:]), int(kpart[1:])
        prior = a.prior / row['label']
        folder = a.out / row['label']; folder.mkdir()
        for rep in range(3):
            methods = ['D', row['reference']]; rng.shuffle(methods)
            for method in methods:
                state = 'warm_answers' if method == 'D' else 'reuse'
                name = f'{method}-{rep}'
                cmd = [sys.executable, str(ROOT / 'experiments/v3/application_worker.py'),
                       '--data', str(a.data), '--profile', str(folder / (name + '-profile.json')),
                       '--cache', str(a.cache), '--queries', str(prior / 'queries.json'),
                       '--answers', str(prior / 'answers.npz'), '--out', str(folder / name),
                       '--method', method, '--state', state, '--dataset', dataset, '--nq', str(nq),
                       '--k', str(k), '--cpu', str(a.cpu), '--checkpoints', ','.join(map(str, row['checkpoints']))]
                env = os.environ.copy()
                env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
                if method == 'D': env['OPENBLAS_CORETYPE'] = 'Haswell'
                else: env.pop('OPENBLAS_CORETYPE', None)
                with (folder / (name + '.log')).open('w') as log:
                    start = time.perf_counter_ns(); cmd += ['--parent-start-ns', str(start)]
                    done = subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
                steps.append(dict(label=row['label'], name=name, repeat=rep, method=method, command=cmd,
                                  process_wall_seconds=(time.perf_counter_ns() - start) / 1e9, returncode=done.returncode))
                (a.out / 'steps.json').write_text(json.dumps(steps, indent=2))
                done.check_returncode()
                print(row['label'], name, round(steps[-1]['process_wall_seconds'], 3), flush=True)
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', workers=len(steps)), indent=2))


if __name__ == '__main__':
    main()
