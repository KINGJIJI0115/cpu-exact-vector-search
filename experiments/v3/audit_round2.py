"""Audit integration evidence, cache lifecycle and paired ablations, without reruns."""
import json
import math
from pathlib import Path
from integrated_build import sha

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    hosts = []
    for host in ['local', 'server']:
        root = HERE / 'evidence' / f'round2-{host}-20261205'
        run = root / 'ablation'
        plan = read(run / 'plan.json')
        assert len(plan['configs']) == 6 and plan['stability_repetitions'] == 3
        for name, wanted in plan['sources'].items():
            assert sha(HERE / name) == wanted, f'Changed implementation: {name}'
        assert read(run / 'SUCCESS.json')['status'] == 'passed'
        built = read(run / 'build.json')['manifest']['products']['experiments/v3/build/compact.cpp']
        assert built == sha(HERE / 'evidence/local-20261205/compact-native.cpp')
        api = read(root / 'api-tests.json')
        assert api['status'] == 'passed' and api['searches'] == 552 and api['cache_cases'] == 192
        assert api['rejections'] == 40 and api['ownership'] == 2
        times = {}
        for name in ['A', 'B', 'C', 'D', 'D2', 'D3', 'cold-A', 'cold-D']:
            final = read(run / name / 'calibration/SUCCESS.json')
            assert final['status'] == 'passed' and final['source_sha256'] == sha(HERE / 'calibrate_integrated.py')
            expected = 2 if name.startswith('cold-') else 6
            assert final['newly_calibrated'] == expected and final['reused'] == 0
            assert math.isclose(final['elapsed_seconds'], sum(final['exclusive_seconds'].values()) + final['other_seconds'], abs_tol=1e-6)
            assert final['build']['reused']
            if not name.startswith('cold-'):
                assert all(c['cache_hits'] == c['queries'] for c in final['oracle_calls'])
            else:
                assert final['oracle_calls'][0]['cache_hits'] == 0
            profile = read(run / name / 'profile.json')['payload']
            assert profile['complete'] and len(profile['entries']) == expected
            for row in profile['entries'].values():
                assert row['validated']
                if final['layout'] == 'compact' and row['d'] == 128:
                    assert row['layout'] == 'compact'
            for row in final['results']:
                if row['actual_layout'] == 'compact':
                    assert row['payload_bytes'] == 132000000 and row['owned_float_bytes'] == 0
            times[name] = final['elapsed_seconds']
        for name in ['A', 'B', 'C', 'D']:
            reuse = read(run / name / 'reuse/SUCCESS.json')
            assert reuse['status'] == 'passed' and reuse['reused'] == 6 and reuse['newly_calibrated'] == 0
            assert reuse['oracle_calls'] == [] and reuse['screening_counts'] == {'coarse': 0, 'cross_k': 0}
        for folder in ['comparison', 'comparison-shared']:
            assert read(run / folder / 'SUCCESS.json')['status'] == 'passed'
            rows = read(run / folder / 'results.json')
            assert len(rows) == 6 and all(len(r['raw']) == 42 for r in rows)
            assert all(c['correct'] for r in rows for c in r['validation'].values())
            for name in ['A', 'B', 'C', 'D', 'D2', 'D3']:
                splits = read(run / name / 'calibration/policy.json')['splits']
                train = set(sum(splits['train'], []))
                validation = set(sum(splits['validation'], []))
                assert not train & validation
                assert all(not set(r['query_indices']) & (train | validation) for r in rows)
        replay = read(run / 'comparison-shared/protocol.json')
        assert replay['source_sha256'] == sha(HERE / 'compare_shared.py')
        for name, wanted in replay['profiles'].items():
            assert sha(run / name / 'profile.json') == wanted
        small = read(run / 'comparison/siftsmall.json')
        assert small['n'] == 10000 and small['nq'] == 100 and len(small['checks']) == 6
        assert all(c['correct'] for c in small['checks'].values())
        lifecycle = read(root / 'lifecycle/SUCCESS.json')
        assert lifecycle['status'] == 'passed'
        assert [(r['newly_calibrated'], r['reused']) for r in lifecycle['checks']] == [(1, 0), (0, 1), (1, 1), (2, 0), (1, 0)]
        rows = read(run / 'comparison-shared/results.json')
        hosts.append(dict(host=host, calibration_seconds=times,
                          A_over_D_range=[min(r['A_over_D'] for r in rows), max(r['A_over_D'] for r in rows)],
                          max_D_repeat_spread=max(r['stability_spread'] for r in rows)))
    local = HERE / 'evidence/round2-local-20261205'
    full = read(local / 'full26/SUCCESS.json')
    reuse = read(local / 'full26-reuse/SUCCESS.json')
    assert full['status'] == 'passed' and full['full_scope'] and full['newly_calibrated'] == 26
    assert reuse['status'] == 'passed' and reuse['reused'] == 26 and reuse['newly_calibrated'] == 0
    compare = read(local / 'combined26/SUCCESS.json')
    assert compare['status'] == 'passed' and compare['configs'] == 26
    assert all(c['correct'] for r in read(local / 'combined26/results.json') for c in r['checks'].values())
    recheck = read(local / 'recheck/SUCCESS.json')
    assert recheck['status'] == 'passed' and recheck['rounds'] == 3
    assert recheck['profiles']['combined'] == sha(local / 'full26-profile.json')
    assert recheck['profiles']['original'] == sha(HERE / 'evidence/local-20261205/cost-profile-full26.json')
    assert all(c['correct'] for r in read(local / 'recheck/results.json') for c in r['checks'].values())
    print(json.dumps(dict(status='passed', hosts=hosts,
                          local_full26_seconds=full['elapsed_seconds'], local_full26_reuse_seconds=reuse['elapsed_seconds'],
                          scope='Round-two integration and development evidence; final Faiss confirmation and end-to-end study remain separate.'), indent=2))


if __name__ == '__main__':
    main()
