"""Bound slow large-batch references, preserving every completed original run.

Uses the unchanged application worker; no original raw record is overwritten.
Large-Q direct/automatic/SQ8 references stop at 10 requests. Other groups run 100.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

from run_application_e2e import ROOT, CONFIGS, sha


def main():
    ap = argparse.ArgumentParser()
    for name in ['data', 'cache', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    import numpy as np
    sys.path.insert(0, str(ROOT / 'autotune_v2'))
    from calibrate import load_vectors
    from calibrate_integrated import query_splits
    from oracle_cache import exact_oracles
    from integrated_build import ensure_build
    from adaptive import host_facts
    a.out.mkdir(parents=True, exist_ok=True)
    plan_file = a.out / 'plan.json'
    if not plan_file.exists():
        sources = ['application_worker.py', 'run_application_e2e.py', 'integrated.py',
                   'calibrate_integrated.py', 'halving_policy.py', 'compact.py', 'integrated_build.py']
        build = ensure_build(); assert build['reused']
        plan = dict(configs=CONFIGS, repeats=3, checkpoints='1,10,100',
                    source_hashes={p: sha(ROOT / 'experiments/v3' / p) for p in sources},
                    host=host_facts(), build=build, smoke=False, seed=2026120503,
                    cold_scope='SIFT Q1/K10; three independent empty oracle caches for each custom arm',
                    protocol='Independent processes, one CPU, single-threaded libraries; see continuation.json for per-method request budgets.')
        plan_file.write_text(json.dumps(plan, indent=2))
    else:
        plan = json.loads(plan_file.read_text())
    assert plan['host'] == host_facts()
    for p, expected in plan['source_hashes'].items():
        assert sha(ROOT / 'experiments/v3' / p) == expected
    continuation = dict(source_sha256=sha(__file__), original_plan_sha256=sha(plan_file),
                        reason='Bound repeatedly slow large-Q reference paths based on archived gate results and observed runtime; retain all completed records, compare only common measured request counts.',
                        large_q_short_methods=['faiss_flat', 'faiss_direct', 'faiss_sq8'],
                        short_checkpoints=[1, 10], other_checkpoints=[1, 10, 100],
                        already_completed=[str(p.relative_to(a.out)) for p in sorted(a.out.glob('*/*/SUCCESS.json'))],
                        original_steps_sha256=sha(a.out / 'steps.json') if (a.out / 'steps.json').exists() else None)
    (a.out / 'continuation.json').write_text(json.dumps(continuation, indent=2))
    old_steps = json.loads((a.out / 'steps.json').read_text()) if (a.out / 'steps.json').exists() else []
    old = {(r['label'], r['name']): r for r in old_steps}
    rows = []
    rng = random.Random(2026120505)
    for dataset, nq, k in CONFIGS:
        label = f'{dataset}_q{nq}_k{k}'
        root = a.out / label; root.mkdir(exist_ok=True)
        prefix = 'sift' if dataset == 'sift1m' else 'glove'
        ids = [json.loads((ROOT / f'evidence/faiss78/{label}_b{b}.json').read_text())['validation']['query_indices'] for b in range(3)]
        splits = query_splits(); forbidden = set(sum(splits['train'] + splits['validation'], []))
        assert all(not set(batch) & forbidden for batch in ids)
        if (root / 'answers.npz').exists():
            assert sha(root / 'answers.npz') == json.loads((root / 'oracle.json').read_text())['answers_sha256']
            assert json.loads((root / 'queries.json').read_text()) == ids
        else:
            x = load_vectors(a.data / dataset / f'{prefix}_base.fvecs')
            queries = load_vectors(a.data / dataset / f'{prefix}_query.fvecs')
            answers, metas = {}, []
            for b, batch in enumerate(ids):
                od, oi, meta = exact_oracles(x, np.ascontiguousarray(queries[batch]), k, None, a.cache)
                answers[f'd{b}'], answers[f'i{b}'] = od, oi; metas.append(meta)
            np.savez(root / 'answers.npz', **answers)
            (root / 'queries.json').write_text(json.dumps(ids, indent=2))
            (root / 'oracle.json').write_text(json.dumps(dict(metadata=metas, answers_sha256=sha(root / 'answers.npz')), indent=2))
            del x, queries, answers
        jobs = [('A', 'Haswell'), ('D', 'Haswell'), ('faiss_flat', 'default'),
                ('faiss_direct', 'default'), ('faiss_blas', 'default'), ('faiss_blas', 'Haswell')]
        if dataset == 'sift1m': jobs.append(('faiss_sq8', 'default'))
        schedule = []
        for rep in range(3):
            order = list(jobs); rng.shuffle(order)
            for method, blas in order:
                for state in (['warm_answers', 'reuse'] if method in ['A', 'D'] else ['reuse']):
                    schedule.append((rep, method, blas, state))
        if dataset == 'sift1m' and nq == 1:
            for rep in range(3):
                order = ['A', 'D']; rng.shuffle(order)
                schedule.extend((rep, method, 'Haswell', 'cold_answers') for method in order)
        for rep, method, blas, state in schedule:
            name = f'{method}-{blas}-{rep}-{state}'
            out = root / name
            if (out / 'SUCCESS.json').exists():
                r = json.loads((out / 'SUCCESS.json').read_text())
                assert r['status'] == 'passed' and r['source_sha256'] == sha(ROOT / 'experiments/v3/application_worker.py')
                step = old.get((label, name), dict(label=label, name=name, method=method, state=state, blas=blas, repeat=rep,
                                                  returncode=0, process_wall_seconds=None,
                                                  note='Worker completed after original driver stopped; application timestamps retained, supervisor wall unavailable.'))
                rows.append(dict(step, retained=True))
                print('RETAIN', label, name, flush=True)
            else:
                assert not out.exists(), f'Incomplete run requires separate handling: {out}'
                profile = root / (name + '-profile.json' if state == 'cold_answers' else f'{method}-{blas}-{rep}-profile.json')
                cache = root / (name + '-oracle-cache') if state == 'cold_answers' else a.cache
                checkpoints = '1,10' if nq >= 128 and method in continuation['large_q_short_methods'] else '1,10,100'
                cmd = [sys.executable, str(ROOT / 'experiments/v3/application_worker.py'),
                       '--data', str(a.data), '--profile', str(profile), '--cache', str(cache),
                       '--queries', str(root / 'queries.json'), '--answers', str(root / 'answers.npz'),
                       '--out', str(out), '--method', method, '--state', state,
                       '--dataset', dataset, '--nq', str(nq), '--k', str(k), '--cpu', str(a.cpu), '--checkpoints', checkpoints]
                env = os.environ.copy()
                if blas == 'default': env.pop('OPENBLAS_CORETYPE', None)
                else: env['OPENBLAS_CORETYPE'] = blas
                with (root / (name + '.log')).open('w') as log:
                    start = time.perf_counter_ns(); cmd += ['--parent-start-ns', str(start)]
                    done = subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
                rows.append(dict(label=label, name=name, method=method, state=state, blas=blas, repeat=rep,
                                 command=cmd, returncode=done.returncode, process_wall_seconds=(time.perf_counter_ns() - start) / 1e9,
                                 retained=False))
                done.check_returncode()
                print('DONE', label, name, round(rows[-1]['process_wall_seconds'], 3), flush=True)
            (a.out / 'continued-steps.json').write_text(json.dumps(rows, indent=2))
    assert len(rows) == 84
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', workers=len(rows), smoke=False, continued=True), indent=2))


if __name__ == '__main__':
    main()
