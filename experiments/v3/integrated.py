"""Common search/cache interface for compact D128 integers and legacy floats."""
import ctypes as ct
import json
import os
import tempfile
from pathlib import Path
import numpy as np

from compact import CompactIndex, ROOT
from adaptive import AdaptiveIndex, candidates, digest, identity as legacy_identity
from avx512_candidate import Candidate
from candidate_registry import AVX512_MODES, REGISTRY_VERSION, avx512_available, candidate_modes, mode_block
from halving_policy import strategy_identity
from integrated_build import sha

PROTOCOL = {'version': 1, 'repeats': 5, 'threshold': 1.03,
            'split_seed': 2026122501, 'train_seed': 202600, 'validation_seed': 202700}


def runtime_identity(layout='compact', strategy='halving'):
    if layout not in ['legacy', 'compact'] or strategy not in ['full', 'halving']:
        raise ValueError('Unknown layout or calibration strategy')
    policy = strategy_identity() if strategy == 'halving' else {'name': 'full_v2_candidates'}
    return {'schema': 2, 'layout': layout, 'strategy': policy, 'protocol': PROTOCOL,
            'legacy': legacy_identity(),
            'sources': {p: sha(ROOT / 'experiments/v3' / p) for p in
                        ['integrated.py', 'calibrate_integrated.py', 'compact.py', 'build_compact.py',
                         'candidate_registry.py', 'avx512_candidate.py', 'build_avx512.py']},
            'compact_library': sha(ROOT / 'experiments/v3/build/compact.so'),
            'avx512_library': sha(ROOT / 'experiments/v3/build/avx512/candidate.so'),
            'capabilities': {'avx512': avx512_available()},
            'candidate_registry': REGISTRY_VERSION,
            'scope_source': sha(ROOT / 'autotune_v2/goal_scope.json'),
            'validation_source': sha(ROOT / 'autotune_v2/calibrate.py'),
            'oracle_source': sha(ROOT / 'autotune_v2/oracle_cache.py')}


def entry_key(row):
    return f"{row['layout']}:{row['database_hash']}:{row['n']}:{row['d']}:{row['nq']}:{row['k']}:{row['kind']}"


def valid_entry(key, row, expected):
    if not isinstance(row, dict) or row.get('validated') is not True:
        return False
    if any(type(row.get(f)) is not int for f in ['n', 'd', 'nq', 'k', 'mode', 'block']):
        return False
    if not (1 <= row['k'] <= row['n'] <= 2147483640 and 1 <= row['d'] and 1 <= row['nq'] <= 2147483640):
        return False
    if row.get('layout') not in ['compact', 'legacy'] or row.get('kind') not in ['byte', 'float']:
        return False
    if row['layout'] == 'compact' and (row['d'] != 128 or row['kind'] != 'byte'):
        return False
    database = row.get('database_hash')
    if not isinstance(database, str) or len(database) != 64 or any(c not in '0123456789abcdef' for c in database):
        return False
    modes = candidate_modes(row['kind'], row['d'], row['nq'], row['layout'], row['n'],
                            expected.get('capabilities', {}).get('avx512') is True)
    return (key == entry_key(row) and row['mode'] in modes
            and row['block'] == mode_block(row['mode']))


def read_selection(path, expected):
    if path is None:
        return None, 'missing; default kernel'
    try:
        wrapped = json.loads(Path(path).read_text())
        payload = wrapped['payload']
        if wrapped['sha256'] != digest(payload):
            return None, 'checksum mismatch; default kernel'
        if payload.get('schema') != 2 or payload.get('complete') is not True:
            return None, 'incomplete or unsupported; default kernel'
        if payload['identity'] != expected:
            return None, 'machine/build/layout/strategy changed; default kernel'
        if not isinstance(payload.get('entries'), dict):
            return None, 'invalid entries; default kernel'
        if not all(valid_entry(k, e, expected) for k, e in payload['entries'].items()):
            return None, 'invalid entry; default kernel'
        if any(e['layout'] != 'legacy' for e in payload['entries'].values()) and expected['layout'] == 'legacy':
            return None, 'layout mismatch; default kernel'
        return payload, 'matched'
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None, 'missing or invalid; default kernel'


