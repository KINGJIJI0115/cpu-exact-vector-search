"""Validate the complete combined grid against the archived full v2 calibration."""
import argparse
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
from adaptive import AdaptiveIndex
from calibrate import load_vectors, verify
from oracle_cache import exact_oracles
from integrated import SearchIndex
from integrated_build import sha


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--original', type=Path, required=True)
    ap.add_argument('--combined', type=Path, required=True)
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    a.out.mkdir(parents=True, exist_ok=False)
    configs = json.loads((ROOT / 'autotune_v2/goal_scope.json').read_text())['configs']
    results = []
    for dataset in dict.fromkeys(c[0] for c in configs):
        prefix = 'sift' if dataset == 'sift1m' else 'glove'
        x = load_vectors(a.data / dataset / f'{prefix}_base.fvecs')
        queries = load_vectors(a.data / dataset / f'{prefix}_query.fvecs')
        with AdaptiveIndex(x, a.original) as original, SearchIndex(x, profile=a.combined) as combined:
            assert original.profile_status == combined.profile_status == 'matched'
            for _, nq, k in [c for c in configs if c[0] == dataset]:
                label = f'{dataset}_q{nq}_k{k}'
                ids = json.loads((ROOT / f'evidence/faiss78/{label}_b0.json').read_text())['validation']['query_indices']
                q = np.ascontiguousarray(queries[ids])
                od, oi, meta = exact_oracles(x, q, k, None, a.cache)
                methods = {'original': lambda: original.search(q, k), 'combined': lambda: combined.search(q, k)}
                checks = {name: verify(original, q, k, call(), (od, oi)) for name, call in methods.items()}
                raw = []
                rng = random.Random(2026120512)
                for rep in range(7):
                    order = list(methods); rng.shuffle(order)
                    for name in order:
                        start = time.perf_counter_ns(); methods[name]()
                        raw.append(dict(repeat=rep, method=name, ms=(time.perf_counter_ns() - start) / 1e6))
                med = {name: statistics.median(r['ms'] for r in raw if r['method'] == name) for name in methods}
                row = dict(label=label, original_mode=original.last_mode, combined_mode=combined.last_mode,
                           medians_ms=med, gain=med['original'] / med['combined'], raw=raw,
                           checks=checks, query_indices=ids, oracle=meta)
                results.append(row)
                (a.out / 'results.json').write_text(json.dumps(results, indent=2))
                print(label, row['gain'], flush=True)
        del x, queries
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', configs=len(results),
        original_profile_sha256=sha(a.original), combined_profile_sha256=sha(a.combined),
        source_sha256=sha(__file__), scope='All 26 configurations on historical batch 0; actual v2 API versus integrated v3 API; final Faiss 78-case confirmation separate.'), indent=2))


if __name__ == '__main__':
    main()
