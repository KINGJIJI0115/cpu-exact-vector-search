"""Integrated API correctness, real compact ownership and complete-profile lifecycle."""
import argparse
import copy
import gc
import json
import os
import tempfile
import weakref
from pathlib import Path
from unittest.mock import patch

import numpy as np
from integrated import SearchIndex, read_selection, save_selection, digest, mode_block, candidates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cpu', type=int, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    rng = np.random.default_rng(2026120508)
    counts = {'searches': 0, 'cache_cases': 0, 'rejections': 0, 'ownership': 0}
    for domain in ['byte', 'float']:
        d = 128 if domain == 'byte' else 25
        x = (rng.integers(0, 256, (33, d)).astype('float32') if domain == 'byte'
             else rng.normal(size=(33, d)).astype('float32'))
        x[1] = x[0]
        for layout in ['legacy', 'compact']:
            for strategy in ['full', 'halving']:
                with SearchIndex(x, layout=layout, strategy=strategy) as index:
                    assert index.actual_layout == ('compact' if layout == 'compact' and domain == 'byte' else 'legacy')
                    for nq in [1, 2, 4, 8, 9]:
                        q = x[:nq].copy()
                        distances = ((q[:, None].astype('float64') - x[None].astype('float64')) ** 2).sum(axis=2)
                        order = np.argsort(distances, axis=1, kind='stable')
                        for k in [1, 10, len(x)]:
                            for mode in index.candidate_modes(nq, domain):
                                ds, ids = index.forced(q, k, mode)
                                truth = np.take_along_axis(distances, ids, axis=1)
                                if domain == 'byte':
                                    np.testing.assert_array_equal(ids, order[:, :k])
                                    np.testing.assert_array_equal(ds, truth)
                                else:
                                    np.testing.assert_allclose(ds, truth, rtol=1e-5, atol=1e-4)
                                    np.testing.assert_allclose(truth, np.sort(distances, axis=1)[:, :k], rtol=1e-5, atol=1e-6)
                                counts['searches'] += 1
                    q = x[:8].copy()
                    mode = 200 if domain == 'byte' else 120
                    key = index.key(8, 10, domain)
                    entry = dict(layout=index.actual_layout, database_hash=index.database_hash,
                                 n=33, d=d, nq=8, k=10, kind=domain, mode=mode,
                                 block=mode_block(mode), validated=True, label='synthetic')
                    payload = dict(schema=2, identity=index.identity, entries={key: entry}, complete=True)
                    with tempfile.TemporaryDirectory() as folder:
                        file = Path(folder) / 'profile.json'
                        index.load_profile(file)
                        index.search(q, 10)
                        assert index.last_mode == 7
                        counts['cache_cases'] += 1
                        save_selection(file, payload)
                        before = file.read_bytes()
                        index.load_profile(file)
                        index.search(q, 10)
                        assert index.last_mode == mode and index.profile_status == 'matched'
                        counts['cache_cases'] += 1
                        with patch('integrated.os.replace', side_effect=OSError('injected interrupted write')):
                            try:
                                save_selection(file, payload)
                            except OSError:
                                pass
                            else:
                                raise AssertionError('Injected write failure ignored')
                        assert file.read_bytes() == before and list(Path(folder).glob('*.tmp')) == []
                        counts['cache_cases'] += 1
                        bad_payloads = []
                        for field, value in [('complete', False), ('schema', 1), ('entries', []), ('entries', {key: None})]:
                            p = copy.deepcopy(payload); p[field] = value; bad_payloads.append(p)
                        for field, value in [('mode', 7.0), ('mode', 999), ('block', 999), ('nq', 0),
                                             ('k', 34), ('validated', False), ('database_hash', 'x' * 64)]:
                            p = copy.deepcopy(payload); p['entries'][key][field] = value; bad_payloads.append(p)
                        for field, value in [('layout', 'changed'), ('compact_library', 'changed'), ('strategy', {'name': 'changed'})]:
                            p = copy.deepcopy(payload); p['identity'][field] = value; bad_payloads.append(p)
                        p = copy.deepcopy(payload); p['identity']['legacy']['affinity'] = [-1]; bad_payloads.append(p)
                        p = copy.deepcopy(payload); p['entries'] = {'wrong database/config key': entry}; bad_payloads.append(p)
                        for p in bad_payloads:
                            file.write_text(json.dumps({'payload': p, 'sha256': digest(p)}))
                            index.load_profile(file); index.search(q, 10)
                            assert index.last_mode == 7 and index.profile_status != 'matched'
                            counts['cache_cases'] += 1
                        for malformed in ['{broken', '[]', '{"payload": null}', json.dumps({'payload': payload, 'sha256': 'bad'})]:
                            file.write_text(malformed); index.load_profile(file); index.search(q, 10)
                            assert index.last_mode == 7
                            counts['cache_cases'] += 1
                        # A valid profile for a different database has no matching lookup entry.
                        save_selection(file, payload)
                        altered = x.copy(); altered[-1, 0] += -1 if domain == 'byte' and altered[-1, 0] == 255 else 1
                        with SearchIndex(altered, layout, strategy, file) as other:
                            other.search(q, 10); assert other.last_mode == 7
                        counts['cache_cases'] += 1
                    for bad in [0, 34, 1.5, True]:
                        try:
                            index.search(q, bad)
                        except (ValueError, RuntimeError):
                            counts['rejections'] += 1
                        else:
                            raise AssertionError('Invalid K accepted')
                try:
                    index.search(q, 10)
                except RuntimeError:
                    counts['rejections'] += 1
                else:
                    raise AssertionError('Closed index accepted')
    for dtype in ['float32', 'uint8']:
        source = rng.integers(0, 256, (17, 128)).astype(dtype)
        reference = weakref.ref(source)
        with SearchIndex(source) as index:
            assert index.owned_float_bytes == 0 and index.payload_bytes == 24 * 132
            del source
            gc.collect()
            assert reference() is None
            index.search(np.zeros((1, 128), np.float32), 1)
            counts['ownership'] += 1
    record = dict(status='passed', **counts,
                  scope='Both layouts and strategies, exact integer and float checks, host/build/layout/strategy cache rejection, failed atomic writes, input release and closed-index rejection')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
