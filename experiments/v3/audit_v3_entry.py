"""Verify preserved independent-entry acceptance evidence without rerunning tests."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    folder = HERE / 'evidence/entry-quick-local-20261206'
    validation = read(folder / 'validation.json')
    assert validation['status'] == 'passed'
    for name, expected in validation['files'].items():
        assert sha(folder / name) == expected, name
    for name, current in [('reproduce_v3.py', ROOT / 'reproduce_v3.py'),
                          ('reproduce_v3.sh', ROOT / 'reproduce_v3.sh'),
                          ('create_quick_profile.py', HERE / 'create_quick_profile.py')]:
        assert sha(folder / name) == sha(current), name
    run = folder / 'quick'
    success = read(run / 'SUCCESS.json')
    assert success['status'] == 'passed' and success['mode'] == 'quick'
    assert success['execution_status'] == 'completed' and success['correctness_status'] == 'passed'
    assert success['selection_entries'] == 0 and success['siftsmall_cases'] == 114
    assert success['source_sha256'] == sha(ROOT / 'reproduce_v3.py')
    performance = read(run / 'performance.json')
    assert performance == success['performance']
    assert performance == dict(status='not_evaluated', target_met=None, groups={})
    steps = read(run / 'steps.json')
    assert len(steps) == 14 and all(s['exit_code'] == 0 for s in steps)
    assert steps[-1]['name'] == 'render_report'
    build = read(run / 'build.json')
    prior = read(HERE / 'evidence/round5-local-20261205/round5/default78/manifest.json')
    # The manifest from the actual rebuild is checked against the measured build.
    products = build['products']
    assert products['autotune_v2/build/libautotune.so'] == prior['external_sha256']['legacy_library']
    prior_build = read(HERE / 'evidence/round5-local-20261205/native-build/integrated-build.json')
    for name, expected in prior_build['products'].items():
        if name.endswith('.so'):
            assert products[name] == expected, name
    assert all(validation['libraries_match_round5'].values())
    checks = read(run / 'integrated-tests.json')
    assert checks['status'] == 'passed'
    assert [checks[k] for k in ['searches', 'cache_cases', 'rejections', 'ownership']] == [552, 192, 40, 2]
    dispatch = read(run / 'dispatch-tests.json')
    assert dispatch['status'] == 'passed' and dispatch['avx512'] is False
    base = next((run / 'formal/results').glob('formal_*/verification.json'))
    proofs = read(base)
    assert len(proofs['checks']) == 36 and all(c['negated_property'] == 'unsat' for c in proofs['checks'])
    byte = read(next((run / 'formal/results').glob('formal_byte_*/manifest.json')))
    assert len(byte['obligations']) == 4 and all(c['result'] == 'unsat' for c in byte['obligations'])
    for name, count in [('formal-dot', 5), ('formal-compact', 4)]:
        data = read(run / name / 'summary.json')
        assert data['status'] == 'passed' and len(data['proofs']) == count
        assert all(c['result'] == 'unsat' for c in data['proofs']) and data['mutation'] == 'sat'
    wide = read(run / 'formal-avx512.json')
    assert wide['status'] == 'passed' and len(wide['checks']) == 8
    registry = read(run / 'formal-registry/SUCCESS.json')
    assert registry['status'] == 'passed' and len(registry['proofs']) == 7
    assert all(c['result'] == 'unsat' for c in registry['proofs'])
    assert (run / 'report/reproduction_report.pdf').read_bytes().startswith(b'%PDF-')
    report = dict(status='passed', checked_files=len(validation['files']), steps=len(steps),
                  quick_seconds=success['total_seconds'], siftsmall_cases=success['siftsmall_cases'],
                  rebuilt_libraries_match_round5=True, performance_evaluated=False,
                  script_sha256=sha(Path(__file__)))
    (HERE / 'entry-quick-audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
