"""Audit measured application records and summarize startup/crossover costs."""
import argparse
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(p):
    return json.loads(Path(p).read_text())


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def summarize(root):
    plan, final = read(root / 'plan.json'), read(root / 'SUCCESS.json')
    assert final['status'] == 'passed' and not plan['smoke']
    assert final['workers'] == 84
    for p, expected in plan['source_hashes'].items():
        assert sha(HERE / p) == expected, p
    groups = defaultdict(list)
    continued = (root / 'continuation.json').exists()
    if continued:
        continuation = read(root / 'continuation.json')
        assert continuation['source_sha256'] == sha(HERE / 'continue_application.py')
        assert continuation['original_plan_sha256'] == sha(root / 'plan.json')
        if continuation['original_steps_sha256']:
            assert continuation['original_steps_sha256'] == sha(root / 'steps.json')
    steps = read(root / ('continued-steps.json' if continued else 'steps.json'))
    assert len(steps) == 84 and all(s['returncode'] == 0 for s in steps)
    for s in steps:
        path = root / s['label'] / s['name']
        r = read(path / 'SUCCESS.json')
        assert r['status'] == 'passed' and r['source_sha256'] == sha(HERE / 'application_worker.py')
        expected_counts = [1, 10] if continued and r['nq'] >= 128 and r['method'] in continuation['large_q_short_methods'] else [1, 10, 100]
        counts = [c['requests'] for c in r['checkpoints']]
        assert set(expected_counts) <= set(counts) and len(r['raw']) == max(counts)
        assert len(r['checks']) == 3
        assert all(c['correct'] for c in r['checks'])
        assert r['answers_sha256'] == read(root / s['label'] / 'oracle.json')['answers_sha256']
        assert all(p['num_threads'] == 1 for p in r['threadpools'])
        assert r['cpu'] == plan['host']['affinity'][0]
        assert counts == sorted(set(counts)) and all(c in [1, 10, 100] for c in counts)
        assert math.isclose(r['ready_seconds'], sum(r['stages_seconds'].values()) + r['bookkeeping_before_ready_seconds'], abs_tol=1e-6)
        for c in r['checkpoints']:
            assert math.isclose(c['total_seconds'], r['ready_seconds'] + c['query_loop_seconds'], abs_tol=1e-6)
            assert c['search_call_seconds'] <= c['query_loop_seconds']
            if s['process_wall_seconds'] is not None:
                assert c['total_seconds'] < s['process_wall_seconds']
        if s['method'] in ['A', 'D']:
            profile = path.parent / (f"{s['method']}-Haswell-{s['repeat']}-profile.json" if s['state'] != 'cold_answers' else s['name'] + '-profile.json')
            assert sha(profile) == r['profile_sha256']
            p = read(profile)['payload']
            assert p['complete'] and len(p['entries']) == 1
            assert next(iter(p['entries'].values()))['mode'] == r['mode']
            if s['state'] != 'reuse':
                cal = read(path / 'calibration/SUCCESS.json')
                assert cal['status'] == 'passed' and cal['newly_calibrated'] == 1 and cal['build']['reused']
                assert cal['elapsed_seconds'] < r['stages_seconds']['explicit_preparation']
                if s['state'] == 'warm_answers':
                    assert all(c['cache_hits'] == c['queries'] for c in cal['oracle_calls'])
                else:
                    assert cal['oracle_calls'][0]['cache_hits'] == 0
            if s['method'] == 'D' and r['dataset'] == 'sift1m':
                assert r['payload_bytes'] == 132000000 and r['owned_float_bytes'] == 0
        groups[(s['label'], s['method'], s['state'], s['blas'])].append(r)
    summary = []
    for (label, method, state, blas), rows in groups.items():
        assert len(rows) == 3
        med = statistics.median
        counts = sorted(set.intersection(*(set(c['requests'] for c in r['checkpoints']) for r in rows)))
        summary.append(dict(label=label, method=method, state=state, blas=blas,
                            ready_seconds=med(r['ready_seconds'] for r in rows),
                            stages_seconds={k: med(r['stages_seconds'][k] for r in rows) for k in rows[0]['stages_seconds']},
                            total_seconds={str(n): med(next(c['total_seconds'] for c in r['checkpoints'] if c['requests'] == n) for r in rows) for n in counts},
                            steady_batch_seconds=med(statistics.mean(x['seconds'] for x in r['raw'][10 if len(r['raw']) == 100 else 3:]) for r in rows),
                            steady_windows=['11..100' if len(r['raw']) == 100 else '4..10' for r in rows],
                            modes=[r['mode'] for r in rows],
                            measured_checkpoints=counts,
                            last_common_total_range=[min(next(c['total_seconds'] for c in r['checkpoints'] if c['requests'] == counts[-1]) for r in rows), max(next(c['total_seconds'] for c in r['checkpoints'] if c['requests'] == counts[-1]) for r in rows)],
                            rss_mib=med(r['rss_kib'] / 1024 for r in rows)))
    crossovers = []
    for dataset, nq, k in plan['configs']:
        label = f'{dataset}_q{nq}_k{k}'
        subset = [r for r in summary if r['label'] == label]
        default = [r for r in subset if r['method'].startswith('faiss') and r['blas'] == 'default']
        best = min(default, key=lambda r: r['steady_batch_seconds'])
        haswell = next(r for r in subset if r['method'] == 'faiss_blas' and r['blas'] == 'Haswell')
        for reference in [best, haswell]:
            for state in ['warm_answers', 'reuse']:
                d = next(r for r in subset if r['method'] == 'D' and r['state'] == state)
                extra = d['ready_seconds'] - reference['ready_seconds']
                saving = reference['steady_batch_seconds'] - d['steady_batch_seconds']
                crossing = max(1, math.ceil(extra / saving)) if saving > 0 else None
                crossovers.append(dict(label=label, state=state, reference=reference['method'], reference_blas=reference['blas'],
                                       extra_ready_seconds=extra, per_batch_saving_seconds=saving,
                                       estimated_recovery_batches=crossing,
                                       measured100_gain=reference['total_seconds']['100'] / d['total_seconds']['100'] if '100' in reference['total_seconds'] else None,
                                       scope='Analytic estimate from median startup and per-process mean steady calls; not an observed crossover. No recovery if steady-state D is slower. Default reference is the fastest measured default-library path; Haswell is the separately measured forced BLAS path.'))
    return dict(status='passed', workers=len(steps), summary=summary, crossovers=crossovers)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', type=Path)
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    result = summarize(a.root)
    a.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], workers=result['workers'], crossovers=result['crossovers']), indent=2))


if __name__ == '__main__':
    main()
