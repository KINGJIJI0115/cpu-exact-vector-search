"""Audit and summarize frozen round-six application timings; never runs searches."""
import argparse
import hashlib
import json
import math
import statistics as stats
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_worker(root, step, plan, checkpoints=None, profile=None):
    folder = root / step['label'] / step['name']
    r = read(folder / 'SUCCESS.json')
    assert step['returncode'] == 0 and r['status'] == 'passed'
    assert r['source_sha256'] == sha(HERE / 'application_worker.py')
    assert r['cpu'] == plan['cpu'] and all(p['num_threads'] == 1 for p in r['threadpools'])
    assert r['blas_setting'] == step['blas']
    assert r['method'] == step['method'] and r['state'] == step['state']
    counts = [c['requests'] for c in r['checkpoints']]
    if checkpoints is not None: assert counts == checkpoints
    assert len(r['raw']) == max(counts)
    assert len(r['checks']) == 3 and all(c['correct'] for c in r['checks'])
    assert [x['request'] for x in r['raw']] == list(range(1, max(counts) + 1))
    assert all(x['batch'] == (x['request'] - 1) % 3 and x['seconds'] > 0 for x in r['raw'])
    assert math.isclose(r['ready_seconds'], sum(r['stages_seconds'].values()) + r['bookkeeping_before_ready_seconds'], abs_tol=1e-6)
    for c in r['checkpoints']:
        assert math.isclose(c['total_seconds'], r['ready_seconds'] + c['query_loop_seconds'], abs_tol=1e-6)
        assert math.isclose(c['search_call_seconds'], sum(x['seconds'] for x in r['raw'][:c['requests']]), abs_tol=1e-6)
        assert 0 < c['search_call_seconds'] <= c['query_loop_seconds']
        assert c['total_seconds'] < step['process_wall_seconds']
        assert c['vectors'] == c['requests'] * r['nq']
    if r['method'] == 'D':
        assert profile is not None and sha(profile) == r['profile_sha256']
        p = read(profile)['payload']
        assert p['complete'] and len(p['entries']) == 1
        assert next(iter(p['entries'].values()))['mode'] == r['mode']
        assert next(iter(p['entries'].values()))['validated']
        if r['state'] != 'reuse':
            cal = read(folder / 'calibration/SUCCESS.json')
            assert cal['status'] == 'passed' and cal['newly_calibrated'] == 1 and cal['reused'] == 0
            assert cal['build'] == plan['build'] and cal['build']['reused']
            assert cal['source_sha256'] == plan['source_sha256']['calibrate_integrated.py']
            assert cal['elapsed_seconds'] < r['stages_seconds']['explicit_preparation']
            assert cal['configs'] == [[r['dataset'], r['nq'], r['k']]]
            if r['state'] == 'warm_answers':
                assert all(c['cache_hits'] == c['queries'] for c in cal['oracle_calls'])
            else:
                assert cal['oracle_calls'][0]['cache_hits'] == 0
        if r['dataset'] == 'sift1m':
            assert r['payload_bytes'] == 132000000 and r['owned_float_bytes'] == 0
    return r


