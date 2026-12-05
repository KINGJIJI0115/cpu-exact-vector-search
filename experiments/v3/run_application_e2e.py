"""Reproducible application lifecycle comparison with isolated serial workers."""
import argparse
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = [('sift1m', 1, 10), ('sift1m', 128, 100), ('glove25', 8, 10)]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for name in ['data', 'cache', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    ap.add_argument('--smoke', action='store_true')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    os.sched_setaffinity(0, {a.cpu})
    os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    import numpy as np
    sys.path.insert(0, str(ROOT / 'autotune_v2'))
    from calibrate import load_vectors
    from oracle_cache import exact_oracles
    from integrated_build import ensure_build
    from calibrate_integrated import query_splits
    from adaptive import host_facts
    build = ensure_build()
    assert build['reused'], 'Build once before application experiment'
    configs = CONFIGS[-1:] if a.smoke else CONFIGS
    repeats, checkpoints = (1, '1,3') if a.smoke else (3, '1,10,100')
    source_files = ['application_worker.py', 'run_application_e2e.py', 'integrated.py',
                    'calibrate_integrated.py', 'halving_policy.py', 'compact.py', 'integrated_build.py']
    plan = dict(configs=configs, repeats=repeats, checkpoints=checkpoints,
                source_hashes={p: sha(ROOT / 'experiments/v3' / p) for p in source_files},
                host=host_facts(), build=build, smoke=a.smoke, seed=2026120503,
                cold_scope='SIFT Q1/K10 only, 3 fresh empty answer caches per A/D; installed deps/builds and OS caches retained',
                protocol='A=legacy/full and D=compact/halving common driver. Fresh choice with warm answers followed by reuse in new process. Faiss default automatic, forced direct, forced BLAS, exact SQ8; forced Haswell BLAS is a separate process. Historical confirmation batches 0/1/2, no training overlap. All measurements retained.')
    (a.out / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    steps = []
    rng = random.Random(plan['seed'])
    for dataset, nq, k in configs:
        label = f'{dataset}_q{nq}_k{k}'
        root = a.out / label
        root.mkdir()
        prefix = 'sift' if dataset == 'sift1m' else 'glove'
        x = load_vectors(a.data / dataset / f'{prefix}_base.fvecs')
        queries = load_vectors(a.data / dataset / f'{prefix}_query.fvecs')
        ids = [json.loads((ROOT / f'evidence/faiss78/{label}_b{b}.json').read_text())['validation']['query_indices'] for b in range(3)]
        splits = query_splits()
        forbidden = set(sum(splits['train'] + splits['validation'], []))
        assert all(not set(batch) & forbidden and len(batch) == nq for batch in ids)
        answers, metas = {}, []
        for b, batch in enumerate(ids):
            od, oi, meta = exact_oracles(x, np.ascontiguousarray(queries[batch]), k, None, a.cache)
            answers[f'd{b}'], answers[f'i{b}'] = od, oi
            metas.append(meta)
        np.savez(root / 'answers.npz', **answers)
        (root / 'queries.json').write_text(json.dumps(ids, indent=2))
        (root / 'oracle.json').write_text(json.dumps(dict(metadata=metas, answers_sha256=sha(root / 'answers.npz')), indent=2))
        del x, queries, answers
        jobs = [('A', 'warm_answers', 'Haswell'), ('D', 'warm_answers', 'Haswell'),
                ('faiss_flat', 'reuse', 'default'), ('faiss_direct', 'reuse', 'default'),
                ('faiss_blas', 'reuse', 'default'), ('faiss_blas', 'reuse', 'Haswell')]
        if dataset == 'sift1m':
            jobs.append(('faiss_sq8', 'reuse', 'default'))
        for rep in range(repeats):
            order = list(jobs)
            rng.shuffle(order)
            for method, state, blas in order:
                states = [state, 'reuse'] if method in ['A', 'D'] else [state]
                profile = root / f'{method}-{blas}-{rep}-profile.json'
                for actual_state in states:
                    name = f'{method}-{blas}-{rep}-{actual_state}'
                    env = os.environ.copy()
                    if blas == 'default':
                        env.pop('OPENBLAS_CORETYPE', None)
                    else:
                        env['OPENBLAS_CORETYPE'] = blas
                    cmd = [sys.executable, str(ROOT / 'experiments/v3/application_worker.py'),
                           '--data', str(a.data), '--profile', str(profile), '--cache', str(a.cache),
                           '--queries', str(root / 'queries.json'), '--answers', str(root / 'answers.npz'),
                           '--out', str(root / name), '--method', method, '--state', actual_state,
                           '--dataset', dataset, '--nq', str(nq), '--k', str(k), '--cpu', str(a.cpu),
                           '--checkpoints', checkpoints]
                    with (root / (name + '.log')).open('w') as log:
                        start = time.perf_counter_ns()
                        cmd += ['--parent-start-ns', str(start)]
                        done = subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
                    steps.append(dict(label=label, name=name, method=method, state=actual_state, blas=blas, repeat=rep,
                                      command=cmd, returncode=done.returncode, process_wall_seconds=(time.perf_counter_ns() - start) / 1e9))
                    (a.out / 'steps.json').write_text(json.dumps(steps, indent=2))
                    done.check_returncode()
                    print(label, name, round(steps[-1]['process_wall_seconds'], 3), flush=True)
        if dataset == 'sift1m' and nq == 1:
            for rep in range(repeats):
                order = ['A', 'D']; rng.shuffle(order)
                for method in order:
                    name = f'{method}-Haswell-{rep}-cold_answers'
                    cmd = [sys.executable, str(ROOT / 'experiments/v3/application_worker.py'),
                           '--data', str(a.data), '--profile', str(root / (name + '-profile.json')),
                           '--cache', str(root / (name + '-oracle-cache')),
                           '--queries', str(root / 'queries.json'), '--answers', str(root / 'answers.npz'),
                           '--out', str(root / name), '--method', method, '--state', 'cold_answers',
                           '--dataset', dataset, '--nq', str(nq), '--k', str(k), '--cpu', str(a.cpu),
                           '--checkpoints', checkpoints]
                    env = os.environ.copy(); env['OPENBLAS_CORETYPE'] = 'Haswell'
                    with (root / (name + '.log')).open('w') as log:
                        start = time.perf_counter_ns(); cmd += ['--parent-start-ns', str(start)]
                        done = subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
                    steps.append(dict(label=label, name=name, method=method, state='cold_answers', blas='Haswell', repeat=rep,
                                      command=cmd, returncode=done.returncode, process_wall_seconds=(time.perf_counter_ns() - start) / 1e9))
                    (a.out / 'steps.json').write_text(json.dumps(steps, indent=2))
                    done.check_returncode()
                    print(label, name, round(steps[-1]['process_wall_seconds'], 3), flush=True)
    assert plan['source_hashes'] == {p: sha(ROOT / 'experiments/v3' / p) for p in source_files}
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', workers=len(steps), smoke=a.smoke), indent=2) + '\n')


if __name__ == '__main__':
    main()
