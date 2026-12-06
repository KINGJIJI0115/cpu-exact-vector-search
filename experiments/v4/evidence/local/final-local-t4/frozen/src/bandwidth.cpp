// Logical 2-read/1-write triad bandwidth, not a hardware DRAM counter.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <thread>
#include <vector>
#include <pthread.h>
#include <sched.h>
int main(int argc,char** argv){
    if(argc<2)return 2;std::vector<int> cpus;
    for(int i=1;i<argc;++i)cpus.push_back(std::atoi(argv[i]));
    constexpr size_t n=16*1024*1024;double *a,*b,*c;
    if(posix_memalign((void**)&a,64,n*8)||posix_memalign((void**)&b,64,n*8)||posix_memalign((void**)&c,64,n*8))return 3;
    pthread_barrier_t barrier;pthread_barrier_init(&barrier,nullptr,cpus.size());
    std::vector<double> seconds(8);std::vector<int> errors(cpus.size());
    auto work=[&](size_t tid){cpu_set_t mask;CPU_ZERO(&mask);CPU_SET(cpus[tid],&mask);errors[tid]=pthread_setaffinity_np(pthread_self(),sizeof(mask),&mask);
        size_t begin=n*tid/cpus.size(),end=n*(tid+1)/cpus.size();
        for(size_t j=begin;j<end;++j){a[j]=0;b[j]=1+(j%7);c[j]=2+(j%11);}
        for(int repeat=0;repeat<8;++repeat){pthread_barrier_wait(&barrier);auto start=std::chrono::steady_clock::now();
            for(size_t j=begin;j<end;++j)a[j]=b[j]+3*c[j];
            pthread_barrier_wait(&barrier);if(tid==0)seconds[repeat]=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        }
    };
    std::vector<std::thread> workers;for(size_t t=1;t<cpus.size();++t)workers.emplace_back(work,t);work(0);for(auto& t:workers)t.join();
    if(std::any_of(errors.begin(),errors.end(),[](int e){return e!=0;}))return 4;
    double sum=0;for(size_t i=0;i<n;i+=4096)sum+=a[i];
    std::printf("{\"threads\":%zu,\"array_bytes\":%zu,\"logical_bytes_per_repeat\":%zu,\"checksum\":%.0f,\"seconds\":[",cpus.size(),n*8,n*24,sum);
    for(int r=1;r<8;++r)std::printf("%s%.9f",r==1?"":",",seconds[r]);std::printf("]}\n");
    pthread_barrier_destroy(&barrier);free(a);free(b);free(c);
}
