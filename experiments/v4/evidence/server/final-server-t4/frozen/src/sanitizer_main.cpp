// Compile after the same generated v4.cpp that is used in the public library.
#include <iostream>
#include <random>
int main(){
    cpu_set_t allowed;CPU_ZERO(&allowed);sched_getaffinity(0,sizeof(allowed),&allowed);
    std::vector<int> cpus;for(int i=0;i<CPU_SETSIZE && cpus.size()<4;++i)if(CPU_ISSET(i,&allowed))cpus.push_back(i);
    std::mt19937 rng(20261206);int checks=0;
    for(int d:{25,128})for(int n:{7,17,73,257}){
        std::vector<float> x(size_t(n)*d),q(size_t(17)*d);
        for(auto& v:x)v=d==128?float(rng()%256):float(int(rng()%201)-100)/17;
        for(auto& v:q)v=d==128?float(rng()%256):float(int(rng()%201)-100)/19;
        for(int j=0;j<d;++j)x[d+j]=x[j];
        auto h=v4_create(x.data(),n,d,d==128);if(!h)return 10;
        if(v4_threads(h,cpus.data(),cpus.size()))return 11;
        for(int nq:{1,8,17})for(int k:{1,7})for(int tn:{1,2,4}){
            int tq=int(cpus.size())/tn;
            if(tq<1 || int(cpus.size())%tn || tq>(nq>=8?(nq+7)/8:nq) || tn>(n+7)/8)continue;
            std::vector<float> distances(size_t(nq)*k);std::vector<int> ids(size_t(nq)*k);
            for(int repeat=0;repeat<3;++repeat){
                if(v4_search(h,q.data(),nq,k,7,tq,tn,distances.data(),ids.data()))return 12;
                for(int qi=0;qi<nq;++qi){std::vector<std::pair<double,int>> expected;
                    for(int j=0;j<n;++j){double sum=0;for(int z=0;z<d;++z){double delta=double(q[size_t(qi)*d+z])-double(x[size_t(j)*d+z]);sum+=delta*delta;}expected.emplace_back(sum,j);}
                    std::sort(expected.begin(),expected.end());
                    for(int j=0;j<k;++j){size_t at=size_t(qi)*k+j;if(ids[at]!=expected[j].second || std::abs(double(distances[at])-expected[j].first)>1e-5*std::max(1.,expected[j].first))return 13;}
                }++checks;
            }
        }
        v4_destroy(h);
    }
    std::cout<<"{\"status\":\"passed\",\"native_cases\":"<<checks<<"}\n";return 0;
}
