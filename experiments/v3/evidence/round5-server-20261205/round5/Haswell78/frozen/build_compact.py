"""Add compact-only entry points to preserved generated v2 kernels."""
import hashlib,json,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXTRA=r'''
extern "C" void* compact_create_u8(const unsigned char* x,int n,int d){
    if(!x || n<1 || n>2147483640 || d!=128)return nullptr;
    try{
        std::unique_ptr<Packed> p(new Packed{n,d,{}});
        p->bytes.resize(size_t((n+7)/8)*128*8);
        p->norms.assign(size_t((n+7)/8)*8,0);
        for(int b=0;b<n;b+=8)for(int j=0;j<64;++j)for(int l=0;l<8;++l)for(int s=0;s<2;++s){
            unsigned char v=b+l<n?x[size_t(b+l)*128+j*2+s]:0;
            p->bytes[size_t(b/8)*1024+j*16+l*2+s]=v;
            p->norms[b+l]+=int(v)*int(v);
        }
        return p.release();
    }catch(...){return nullptr;}
}
extern "C" void* compact_create_f32(const float* x,int n,int d){
    if(!x || n<1 || n>2147483640 || d!=128 || !byte_coordinates(x,size_t(n)*d,d))return nullptr;
    try{
        std::unique_ptr<Packed> p(new Packed{n,d,{}});
        make_byte_layout(*p,x);
        return p.release();
    }catch(...){return nullptr;}
}
extern "C" int compact_search(void* ptr,const float* q,int nq,int k,int mode,int block,float* ds,int* ids){
    if(!ptr || !q || !ds || !ids)return 2;
    auto& p=*static_cast<Packed*>(ptr);
    if(p.d!=128 || p.bytes.empty() || p.aligned || !p.a.empty() || nq<1 || k<1 || k>p.n || block<8 || block%8)return 2;
    if(!byte_coordinates(q,size_t(nq)*p.d,p.d))return 3;
    switch(mode){case 7:case 100:case 101:case 102:case 103:case 110:case 111:case 112:case 113:case 200:case 201:break;default:return 4;}
    return packed_tuned(ptr,q,nq,k,mode,block,ds,ids);
}
extern "C" size_t compact_payload(void* ptr){auto& p=*static_cast<Packed*>(ptr);return p.bytes.capacity()+p.norms.capacity()*sizeof(int32_t)+p.a.capacity()*sizeof(float);}
extern "C" size_t compact_float_payload(void* ptr){return static_cast<Packed*>(ptr)->a.capacity()*sizeof(float);}
'''

def build():
    source=ROOT/'autotune_v2/src/autotune_kernels.cpp'
    if not source.exists():raise RuntimeError('Build autotune_v2 first in this isolated workspace')
    out=ROOT/'experiments/v3/build';out.mkdir(parents=True,exist_ok=True)
    cpp=out/'compact.cpp';cpp.write_text(source.read_text()+EXTRA)
    shutil.copy2(ROOT/'autotune_v2/src/benchmark.cpp',out/'benchmark.cpp')
    flags=['-std=c++17','-O3','-mavx2','-mfma','-ffp-contract=off','-shared','-fPIC']
    subprocess.run(['g++',*flags,str(cpp),'-o',str(out/'compact.so')],check=True)
    record={'v2_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(cpp.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256((out/'compact.so').read_bytes()).hexdigest(),'flags':flags,'compiler':subprocess.check_output(['g++','--version'],text=True)}
    (out/'build.json').write_text(json.dumps(record,indent=2));return record
if __name__=='__main__':print(json.dumps(build()))
