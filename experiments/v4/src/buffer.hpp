#pragma once
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include <stdexcept>
#include <limits>
// Aligned owning storage or an explicitly borrowed, immutable index view.
template<class T> class V4Buffer {
    T* ptr_=nullptr; size_t size_=0, capacity_=0; bool owned_=false;
public:
    V4Buffer()=default;
    explicit V4Buffer(size_t n){resize(n);}
    V4Buffer(const V4Buffer&)=delete;
    V4Buffer& operator=(const V4Buffer&)=delete;
    ~V4Buffer(){if(owned_)std::free(ptr_);}
    T* data() const{return ptr_;}
    bool empty() const{return size_==0;}
    size_t size() const{return size_;}
    size_t capacity() const{return capacity_;}
    T& operator[](size_t i) const{return ptr_[i];}
    void bind(T* p,size_t n){if(owned_)std::free(ptr_);ptr_=p;size_=capacity_=n;owned_=false;}
    void resize(size_t n){
        if(n>std::numeric_limits<size_t>::max()/sizeof(T))throw std::bad_alloc();
        if(!owned_ || n>capacity_){
            void* raw=nullptr;
            if(n && posix_memalign(&raw,64,n*sizeof(T)))throw std::bad_alloc();
            auto* next=static_cast<T*>(raw);
            if(n)std::memset(next,0,n*sizeof(T));
            if(ptr_ && next)std::copy_n(ptr_,std::min(n,size_),next);
            if(owned_)std::free(ptr_);
            ptr_=next;capacity_=n;owned_=true;
        } else if(n>size_)std::fill(ptr_+size_,ptr_+n,T{});
        size_=n;
    }
    void assign(size_t n,T value){resize(n);std::fill_n(ptr_,n,value);}
};
