"""Preserve v3 arithmetic; adapt only index ownership and add the native scheduler."""
import argparse,hashlib,json,subprocess,sys,fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(force=False):
    sys.path.insert(0,str(ROOT/'experiments/v3'))
    from integrated_build import ensure_build
    prior=ensure_build();out=HERE/'build';out.mkdir(exist_ok=True)
    with (out/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        inputs={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'experiments/v3/build/compact.cpp',ROOT/'experiments/v3/avx512_candidate.cpp',HERE/'src/buffer.hpp',HERE/'src/runtime.cpp',Path(__file__)]}
        flags=['-std=c++17','-O3','-mavx2','-mfma','-ffp-contract=off','-fPIC','-pthread','-shared']
        compiler=subprocess.check_output(['g++','--version'],text=True)
        record=out/'build.json';lib=out/'libv4.so'
        if record.exists() and not force:
            old=json.loads(record.read_text())
            if old['inputs']==inputs and old['compiler']==compiler and lib.exists() and old['library_sha256']==sha(lib):return old
        source=(ROOT/'experiments/v3/build/compact.cpp').read_text()
        old='struct Packed {int n,d;std::vector<float> a;std::vector<unsigned char> bytes;std::vector<int32_t> norms;float* aligned=nullptr;};'
        new='struct Packed {int n,d;V4Buffer<float> a;V4Buffer<unsigned char> bytes;V4Buffer<int32_t> norms;float* aligned=nullptr;};'
        assert source.count(old)==1,'v3 Packed representation changed'
        source=source.replace(old,new).replace('std::vector<float>(static_cast<size_t>((n+7)/8)*d*8+16)','V4Buffer<float>(static_cast<size_t>((n+7)/8)*d*8+16)')
        source=(HERE/'src/buffer.hpp').read_text()+'\n'+source+'\n'+(ROOT/'experiments/v3/avx512_candidate.cpp').read_text()+'\n'+(HERE/'src/runtime.cpp').read_text()
        cpp=out/'v4.cpp';cpp.write_text(source)
        (out/'benchmark.cpp').write_bytes((ROOT/'experiments/v3/build/benchmark.cpp').read_bytes())
        subprocess.run(['g++',*flags,str(cpp),'-o',str(lib)],check=True)
        result=dict(inputs=inputs,compiler=compiler,flags=flags,generated_sha256=sha(cpp),library_sha256=sha(lib),v3_build=prior['manifest'])
        record.write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--force',action='store_true');a=p.parse_args();print(json.dumps(build(a.force),indent=2))
