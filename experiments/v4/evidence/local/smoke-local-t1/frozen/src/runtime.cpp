// Appended to the mechanically adapted, preserved v3 kernel source.
#include <thread>
#include <mutex>
#include <condition_variable>
#include <functional>
#include <queue>
#include <chrono>
#include <pthread.h>
#include <sched.h>
#include <atomic>

using Clock4=std::chrono::steady_clock;
static double elapsed4(Clock4::time_point t){return std::chrono::duration<double>(Clock4::now()-t).count();}

class V4Pool {
    std::vector<std::thread> workers;
    std::mutex mu,invocation;
    std::condition_variable start,done;
    std::function<void(int)> job;
    size_t epoch=0;int pending=0;bool stop=false;
    std::vector<int> cpus;
    std::atomic<int> pin_error{0};
public:
    explicit V4Pool(const int* ids,int n):cpus(ids,ids+n){
        try{for(int i=1;i<n;++i)workers.emplace_back([this,i]{
            cpu_set_t mask;CPU_ZERO(&mask);CPU_SET(cpus[i],&mask);
            int pin=pthread_setaffinity_np(pthread_self(),sizeof(mask),&mask);
            if(pin)pin_error.store(pin);
            size_t seen=0;
            std::unique_lock<std::mutex> lock(mu);
            for(;;){start.wait(lock,[&]{return stop || seen!=epoch;});if(stop)return;
                seen=epoch;lock.unlock();
                // Pinning is checked by the caller before pool construction too.
                if(!pin)job(i);lock.lock();if(--pending==0)done.notify_one();
            }
        });}catch(...){
            {std::lock_guard<std::mutex> lock(mu);stop=true;}start.notify_all();
            for(auto& t:workers)t.join();throw;
        }
    }
    ~V4Pool(){{std::lock_guard<std::mutex> lock(mu);stop=true;}start.notify_all();for(auto& t:workers)t.join();}
    void run(std::function<void(int)> f){
        std::lock_guard<std::mutex> call(invocation);
        cpu_set_t previous,one;pthread_getaffinity_np(pthread_self(),sizeof(previous),&previous);
        CPU_ZERO(&one);CPU_SET(cpus[0],&one);
        if(pthread_setaffinity_np(pthread_self(),sizeof(one),&one))throw std::runtime_error("CPU pin failed");
        {std::lock_guard<std::mutex> lock(mu);job=std::move(f);pending=int(workers.size());++epoch;}
        start.notify_all();job(0);
        {std::unique_lock<std::mutex> lock(mu);done.wait(lock,[&]{return pending==0;});job=nullptr;}
        pthread_setaffinity_np(pthread_self(),sizeof(previous),&previous);
        if(pin_error.load())throw std::runtime_error("Worker CPU pin failed");
    }
};

struct alignas(64) V4Slot {
    V4Buffer<float> distances; V4Buffer<int> ids;
    int qb=0,qe=0,nb=0,ne=0,kk=0,code=0;double scan=0;
};
struct V4Index {
    std::unique_ptr<Packed> p;
    std::unique_ptr<V4Pool> pool;
    std::unique_ptr<V4Slot[]> slots;
    std::mutex call;int threads=1;double last_scan_max=0,last_scan_sum=0,last_merge=0;
    explicit V4Index(Packed* value):p(value){}
};

static int run4(Packed& p,const float* q,int nq,int k,int mode,float* ds,int* ids){
    if(mode>=300 && mode<=303)return v3_avx512_search(&p,q,nq,k,mode<302?8:16,mode%2?256:128,ds,ids);
    int native=mode,block=256;
    if(mode>=200 && mode<=203){native=mode==203?201:200;block=mode==200?128:mode==202?512:256;}
    if(p.d==128 && !p.bytes.empty() && !p.aligned)return compact_search(&p,q,nq,k,native,block,ds,ids);
    return packed_tuned(&p,q,nq,k,native,block,ds,ids);
}