def save_selection(path, payload):
    """Atomic complete-profile replacement; a failed calibration leaves old choices."""
    if payload.get('complete') is not True:
        raise ValueError('Only complete validated profiles may be published')
    if not all(valid_entry(k, e, payload['identity']) for k, e in payload['entries'].items()):
        raise ValueError('Invalid selection entry')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, prefix=path.name + '.',
                                         suffix='.tmp', delete=False) as stream:
            temp = Path(stream.name)
            json.dump({'payload': payload, 'sha256': digest(payload)}, stream, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


class SearchIndex:
    """Search never calibrates. Explicit compact D128 input must be integral 0..255."""
    def __init__(self, x, layout='compact', strategy='halving', profile=None):
        self._backend = None
        self._avx512 = None
        self.identity = runtime_identity(layout, strategy)
        if getattr(x, 'ndim', None) != 2:
            raise ValueError('Expected an N x D array')
        self.actual_layout = 'compact' if layout == 'compact' and x.shape[1] == 128 else 'legacy'
        self._backend = CompactIndex(x) if self.actual_layout == 'compact' else AdaptiveIndex(x)
        self.n, self.d = self._backend.n, self._backend.d
        self.database_hash = self._backend.database_hash
        self.database_kind = 'byte' if self.actual_layout == 'compact' else self._backend.database_kind
        if self.actual_layout == 'compact' and self.identity['capabilities']['avx512']:
            self._avx512 = Candidate(self._backend)
            if not self._avx512.available:
                raise RuntimeError('CPU capability changed during index creation')
        self.entries = {}
        self.profile_status = 'missing; default kernel'
        self.last_mode = 7
        if profile is not None:
            self.load_profile(profile)

    def load_profile(self, path):
        payload, self.profile_status = read_selection(path, self.identity)
        self.entries = payload['entries'] if payload else {}

    def key(self, nq, k, kind):
        return entry_key(dict(layout=self.actual_layout, database_hash=self.database_hash,
                              n=self.n, d=self.d, nq=nq, k=k, kind=kind))

    def prepare(self, q, k):
        if self._backend is None:
            raise RuntimeError('Closed index')
        if isinstance(k, (bool, np.bool_)) or not isinstance(k, (int, np.integer)):
            raise ValueError('K must be an integer')
        if self.actual_layout == 'compact':
            return self._backend.prepare(q, k), 'byte'
        return self._backend.prepare(q, k)

    def search(self, q, k):
        q, kind = self.prepare(q, k)
        row = self.entries.get(self.key(len(q), k, kind), {})
        mode = row.get('mode', 7)
        if (type(mode) is not int or mode not in self.candidate_modes(len(q), kind)
                or row.get('block', mode_block(mode)) != mode_block(mode)):
            mode = 7
        self.last_mode = mode
        return self._invoke(q, k, mode)

    def forced(self, q, k, mode):
        q, kind = self.prepare(q, k)
        if type(mode) is not int or mode not in self.candidate_modes(len(q), kind):
            raise ValueError('Inapplicable candidate')
        self.last_mode = mode
        return self._invoke(q, k, mode)

    def candidate_modes(self, nq, kind):
        return candidate_modes(kind, self.d, nq, self.actual_layout, self.n,
                               self._avx512 is not None and self._avx512.available)

    def _invoke(self, q, k, mode):
        if mode in AVX512_MODES:
            return self._avx512.invoke(q, k, *AVX512_MODES[mode])
        return self._backend.invoke(q, k, mode)

    @property
    def payload_bytes(self):
        if self._backend is None:
            raise RuntimeError('Closed index')
        if self.actual_layout == 'compact':
            return self._backend.payload_bytes
        result = 0
        for name in ['packed_storage_bytes', 'v2_norm_storage']:
            fn = getattr(self._backend.lib, name)
            fn.argtypes, fn.restype = [ct.c_void_p], ct.c_size_t
            result += int(fn(self._backend.handle))
        return result

    @property
    def owned_float_bytes(self):
        return self._backend.x.nbytes if self.actual_layout == 'legacy' else 0

    def close(self):
        self._avx512 = None
        if self._backend is not None:
            self._backend.close()
            self._backend = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def __del__(self):
        if getattr(self, '_backend', None) is not None:
            self.close()


class CalibrationView:
    """Reference input is owned by calibration, never retained by compact search."""
    def __init__(self, index, reference):
        self.index = index
        self.x = reference

    def __getattr__(self, name):
        return getattr(self.index, name)
