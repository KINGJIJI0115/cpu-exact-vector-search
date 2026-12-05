"""Build both v3 paths once; validate sources/compiler/products before reuse."""
import fcntl
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'autotune_v2'))
from build_kernels import build as build_legacy
from build_compact import build as build_compact
from build_avx512 import build as build_avx512

INPUTS = ['autotune/src/autotune_kernels.cpp', 'autotune/src/benchmark.cpp',
          'autotune_v2/build_kernels.py', 'experiments/v2/build_candidates.py',
          'experiments/v2/build_profile.py', 'experiments/v3/build_compact.py',
          'experiments/v3/integrated_build.py', 'experiments/v3/build_avx512.py',
          'experiments/v3/avx512_candidate.cpp']
PRODUCTS = ['autotune_v2/build/libautotune.so', 'autotune_v2/build/build.json',
            'autotune_v2/src/autotune_kernels.cpp', 'autotune_v2/src/benchmark.cpp',
            'experiments/v3/build/compact.so', 'experiments/v3/build/compact.cpp',
            'experiments/v3/build/build.json',
            'experiments/v3/build/avx512/candidate.so',
            'experiments/v3/build/avx512/candidate.cpp',
            'experiments/v3/build/avx512/benchmark.cpp',
            'experiments/v3/build/avx512/build.json']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ensure_build(force=False):
    out = ROOT / 'experiments/v3/build'
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'integrated.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        inputs = {p: sha(ROOT / p) for p in INPUTS}
        compiler = subprocess.check_output(['g++', '--version'], text=True)
        manifest = out / 'integrated-build.json'
        try:
            old = json.loads(manifest.read_text())
            valid = (old['inputs'] == inputs and old['compiler'] == compiler and
                     all(sha(ROOT / p) == old['products'][p] for p in PRODUCTS))
        except (OSError, KeyError, ValueError, TypeError):
            valid = False
        if valid and not force:
            return {'reused': True, 'manifest': old}
        build_legacy()
        build_compact()
        build_avx512()
        record = {'inputs': inputs, 'compiler': compiler,
                  'products': {p: sha(ROOT / p) for p in PRODUCTS}}
        temporary = manifest.with_suffix('.tmp')
        temporary.write_text(json.dumps(record, indent=2) + '\n')
        temporary.replace(manifest)
        return {'reused': False, 'manifest': record}


if __name__ == '__main__':
    print(json.dumps(ensure_build(), indent=2))
