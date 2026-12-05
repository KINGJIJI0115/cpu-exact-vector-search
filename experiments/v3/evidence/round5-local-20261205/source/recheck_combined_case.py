"""Predefined 3% regression follow-up; preserve all runs and never change profiles."""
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
    for name in ['data', 'original', 'combined', 'cache', 'prior', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args(); os.sched_setaffinity(0, {a.cpu})
    a.out.mkdir(parents=True, exist_ok=False)
    profiles = {'original': sha(a.original), 'combined': sha(a.combined)}
    flagged = [r for r in json.loads((a.prior / 'results.json').read_text()) if r['gain'] < 1 / 1.03]
    protocol = dict(threshold=1.03, rebuild_rounds=3, repeats=11, profiles=profiles,
                    source_sha256=sha(__file__), labels=[r['label'] for r in flagged],
                    scope='All prior cases slower by >3%; three fresh index pairs, alternating construction order, fixed selections; same-layout mode diagnostic measured separately.')
    (a.out / 'protocol.json').write_text(json.dumps(protocol, indent=2))
    results = []
    for prior in flagged:
        dataset, qpart, kpart = prior['label'].split('_')
        nq, k = int(qpart[1:]), int(kpart[1:])
        prefix = 'sift' if dataset == 'sift1m' else 'glove'
        x = load_vectors(a.data / dataset / f'{prefix}_base.fvecs')
        allq = load_vectors(a.data / dataset / f'{prefix}_query.fvecs')
        q = np.ascontiguousarray(allq[prior['query_indices']])
        od, oi, _ = exact_oracles(x, q, k, None, a.cache)
        for round_id in range(3):
            if round_id % 2 == 0:
                original = AdaptiveIndex(x, a.original); combined = SearchIndex(x, profile=a.combined)
            else:
                combined = SearchIndex(x, profile=a.combined); original = AdaptiveIndex(x, a.original)
            try:
                assert original.profile_status == combined.profile_status == 'matched'
                methods = {'original': lambda: original.search(q, k), 'combined': lambda: combined.search(q, k)}
                checks = {name: verify(original, q, k, fn(), (od, oi)) for name, fn in methods.items()}
                assert original.last_mode == prior['original_mode'] and combined.last_mode == prior['combined_mode']
                raw = []; rng = random.Random(2026120513 + round_id)
                for rep in range(11):
                    order = list(methods); rng.shuffle(order)
                    for name in order:
                        start = time.perf_counter_ns(); methods[name]()
                        raw.append(dict(repeat=rep, method=name, ms=(time.perf_counter_ns() - start) / 1e6))
                med = {name: statistics.median(r['ms'] for r in raw if r['method'] == name) for name in methods}
                diagnostic = []
                for rep in range(11):
                    modes = [prior['original_mode'], prior['combined_mode']]
                    rng.shuffle(modes)
                    for mode in modes:
                        start = time.perf_counter_ns(); ds, ids = combined.forced(q, k, mode)
                        diagnostic.append(dict(repeat=rep, mode=mode, ms=(time.perf_counter_ns() - start) / 1e6))
                        np.testing.assert_array_equal(ds, od); np.testing.assert_array_equal(ids, oi)
                dm = {str(mode): statistics.median(r['ms'] for r in diagnostic if r['mode'] == mode) for mode in [prior['original_mode'], prior['combined_mode']]}
                row = dict(label=prior['label'], round=round_id, medians_ms=med, raw=raw,
                           checks=checks, gain=med['original'] / med['combined'],
                           same_compact_mode_medians=dm, same_compact_raw=diagnostic)
                results.append(row)
                (a.out / 'results.json').write_text(json.dumps(results, indent=2))
                print(prior['label'], round_id, row['gain'], dm, flush=True)
            finally:
                original.close(); combined.close()
    assert profiles == {'original': sha(a.original), 'combined': sha(a.combined)}
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', rounds=len(results), **protocol), indent=2))


if __name__ == '__main__':
    main()
