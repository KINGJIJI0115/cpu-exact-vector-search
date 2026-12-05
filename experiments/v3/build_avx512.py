"""Build a separate guarded candidate, without changing the AVX2 library."""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    base = ROOT / 'experiments/v3/build/compact.cpp'
    extra = ROOT / 'experiments/v3/avx512_candidate.cpp'
    out = ROOT / 'experiments/v3/build/avx512'
    out.mkdir(parents=True, exist_ok=True)
    cpp = out / 'candidate.cpp'
    cpp.write_text(base.read_text() + '\n' + extra.read_text())
    shutil.copy2(ROOT / 'experiments/v3/build/benchmark.cpp', out / 'benchmark.cpp')
    flags = ['-std=c++17', '-O3', '-mavx2', '-mfma', '-ffp-contract=off', '-shared', '-fPIC']
    subprocess.run(['g++', *flags, str(cpp), '-o', str(out / 'candidate.so')], check=True)
    record = dict(status='passed', base_source_sha256=sha(base), candidate_source_sha256=sha(extra),
                  generated_sha256=sha(cpp), library_sha256=sha(out / 'candidate.so'),
                  source_sha256=sha(__file__), flags=flags,
                  compiler=subprocess.check_output(['g++', '--version'], text=True))
    (out / 'build.json').write_text(json.dumps(record, indent=2) + '\n')
    return record


if __name__ == '__main__': print(json.dumps(build()))
