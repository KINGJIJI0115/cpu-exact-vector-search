"""One capability/layout policy for training, saved choices and public search."""
import ctypes as ct
from functools import lru_cache
from compact import ROOT
from adaptive import candidates as legacy_candidates, mode_block as legacy_block

AVX512_MODES = {300: (8, 128), 301: (8, 256), 302: (16, 128), 303: (16, 256)}
REGISTRY_VERSION = 1


@lru_cache(maxsize=1)
def avx512_available():
    # The library and this entry point are baseline AVX2; only target functions
    # contain AVX-512 instructions. GCC's runtime CPU check gates their use.
    library = ct.CDLL(str(ROOT / 'experiments/v3/build/avx512/candidate.so'))
    library.v3_avx512_supported.argtypes = []
    library.v3_avx512_supported.restype = ct.c_int
    return bool(library.v3_avx512_supported())


def candidate_modes(kind, d, nq, layout, n, available):
    modes = legacy_candidates(kind, d, nq)
    if (available and layout == 'compact' and kind == 'byte' and d == 128
            and 8 <= nq <= 2147483631 and 1 <= n <= 2147483391):
        modes = modes + list(AVX512_MODES)
    return modes


def mode_block(mode):
    return AVX512_MODES[mode][1] if mode in AVX512_MODES else legacy_block(mode)
