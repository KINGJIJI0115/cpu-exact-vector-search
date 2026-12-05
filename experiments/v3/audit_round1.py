"""Check archived phase-one evidence and source correspondence; no benchmarks."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence = ROOT / 'evidence'
    probe_hashes = {
        sha(ROOT / 'calibration_costs.py'),
        sha(evidence / 'server-20261205/calibration_costs_full.py'),
        sha(evidence / 'local-20261205/halving-timer-source.py'),
    }
    expected = {f'{d}_q{q}_k{k}' for d, q, k in
                read(ROOT.parents[1] / 'autotune_v2/goal_scope.json')['configs']}
    sources = set()
    summary = []
    for host in ['local-20261205', 'server-20261205']:
        base = evidence / host
        assert read(base / 'gate/SUCCESS.json')['status'] == 'passed'
        for setting in ['Haswell', 'default']:
            gate = read(base / 'gate' / (setting + '.json'))
            assert len(gate['cases']) == 6
            assert all(p['num_threads'] == 1 for p in gate['threadpools'])
            for case in gate['cases']:
                assert all(c['passed'] for c in case['checks'].values())
                assert case['gain'] > 0
        profile = read(base / 'profile/SUCCESS.json')
        assert profile['status'] == 'passed' and profile['cases'] == 5
        assert len(read(base / 'profile/summary.json')) == 10
        times = {}
        for name, profile_name in [('full', 'cost-profile-full26.json'),
                                   ('halving', 'halving-profile-full26.json')]:
            cost = read(base / f'costs-{name}26.json')
            assert cost['status'] == 'passed' and cost['full_scope']
            assert cost['configs'] == 'all26'
            assert cost['probe_sha256'] in probe_hashes
            assert cost['source_sha256'] == sha(ROOT.parents[1] / 'autotune_v2/calibrate.py')
            assert math.isclose(cost['elapsed_seconds'],
                                sum(cost['exclusive_seconds'].values()) + cost['other_seconds'],
                                abs_tol=1e-6)
            assert all(c['cache_hits'] == c['queries'] for c in cost['oracle_calls'])
            frozen = read(base / profile_name)
            canonical = json.dumps(frozen['payload'], sort_keys=True, separators=(',', ':')).encode()
            assert hashlib.sha256(canonical).hexdigest() == frozen['sha256']
            assert frozen['payload']['complete']
            assert {e['label'] for e in frozen['payload']['entries'].values()} == expected
            times[name] = cost['elapsed_seconds']
            if name == 'halving':
                assert cost['screening']['identity']['source_sha256'] == sha(ROOT / 'halving_policy.py')
                assert cost['screening']['configs'] == 26
                assert cost['screening']['coarse'] + cost['screening']['cross_k'] == 26
        memory = read(base / 'compact-memory/raw.json')
        assert len(memory) == 15 and all(r['correct'] for r in memory)
        for mode in ['v2', 'compact_f32', 'compact_u8', 'faiss_flat', 'faiss_sq8']:
            assert sum(r['method'] == mode for r in memory) == 3
        compact = [r for r in memory if r['method'].startswith('compact')]
        assert all(r['payload_bytes'] == 132000000 and r['python_owned_input_bytes'] == 0 for r in compact)
        assert read(base / 'compact-memory/SUCCESS.json')['status'] == 'passed'
        compare = read(base / 'compact-compare/results.json')
        assert len(compare) == 6 and all(r['correct'] for r in compare)
        checks = read(base / 'compact-tests.json')
        assert checks['status'] == 'passed'
        assert checks['oracle_search_cases'] == 648
        assert checks['rejected_input_and_native_guard_cases'] == 143
        assert checks['cache_cases'] == 96
        formal = read(base / 'compact-formal/summary.json')
        assert formal['status'] == 'passed' and formal['mutation'] == 'sat'
        assert len(formal['proofs']) == 4 and all(p['result'] == 'unsat' for p in formal['proofs'])
        build = read(base / 'compact-build.json')
        sources.add(build['source_sha256'])
        assert build['v2_source_sha256'] == profile['control_source_sha256']
        quality = read(base / 'halving-compare/results.json')
        assert {r['label'] for r in quality} == expected
        assert all(v['correct'] for r in quality for v in r['validation'].values())
        assert read(base / 'halving-compare/SUCCESS.json')['status'] == 'passed'
        changed = [r for r in quality if not r['identical_mode']]
        assert all(len(r['raw']) == 14 for r in changed)
        summary.append({'host': host, 'configs': len(quality),
                        'calibration_seconds': times,
                        'changed_modes': len(changed),
                        'changed_gain_range': [min(r['gain_full_over_fast'] for r in changed),
                                               max(r['gain_full_over_fast'] for r in changed)] if changed else None})
    assert sources == {sha(evidence / 'local-20261205/compact-native.cpp')}
    sanitizer = read(evidence / 'local-20261205/sanitizer.json')
    assert sanitizer['status'] == 'passed' and sanitizer['native_cases'] == 1760 and sanitizer['asan_ubsan']
    local = evidence / 'local-20261205'
    topk = read(local / 'formal_20261205T100533282946Z/verification.json')
    assert len(topk['checks']) == 36 and all(c['negated_property'] == 'unsat' for c in topk['checks'])
    byte = read(local / 'formal_byte_20261205T100539466035Z/manifest.json')
    assert len(byte['obligations']) == 4 and all(c['result'] == 'unsat' for c in byte['obligations'])
    dot = read(local / 'formal-dot/summary.json')
    assert dot['status'] == 'passed' and len(dot['proofs']) == 5
    assert all(c['result'] == 'unsat' for c in dot['proofs'])
    print(json.dumps({'status': 'passed', 'scope': 'Development round-one evidence only; not final v3 integration or release acceptance',
                      'hosts': summary}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
