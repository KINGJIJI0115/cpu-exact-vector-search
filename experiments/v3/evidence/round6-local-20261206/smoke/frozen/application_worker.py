"""Isolated application process: explicit preparation, load, build, and real requests.

No reference answers are read until the measured application has finished.
The parent start timestamp includes spawn/interpreter/import startup.
"""
import argparse
import gc
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for name in ['data', 'profile', 'cache', 'queries', 'answers', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--method', choices=['A', 'D', 'faiss_flat', 'faiss_direct', 'faiss_blas', 'faiss_sq8'], required=True)
    ap.add_argument('--state', choices=['reuse', 'warm_answers', 'cold_answers'], required=True)
    ap.add_argument('--dataset', required=True)
    ap.add_argument('--nq', type=int, required=True)
    ap.add_argument('--k', type=int, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    ap.add_argument('--parent-start-ns', type=int, required=True)
    ap.add_argument('--checkpoints', default='1,10,100')
    a = ap.parse_args()
    entered = time.perf_counter_ns()
    os.sched_setaffinity(0, {a.cpu})
    a.out.mkdir(parents=True, exist_ok=False)
    own = a.method in ['A', 'D']
    layout, strategy = ('legacy', 'full') if a.method == 'A' else ('compact', 'halving')
    stages = {'process_startup': (entered - a.parent_start_ns) / 1e9}
    prep_start = time.perf_counter_ns()
    calibration = None
    if own and a.state != 'reuse':
        assert not a.profile.exists(), 'First-use run must have no saved choice'
        if a.state == 'cold_answers':
            assert not a.cache.exists(), 'Cold-answer run must start empty'
        cmd = [sys.executable, str(ROOT / 'experiments/v3/calibrate_integrated.py'),
               '--data', str(a.data), '--profile', str(a.profile), '--oracle-cache', str(a.cache),
               '--out', str(a.out / 'calibration'), '--layout', layout, '--strategy', strategy,
               '--configs', f'{a.dataset}:{a.nq}:{a.k}', '--cpu', str(a.cpu)]
        with (a.out / 'calibration.log').open('w') as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        calibration = json.loads((a.out / 'calibration/SUCCESS.json').read_text())
        assert calibration['newly_calibrated'] == 1 and calibration['reused'] == 0
        assert calibration['build']['reused']
        if a.state == 'warm_answers':
            assert all(r['cache_hits'] == r['queries'] for r in calibration['oracle_calls'])
        else:
            assert calibration['oracle_calls'][0]['cache_hits'] == 0
    stages['explicit_preparation'] = (time.perf_counter_ns() - prep_start) / 1e9
    imported = time.perf_counter_ns()
    import numpy as np
    sys.path.insert(0, str(ROOT / 'autotune_v2'))
    from calibrate import load_vectors
    if own:
        from integrated import SearchIndex
    else:
        import faiss
        faiss.omp_set_num_threads(1)
        if a.method == 'faiss_blas':
            faiss.cvar.distance_compute_blas_threshold = 0
        elif a.method == 'faiss_direct':
            faiss.cvar.distance_compute_blas_threshold = 10 ** 9
    stages['imports'] = (time.perf_counter_ns() - imported) / 1e9
    prefix = 'sift' if a.dataset == 'sift1m' else 'glove'
    start = time.perf_counter_ns()
    x = load_vectors(a.data / a.dataset / f'{prefix}_base.fvecs')
    allq = load_vectors(a.data / a.dataset / f'{prefix}_query.fvecs')
    query_indices = json.loads(a.queries.read_text())
    qs = [np.ascontiguousarray(allq[ids]) for ids in query_indices]
    n, d = x.shape
    del allq
    stages['input_load'] = (time.perf_counter_ns() - start) / 1e9
    start = time.perf_counter_ns()
    profile_before = sha(a.profile) if own else None
    if own:
        index = SearchIndex(x, layout=layout, strategy=strategy, profile=a.profile)
        assert index.profile_status == 'matched'
        key = index.key(a.nq, a.k, index.prepare(qs[0], a.k)[1])
        assert key in index.entries and index.entries[key]['validated']
        mode = index.entries[key]['mode']
        payload = index.payload_bytes
        owned_float = index.owned_float_bytes
    elif a.method == 'faiss_sq8':
        assert a.dataset == 'sift1m' and np.all((x >= 0) & (x <= 255) & (x == np.floor(x)))
        index = faiss.IndexScalarQuantizer(d, faiss.ScalarQuantizer.QT_8bit_direct, faiss.METRIC_L2)
        index.train(x)
        index.add(x)
        mode, payload, owned_float = None, n * d, 0
    else:
        index = faiss.IndexFlatL2(d)
        index.add(x)
        mode, payload, owned_float = None, n * d * 4, n * d * 4
    stages['index_build_and_choice_load'] = (time.perf_counter_ns() - start) / 1e9
    start = time.perf_counter_ns()
    del x
    gc.collect()
    stages['input_release'] = (time.perf_counter_ns() - start) / 1e9
    ready = time.perf_counter_ns()
    checkpoints = sorted(set(int(v) for v in a.checkpoints.split(',')))
    assert checkpoints[0] == 1 and all(v > 0 for v in checkpoints)
    first_results, raw, totals = {}, [], []
    checksum = 0.0
    for request in range(1, max(checkpoints) + 1):
        batch = (request - 1) % len(qs)
        start = time.perf_counter_ns()
        ds, ids = index.search(qs[batch], a.k)
        ended = time.perf_counter_ns()
        raw.append(dict(request=request, batch=batch, seconds=(ended - start) / 1e9))
        checksum += float(ds[0, 0]) + int(ids[0, 0])
        if batch not in first_results:
            first_results[batch] = (ds, ids)
        if request in checkpoints:
            now = time.perf_counter_ns()
            totals.append(dict(requests=request, vectors=request * a.nq,
                               total_seconds=(now - a.parent_start_ns) / 1e9,
                               query_loop_seconds=(now - ready) / 1e9,
                               search_call_seconds=sum(r['seconds'] for r in raw)))
    # Validation and diagnostics follow the timed workload; no answer warmup.
    from threadpoolctl import threadpool_info
    pools = threadpool_info()
    assert all(p['num_threads'] == 1 for p in pools)
    rss_kib = int(next(line.split()[1] for line in Path('/proc/self/status').read_text().splitlines() if line.startswith('VmRSS:')))
    peak_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    x = load_vectors(a.data / a.dataset / f'{prefix}_base.fvecs')
    checks = []
    with np.load(a.answers, allow_pickle=False) as answer:
        for batch, (ds, ids) in first_results.items():
            od, oi = answer[f'd{batch}'], answer[f'i{batch}']
            assert ds.shape == ids.shape == (a.nq, a.k)
            assert np.all((ids >= 0) & (ids < len(x)))
            assert all(len(set(row)) == a.k for row in ids)
            true = np.sum((x[ids].astype('float64') - qs[batch][:, None, :].astype('float64')) ** 2, axis=2)
            np.testing.assert_allclose(ds, true, rtol=1e-5, atol=1e-4)
            np.testing.assert_allclose(true, od, rtol=1e-5 if d != 128 else 0, atol=1e-6 if d != 128 else 0)
            if own and d == 128:
                np.testing.assert_array_equal(ds, od)
                np.testing.assert_array_equal(ids, oi)
            checks.append(dict(batch=batch, correct=True, max_rank_distance_gap=float(np.max(abs(true - od)))))
    if own:
        assert sha(a.profile) == profile_before
        index.close()
    result = dict(status='passed', method=a.method, state=a.state, dataset=a.dataset, nq=a.nq, k=a.k,
                  cpu=a.cpu, mode=mode, stages_seconds=stages,
                  ready_seconds=(ready - a.parent_start_ns) / 1e9,
                  bookkeeping_before_ready_seconds=(ready - a.parent_start_ns) / 1e9 - sum(stages.values()),
                  checkpoints=totals, raw=raw, checksum=checksum, checks=checks,
                  profile_sha256=profile_before, payload_bytes=payload, owned_float_bytes=owned_float,
                  rss_kib=rss_kib, peak_rss_kib=peak_kib, threadpools=pools,
                  blas_setting=os.environ.get('OPENBLAS_CORETYPE', 'default'),
                  faiss_version=None if own else faiss.__version__,
                  faiss_threshold=None if own else faiss.cvar.distance_compute_blas_threshold,
                  source_sha256=sha(__file__), query_indices=query_indices,
                  answers_sha256=sha(a.answers), calibration_elapsed_seconds=None if calibration is None else calibration['elapsed_seconds'],
                  scope='Installed dependencies and compiled libraries; process launch through measured checkpoint. Explicit prepare CLI included for first use, then separate application index construction. Three frozen independent query batches cycled; no search answer caching. Correctness/diagnostic overhead after final checkpoint excluded. OS caches not cleared.')
    (a.out / 'SUCCESS.json').write_text(json.dumps(result, indent=2) + '\n')
    print(a.method, a.state, result['ready_seconds'], totals[-1]['total_seconds'], flush=True)


if __name__ == '__main__':
    main()
