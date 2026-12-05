"""Paired four-arm search comparison plus calibration selection stability."""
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
from integrated import SearchIndex, CalibrationView


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    plan = json.loads((a.run / 'plan.json').read_text())
    out = a.run / 'comparison'
    out.mkdir(exist_ok=False)
    labels = ['A', 'B', 'C', 'D'] + [f'D{i}' for i in range(2, plan['stability_repetitions'] + 1)]
    results = []
    for dataset in dict.fromkeys(c[0] for c in plan['configs']):
        prefix = 'sift' if dataset == 'sift1m' else 'glove'
        x = load_vectors(a.data / dataset / f'{prefix}_base.fvecs')
        queries = load_vectors(a.data / dataset / f'{prefix}_query.fvecs')
        with contextlib.ExitStack() as stack:
            indexes = {}
            for name in labels:
                arm = plan['arms'].get(name, plan['arms']['D'])
                index = stack.enter_context(SearchIndex(x, layout=arm['layout'], strategy=arm['strategy'], profile=a.run / name / 'profile.json'))
                assert index.profile_status == 'matched'
                indexes[name] = index
            reference = CalibrationView(indexes['A'], x)
            for _, nq, k in [c for c in plan['configs'] if c[0] == dataset]:
                label = f'{dataset}_q{nq}_k{k}'
                indices = json.loads((ROOT / f'evidence/faiss78/{label}_b0.json').read_text())['validation']['query_indices']
                q = np.ascontiguousarray(queries[indices])
                od, oi, meta = exact_oracles(x, q, k, None, a.cache)
                validation, modes = {}, {}
                for name, index in indexes.items():
                    validation[name] = verify(reference, q, k, index.search(q, k), (od, oi))
                    modes[name] = index.last_mode
                raw = []
                rng = random.Random(2026120509)
                for repeat in range(7):
                    order = labels.copy()
                    rng.shuffle(order)
                    for name in order:
                        start = time.perf_counter_ns()
                        indexes[name].search(q, k)
                        raw.append(dict(repeat=repeat, method=name, ms=(time.perf_counter_ns() - start) / 1e6))
                medians = {name: statistics.median(r['ms'] for r in raw if r['method'] == name) for name in labels}
                results.append(dict(label=label, query_indices=indices, validation=validation,
                                    modes=modes, medians_ms=medians, raw=raw, oracle=meta,
                                    A_over_D=medians['A'] / medians['D'],
                                    stability_spread=max(medians[n] for n in labels if n.startswith('D')) /
                                                     min(medians[n] for n in labels if n.startswith('D'))))
                (out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
                print(label, modes, 'A/D', results[-1]['A_over_D'], flush=True)
        del indexes, reference, x, queries
    # Real SIFTsmall workload: fallback from a SIFT1M profile plus explicit integer kernels.
    x = load_vectors(a.data / 'siftsmall_base.fvecs')
    q = load_vectors(a.data / 'siftsmall_query.fvecs')
    od, oi, meta = exact_oracles(x, q, 100, None, a.cache)
    with SearchIndex(x, profile=a.run / 'D/profile.json') as index:
        view = CalibrationView(index, x)
        small = {'n': index.n, 'nq': len(q), 'k': 100, 'oracle': meta, 'checks': {}}
        small['checks']['fallback'] = verify(view, q, 100, index.search(q, 100), (od, oi))
        assert index.last_mode == 7 and index.owned_float_bytes == 0
        for mode in [100, 200, 201, 202, 203]:
            small['checks'][str(mode)] = verify(view, q, 100, index.forced(q, 100, mode), (od, oi))
    (out / 'siftsmall.json').write_text(json.dumps(small, indent=2) + '\n')
    (out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', configs=len(results),
        methods=labels, repeats=7, siftsmall_checks=len(small['checks']),
        scope='Development pilot on historical confirmation batch 0; selection frozen beforehand; final 78-case confirmation separate.'), indent=2) + '\n')


if __name__ == '__main__':
    main()
