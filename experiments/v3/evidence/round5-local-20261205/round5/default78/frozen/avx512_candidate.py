"""Guarded AVX-512 entry point over an existing compact index."""
import ctypes as ct
import numpy as np
from compact import ROOT

VARIANTS = [(8, 128), (8, 256), (16, 128), (16, 256)]


class Candidate:
    def __init__(self, compact_index):
        self.index = compact_index
        self.lib = ct.CDLL(str(ROOT / 'experiments/v3/build/avx512/candidate.so'))
        self.lib.v3_avx512_supported.argtypes = []
        self.lib.v3_avx512_supported.restype = ct.c_int
        fp = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
        ip = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
        self.lib.v3_avx512_search.argtypes = [ct.c_void_p, fp, ct.c_int, ct.c_int, ct.c_int, ct.c_int, fp, ip]
        self.available = bool(self.lib.v3_avx512_supported())

    def search(self, q, k, rows=8, block=128):
        q = self.index.prepare(q, k)
        return self.invoke(q, k, rows, block)

    def invoke(self, q, k, rows=8, block=128):
        """Execute after the owning public index has validated the query."""
        if not self.available: raise RuntimeError('AVX-512F/BW unavailable; retain the AVX2 path')
        if (rows, block) not in VARIANTS: raise ValueError('Unknown prototype variant')
        ds = np.empty((len(q), k), 'float32')
        ids = np.empty((len(q), k), 'int32')
        code = self.lib.v3_avx512_search(self.index.handle, q, len(q), k, rows, block, ds, ids)
        if code: raise RuntimeError(f'AVX-512 candidate rejected input: {code}')
        return ds, ids