def summarize(root):
    root = Path(root)
    plan, final, steps = [read(root / p) for p in ['plan.json', 'SUCCESS.json', 'steps.json']]
    assert final['status'] == 'passed' and not plan['smoke']
    assert final['workers'] == len(steps) == 84
    assert final['prior_profile_unchanged'] and final['application_worker_unchanged']
    assert len({(s['label'], s['name']) for s in steps}) == 84
    for p, value in plan['source_sha256'].items():
        if p.endswith('.so'):
            assert plan['build']['manifest']['products']['experiments/v3/' + p] == value
        else:
            assert sha(root / 'frozen' / p) == value == sha(HERE / p), p
    groups = defaultdict(list)
    held = set(plan['query_indices'])
    assert len(held) == 768
    assert not held & set(sum(plan['splits']['train'] + plan['splits']['validation'], []))
    for s in steps:
        label = s['label']; dataset, qp, kp = label.split('_'); nq, k = int(qp[1:]), int(kp[1:])
        assert [dataset, nq, k] in plan['configs']
        counts = [1, 10] if nq >= 128 and s['method'] in plan['short_methods'] else [1, 10, 100]
        folder = root / label
        profile = folder / ((s['name'] if s['state'] == 'cold_answers' else f"{s['method']}-{s['blas']}-{s['repeat']}") + '-profile.json')
        r = check_worker(root, s, plan, counts, profile)
        assert r['query_indices'] == read(folder / 'queries.json') == [plan['query_indices'][b * 256:b * 256 + nq] for b in range(3)]
        assert r['answers_sha256'] == read(folder / 'oracle.json')['answers_sha256'] == sha(folder / 'answers.npz')
        assert all(m['cache_hits'] == m['queries'] for m in read(folder / 'oracle.json')['metadata'])
        groups[(label, s['method'], s['state'], s['blas'])].append((s, r))
    summary = []
    for (label, method, state, blas), members in sorted(groups.items()):
        assert sorted(s['repeat'] for s, r in members) == [0, 1, 2]
        rows = [r for s, r in members]; med = stats.median
        counts = [c['requests'] for c in rows[0]['checkpoints']]
        totals = {str(n): [next(c['total_seconds'] for c in r['checkpoints'] if c['requests'] == n) for r in rows] for n in counts}
        steady = [stats.mean(x['seconds'] for x in r['raw'][10 if len(r['raw']) == 100 else 3:]) for r in rows]
        summary.append(dict(label=label, method=method, state=state, blas=blas,
            ready_seconds=med(r['ready_seconds'] for r in rows), ready_samples=[r['ready_seconds'] for r in rows],
            stages_seconds={key: med(r['stages_seconds'][key] for r in rows) for key in rows[0]['stages_seconds']},
            total_seconds={n: med(v) for n, v in totals.items()}, total_samples=totals,
            steady_batch_seconds=med(steady), steady_samples=steady,
            steady_window='11..100' if len(rows[0]['raw']) == 100 else '4..10',
            modes=[r['mode'] for r in rows], rss_mib=med(r['rss_kib'] / 1024 for r in rows),
            peak_rss_mib=med(r['peak_rss_kib'] / 1024 for r in rows)))
    comparisons, crossovers = [], []
    for dataset, nq, k in plan['configs']:
        label = f'{dataset}_q{nq}_k{k}'; subset = [r for r in summary if r['label'] == label]
        defaults = [r for r in subset if r['method'].startswith('faiss') and r['blas'] == 'default']
        assert {r['method'] for r in defaults} == ({'faiss_flat','faiss_direct','faiss_blas','faiss_sq8'} if dataset == 'sift1m' else {'faiss_flat','faiss_direct','faiss_blas'})
        haswell = next(r for r in subset if r['method'] == 'faiss_blas' and r['blas'] == 'Haswell')
        best_steady = min(defaults, key=lambda r: r['steady_batch_seconds'])
        for own in [r for r in subset if r['method'] == 'D']:
            for reference in [best_steady, haswell]:
                extra = own['ready_seconds'] - reference['ready_seconds']
                saving = reference['steady_batch_seconds'] - own['steady_batch_seconds']
                n = max(1, math.ceil(extra / saving)) if saving > 0 else None
                crossovers.append(dict(label=label, state=own['state'], reference=reference['method'], reference_blas=reference['blas'],
                    extra_ready_seconds=extra, per_batch_saving_seconds=saving,
                    reference_steady_seconds=reference['steady_batch_seconds'], estimated_recovery_batches=n))
            for n, value in own['total_seconds'].items():
                eligible = [r for r in defaults if n in r['total_seconds']]
                ref = min(eligible, key=lambda r: r['total_seconds'][n])
                comparisons.append(dict(label=label, state=own['state'], requests=int(n), own_seconds=value,
                    best_default_method=ref['method'], best_default_seconds=ref['total_seconds'][n],
                    gain_vs_best_default=ref['total_seconds'][n] / value,
                    haswell_seconds=haswell['total_seconds'][n], gain_vs_haswell=haswell['total_seconds'][n] / value,
                    default_paths_measured=[r['method'] for r in eligible]))
    return dict(status='passed', workers=84, summary=summary, comparisons=comparisons, crossovers=crossovers,
        plan_sha256=sha(root/'plan.json'), summarizer_sha256=sha(__file__),
        scope='Three-process medians. End-to-end reference chosen by actual total at each measured checkpoint. Recovery estimated from ready-time difference and median per-process mean steady calls; estimates are not observed crossing points. Large-Q flat/direct/SQ8 end at 10 requests.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('root', type=Path); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); result = summarize(a.root)
    a.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], workers=result['workers'], crossovers=result['crossovers']), indent=2))