extern "C" void* v4_create(const float* x,int n,int d,int compact){
    if(!x || n<1 || n>2147483391 || d<1 || d>65536 || (compact && d!=128))return nullptr;
    try{Packed* p=static_cast<Packed*>(compact?compact_create_f32(x,n,d):packed_create(x,n,d));
        if(!p)return nullptr;if(!compact){p->bytes.bind(nullptr,0);p->norms.bind(nullptr,0);}return new V4Index(p);
    }catch(...){return nullptr;}
}
extern "C" void* v4_bind(int n,int d,int compact,void* values,void* norms){
    if(n<1 || n>2147483391 || d<1 || d>65536 || !values || uintptr_t(values)%64 || (compact && (d!=128 || !norms || uintptr_t(norms)%64)))return nullptr;
    try{std::unique_ptr<Packed> p(new Packed{n,d,{}});size_t padded=(size_t(n)+7)/8*8;
        if(compact){p->bytes.bind(static_cast<unsigned char*>(values),padded*128);p->norms.bind(static_cast<int32_t*>(norms),padded);}
        else{p->aligned=static_cast<float*>(values);p->a.bind(p->aligned,padded*d);}
        return new V4Index(p.release());
    }catch(...){return nullptr;}
}
extern "C" void v4_destroy(void* h){delete static_cast<V4Index*>(h);}
extern "C" void* v4_part(void* h,int part,size_t* bytes){
    if(!h || !bytes)return nullptr;auto& p=*static_cast<V4Index*>(h)->p;size_t padded=(size_t(p.n)+7)/8*8;
    if(part==0){*bytes=p.bytes.empty()?padded*p.d*sizeof(float):p.bytes.size();return p.bytes.empty()?static_cast<void*>(p.aligned):p.bytes.data();}
    if(part==1){*bytes=p.norms.size()*sizeof(int32_t);return p.norms.data();}*bytes=0;return nullptr;
}
extern "C" int v4_threads(void* h,const int* cpus,int n){
    if(!h || !cpus || n<1 || n>128)return 2;cpu_set_t allowed;
    if(sched_getaffinity(0,sizeof(allowed),&allowed))return 2;
    for(int i=0;i<n;++i){if(cpus[i]<0 || cpus[i]>=CPU_SETSIZE || !CPU_ISSET(cpus[i],&allowed))return 2;for(int j=0;j<i;++j)if(cpus[i]==cpus[j])return 2;}
    auto& v=*static_cast<V4Index*>(h);std::lock_guard<std::mutex> lock(v.call);
    try{v.pool.reset();v.slots.reset();v.threads=1;
        if(n>1){auto slots=std::make_unique<V4Slot[]>(n);auto pool=std::make_unique<V4Pool>(cpus,n);v.slots=std::move(slots);v.pool=std::move(pool);v.threads=n;}
        return 0;
    }catch(...){return 6;}
}
extern "C" int v4_search(void* h,const float* q,int nq,int k,int mode,int tq,int tn,float* ds,int* ids){
    if(!h || !q || !ds || !ids || nq<1 || nq>2147483631)return 2;
    auto& v=*static_cast<V4Index*>(h);auto& p=*v.p;std::lock_guard<std::mutex> call(v.call);
    if(k<1 || k>p.n || tq<1 || tn<1 || tq>v.threads || tn>v.threads || tq*tn>v.threads)return 2;
    if(v.threads==1){if(tq!=1 || tn!=1)return 2;try{return run4(p,q,nq,k,mode,ds,ids);}catch(...){return 6;}}
    int grain=(mode==302 || mode==303)?16:nq>=8?8:1;
    int groups=(nq+grain-1)/grain;size_t blocks=(size_t(p.n)+7)/8;
    if(tq>groups || size_t(tn)>blocks)return 2;
    try{
        for(int g=0;g<tq;++g)for(int s=0;s<tn;++s){auto& slot=v.slots[g*tn+s];
            slot.qb=int(std::min<int64_t>(nq,int64_t(groups)*g/tq*grain));slot.qe=int(std::min<int64_t>(nq,int64_t(groups)*(g+1)/tq*grain));
            slot.nb=int(blocks*s/tn*8);slot.ne=int(std::min<size_t>(p.n,blocks*(s+1)/tn*8));slot.kk=std::min(k,slot.ne-slot.nb);slot.code=0;slot.scan=0;
            slot.distances.resize(size_t(slot.qe-slot.qb)*slot.kk);slot.ids.resize(size_t(slot.qe-slot.qb)*slot.kk);
        }
        v.pool->run([&](int worker){
            if(worker>=tq*tn)return;auto& s=v.slots[worker];auto start=Clock4::now();
            try{Packed view{s.ne-s.nb,p.d,{}};size_t padded=(size_t(view.n)+7)/8*8;
                if(!p.bytes.empty()){view.bytes.bind(p.bytes.data()+size_t(s.nb)*p.d,padded*p.d);view.norms.bind(p.norms.data()+s.nb,padded);}
                else{view.aligned=p.aligned+size_t(s.nb)*p.d;view.a.bind(view.aligned,padded*p.d);}
                s.code=run4(view,q+size_t(s.qb)*p.d,s.qe-s.qb,s.kk,mode,s.distances.data(),s.ids.data());
                if(!s.code)for(size_t j=0;j<s.ids.size();++j)s.ids[j]+=s.nb;
            }catch(...){s.code=6;}s.scan=elapsed4(start);
        });
        v.last_scan_max=0;v.last_scan_sum=0;
        for(int j=0;j<tq*tn;++j){if(v.slots[j].code)return v.slots[j].code;v.last_scan_max=std::max(v.last_scan_max,v.slots[j].scan);v.last_scan_sum+=v.slots[j].scan;}
        auto merging=Clock4::now();
        struct Cursor{float distance;int id,slot,rank;};
        auto greater=[](const Cursor& a,const Cursor& b){return a.distance>b.distance || (a.distance==b.distance && a.id>b.id);};
        for(int g=0;g<tq;++g){auto& first=v.slots[g*tn];
            for(int qi=first.qb;qi<first.qe;++qi){int local=qi-first.qb;
                if(tn==1){std::copy_n(first.distances.data()+size_t(local)*k,k,ds+size_t(qi)*k);std::copy_n(first.ids.data()+size_t(local)*k,k,ids+size_t(qi)*k);continue;}
                std::priority_queue<Cursor,std::vector<Cursor>,decltype(greater)> heap(greater);
                for(int s=0;s<tn;++s){auto& slot=v.slots[g*tn+s];size_t at=size_t(local)*slot.kk;heap.push({slot.distances[at],slot.ids[at],g*tn+s,0});}
                for(int rank=0;rank<k;++rank){auto top=heap.top();heap.pop();ds[size_t(qi)*k+rank]=top.distance;ids[size_t(qi)*k+rank]=top.id;
                    auto& slot=v.slots[top.slot];if(++top.rank<slot.kk){size_t at=size_t(local)*slot.kk+top.rank;top.distance=slot.distances[at];top.id=slot.ids[at];heap.push(top);}}
            }
        }v.last_merge=elapsed4(merging);return 0;
    }catch(...){return 6;}
}
extern "C" int v4_capabilities(){return 1+2*v3_avx512_supported();}
extern "C" void v4_stats(void* h,double* values){if(h && values){auto& v=*static_cast<V4Index*>(h);values[0]=v.last_scan_max;values[1]=v.last_scan_sum;values[2]=v.last_merge;}}
