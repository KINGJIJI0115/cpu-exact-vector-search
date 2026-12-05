"""Replay frozen selections on one physical index per layout to control allocation."""
import argparse
import contextlib
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'autotune_v2'))
import numpy as np
from calibrate import load_vectors, verify
from oracle_cache import exact_oracles
from integrated import SearchIndex, CalibrationView, read_selection, runtime_identity
from integrated_build import sha


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    plan = json.loads((a.run / 'plan.json').read_text())
    out = a.run / 'comparison-shared'
    out.mkdir(exist_ok=False)
    names = ['A', 'B', 'C', 'D', 'D2', 'D3']
    profiles, arms = {}, {}
    for name in names:
        arm = plan['arms'].get(name, plan['arms']['D'])
        profiles[name], reason = read_selection(a.run / name / 'profile.json', runtime_identity(**arm))
        assert reason == 'matched'
        arms[name] = arm
    protocol = dict(source_sha256=sha(__file__), repeats=7, seed=2026120511,
                    profiles={name: sha(a.run / name / 'profile.json') for name in names},
                    reason='Allocation-controlled follow-up after same-kernel GloVe control varied in independent-index pilot.',
                    scope='One physical index per actual layout; identity-validated frozen profiles replayed without calibration. Every variant still executes its real public search call.')
    (out / 'protocol.json').write_text(json.dumps(protocol, indent=2))
    results = []
    for dataset in dict.fromkeys(c[0] for c in plan['configs']):
        prefix = 'sift' if dataset == 'sift1m' else 'glove'
        x = load_vectors(a.data / dataset / f'{prefix}_base.fvecs')
        queries = load_vectors(a.data / dataset / f'{prefix}_query.fvecs')
        with contextlib.ExitStack() as stack:
            indexes = {'legacy': stack.enter_context(SearchIndex(x, 'legacy', 'full'))}
            if dataset == 'sift1m':
                indexes['compact'] = stack.enter_context(SearchIndex(x, 'compact', 'full'))
            physical = {name: indexes['compact' if dataset == 'sift1m' and arms[name]['layout'] == 'compact' else 'legacy'] for name in names}
            view = CalibrationView(indexes['legacy'], x)
            for _, nq, k in [c for c in plan['configs'] if c[0] == dataset]:
                label = f'{dataset}_q{nq}_k{k}'
                indices = json.loads((ROOT / f'evidence/faiss78/{label}_b0.json').read_text())['validation']['query_indices']
                q = np.ascontiguousarray(queries[indices])
                od, oi, meta = exact_oracles(x, q, k, None, a.cache)

                def call(name):
                    index = physical[name]
                    index.entries = profiles[name]['entries']
                    return index.search(q, k)

                checks = {name: verify(view, q, k, call(name), (od, oi)) for name in names}
                modes = {}
                for name in names:
                    index = physical[name]
                    key = index.key(nq, k, index.prepare(q, k)[1])
                    modes[name] = profiles[name]['entries'][key]['mode']
                raw = []
                rng = random.Random(protocol['seed'])
                for repeat in range(protocol['repeats']):
                    order = names.copy(); rng.shuffle(order)
                    for name in order:
                        start = time.perf_counter_ns(); call(name)
                        raw.append(dict(repeat=repeat, method=name, ms=(time.perf_counter_ns() - start) / 1e6))
                medians = {name: statistics.median(r['ms'] for r in raw if r['method'] == name) for name in names}
                row = dict(label=label, modes=modes, medians_ms=medians, raw=raw, validation=checks,
                           oracle=meta, query_indices=indices, physical_indexes=len(indexes),
                           A_over_D=medians['A'] / medians['D'],
                           stability_spread=max(medians[n] for n in ['D', 'D2', 'D3']) / min(medians[n] for n in ['D', 'D2', 'D3']))
                results.append(row)
                (out / 'results.json').write_text(json.dumps(results, indent=2))
                print(label, 'A/D', row['A_over_D'], 'D spread', row['stability_spread'], flush=True)
        del indexes, physical, view, x, queries
    (out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', configs=len(results), **protocol), indent=2))


if __name__ == '__main__':
    main()
