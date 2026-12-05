"""Candidate coverage and prior behavior at the small-set screening boundary."""
import json
import tempfile
import types
from pathlib import Path
from halving_policy import Screening, strategy_identity


def main():
    calls = []
    modes = [7, 120]
    def oracle(*args):
        calls.append('oracle')
        return None, None, {}
    def timed(*args):
        calls.append('timed')
        return {'medians': {str(m): 1 + i * .01 for i, m in enumerate(modes)}}
    context = types.SimpleNamespace(candidates=lambda *args: modes,
                                    np=types.SimpleNamespace(ascontiguousarray=lambda x: x),
                                    exact_oracles=oracle, time_methods=timed, ROOT=Path('.'))
    index = types.SimpleNamespace(database_hash='example', d=25, x=None, forced=lambda *args: None)
    class Queries:
        def __getitem__(self, key): return key
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder)
        screen = Screening(context)
        # No oracle access or timing for 1, 2, or 3 candidates, even with a
        # previous K's prior that would have excluded an applicable candidate.
        checks = 0
        for available in [[7], [7, 120], [7, 120, 121]]:
            modes[:] = available
            screen.priors[screen.key(index, 'float', 8)] = {'label': 'previous', 'modes': [7]}
            kept = screen.screen(index, Queries(), 8, 10, 'float', {'train': [list(range(8))]}, out, 'small')
            assert kept == available and not calls
            assert json.loads((out / 'small_screening.json').read_text())['strategy'] == 'direct_fine'
            checks += 1
        # Large sets retain coarse measurement and cross-K reuse.
        modes[:] = [7, 100, 101, 102]
        screen.priors.clear()
        kept = screen.screen(index, Queries(), 8, 10, 'float', {'train': [list(range(8))]}, out, 'large')
        assert calls == ['oracle', 'timed'] and len(kept) == 3 and 7 in kept
        screen.remember(index, 'float', 8, 'large', kept,
                        [{'medians': {str(m): float(m) for m in kept}}])
        screen.screen(index, Queries(), 8, 100, 'float', {'train': [list(range(8))]}, out, 'next_k')
        assert calls == ['oracle', 'timed']
        assert screen.records[-1]['strategy'] == 'cross_k'
        assert strategy_identity()['name'] == 'halving_cross_k_v2'
        print(json.dumps({'status': 'passed', 'small_boundaries': checks,
                          'large_coarse_and_cross_k': True, 'version_changed': True}))


if __name__ == '__main__':
    main()
