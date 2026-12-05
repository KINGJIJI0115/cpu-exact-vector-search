"""Recheck every >3% slower full-grid case, keeping profiles and original data."""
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
from integrated import SearchIndex
from integrated_build import sha
from oracle_cache import exact_oracles


def main():
    ap = argparse.ArgumentParser()
    for name in ['data', 'original', 'combined', 'cache', 'prior', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    a.out.mkdir(parents=True, exist_ok=False)
    profiles = dict(original=sha(a.original), combined=sha(a.combined))
    flagged = [r for r in json.loads((a.prior / 'results.json').read_text()) if r['gain'] < 1 / 1.03]
    protocol = dict(threshold=1.03, rounds=3, repeats=11, profiles=profiles,
                    labels=[r['label'] for r in flagged], source_sha256=sha(__file__),
                    scope='Every initial >3% slowdown, fixed profiles, three fresh allocations, alternating construction order, randomized paired measurements. No retuning.')
    (a.out / 'protocol.json').write_text(json.dumps(protocol, indent=2))
    rows = []
    for prior in flagged:
        dataset, qpart, kpart = prior['label'].split('_')
        nq, k = int(qpart[1:]), int(kpart[1:])
        prefix = 'sift' if dataset == 'sift1m' else 'glove'
        x = load_vectors(a.data / dataset / f'{prefix}_base.fvecs')
        allq = load_vectors(a.data / dataset / f'{prefix}_query.fvecs')
        q = np.ascontiguousarray(allq[prior['query_indices']])
        od, oi, meta = exact_oracles(x, q, k, None, a.cache)
        for repeat in range(3):
            if repeat % 2:
                combined = SearchIndex(x, profile=a.combined)
                original = AdaptiveIndex(x, a.original)
            else:
                original = AdaptiveIndex(x, a.original)
                combined = SearchIndex(x, profile=a.combined)
            try:
                assert original.profile_status == combined.profile_status == 'matched'
                methods = dict(original=lambda: original.search(q, k), combined=lambda: combined.search(q, k))
                checks = {name: verify(original, q, k, fn(), (od, oi)) for name, fn in methods.items()}
                assert original.last_mode == prior['original_mode'] and combined.last_mode == prior['combined_mode']
                rng = random.Random(2026120504 + repeat)
                raw = []
                for rep in range(11):
                    order = list(methods); rng.shuffle(order)
                    for name in order:
                        start = time.perf_counter_ns(); methods[name]()
                        raw.append(dict(repeat=rep, method=name, ms=(time.perf_counter_ns() - start) / 1e6))
                med = {name: statistics.median(r['ms'] for r in raw if r['method'] == name) for name in methods}
                row = dict(label=prior['label'], round=repeat, checks=checks, oracle=meta,
                           medians_ms=med, raw=raw, gain=med['original'] / med['combined'])
                rows.append(row)
                print(prior['label'], repeat, row['gain'], flush=True)
                (a.out / 'results.json').write_text(json.dumps(rows, indent=2))
            finally:
                original.close(); combined.close()
    assert profiles == dict(original=sha(a.original), combined=sha(a.combined))
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', measured_rounds=len(rows), **protocol), indent=2))


if __name__ == '__main__':
    main()
