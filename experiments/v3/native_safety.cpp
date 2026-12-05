// Standalone sanitizer checks for the compact ABI; no Python runtime involved.
#include "build/compact.cpp"
#include <cassert>
#include <limits>
#include <iostream>
int main(){
    int cases=0;
    for(int n: {1,7,17,129}){
        std::vector<unsigned char> x(size_t(n)*128);
        for(size_t i=0;i<x.size();++i)x[i]=static_cast<unsigned char>((i*37+19)%256);
        for(int j=0;j<128;++j)x[j]=0;
        void* h=compact_create_u8(x.data(),n,128);assert(h);
        assert(compact_float_payload(h)==0);
        for(int nq:{1,2,4,8,9})for(int k:{1,n}){
            std::vector<float> q(size_t(nq)*128),ds(size_t(nq)*k);std::vector<int> ids(size_t(nq)*k);
            for(size_t i=0;i<q.size();++i)q[i]=float((i*13+11)%256);
            std::vector<std::vector<std::pair<int,int>>> exact(nq);
            for(int qi=0;qi<nq;++qi){
                for(int b=0;b<n;++b){int sum=0;for(int j=0;j<128;++j){int v=int(x[size_t(b)*128+j])-int(q[size_t(qi)*128+j]);sum+=v*v;}exact[qi].push_back({sum,b});}
                std::sort(exact[qi].begin(),exact[qi].end());
            }
            for(int mode:{7,100,101,102,103,110,111,112,113,200,201})for(int block:{8,128,256,512}){
                assert(compact_search(h,q.data(),nq,k,mode,block,ds.data(),ids.data())==0);
                for(int qi=0;qi<nq;++qi)for(int j=0;j<k;++j){assert(ds[size_t(qi)*k+j]==exact[qi][j].first);assert(ids[size_t(qi)*k+j]==exact[qi][j].second);}
                ++cases;
            }
            assert(compact_search(h,q.data(),nq,k,120,256,ds.data(),ids.data())==4);
            q[0]=std::numeric_limits<float>::quiet_NaN();assert(compact_search(h,q.data(),nq,k,7,256,ds.data(),ids.data())==3);
        }
        packed_destroy(h);
        std::vector<float> f(x.begin(),x.end());h=compact_create_f32(f.data(),n,128);assert(h);packed_destroy(h);
        f[0]=.5f;assert(!compact_create_f32(f.data(),n,128));assert(!compact_create_u8(x.data(),n,127));
    }
    std::cout<<"{\"status\":\"passed\",\"native_cases\":"<<cases<<",\"asan_ubsan\":true}\n";
}
