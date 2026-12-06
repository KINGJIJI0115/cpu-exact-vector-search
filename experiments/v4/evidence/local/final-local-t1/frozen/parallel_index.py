"""Owned or mapped exact index; explicit native-thread configuration and safe lifetime."""
import ctypes as ct,hashlib,json,os,threading,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent

def library():
    lib=ct.CDLL(str(HERE/'build/libv4.so'));ptr=ct.c_void_p;i=ct.c_int
    lib.v4_create.argtypes=[ptr,i,i,i];lib.v4_create.restype=ptr
    lib.v4_bind.argtypes=[i,i,i,ptr,ptr];lib.v4_bind.restype=ptr
    lib.v4_destroy.argtypes=[ptr];lib.v4_destroy.restype=None
    lib.v4_part.argtypes=[ptr,i,ct.POINTER(ct.c_size_t)];lib.v4_part.restype=ptr
    lib.v4_threads.argtypes=[ptr,ct.POINTER(i),i];lib.v4_threads.restype=i
    lib.v4_search.argtypes=[ptr,ptr,i,i,i,i,i,ptr,ptr];lib.v4_search.restype=i
    lib.v4_capabilities.restype=i;lib.v4_capabilities.argtypes=[]
    lib.v4_stats.argtypes=[ptr,ct.POINTER(ct.c_double)];lib.v4_stats.restype=None
    return lib

class SearchIndex:
    def _init(self,n,d,compact,database_hash):
        self.lib=library();self.n=n;self.d=d;self.compact=bool(compact);self.database_hash=database_hash
        self.handle=None;self._owners=[];self._mapping=None;self._lock=threading.RLock()
        self.cpus=tuple(sorted(os.sched_getaffinity(0)))[:1];self.threads=1;self.selection={}
        self.avx512=bool(self.lib.v4_capabilities()&2);self.last_plan=None;self.stages={}
    def __init__(self,x):
        start=time.perf_counter()
        if not isinstance(x,np.ndarray) or x.dtype not in [np.dtype('uint8'),np.dtype('float32')]:raise ValueError('Expected float32 or uint8 matrix')
        if x.ndim!=2 or not 1<=x.shape[0]<=2147483391 or not 1<=x.shape[1]<=65536:raise ValueError('Invalid matrix dimensions')
        compact=x.shape[1]==128;h=hashlib.sha256()
        for begin in range(0,len(x),8192):
            part=x[begin:begin+8192]
            if not np.isfinite(part).all():raise ValueError('Nonfinite data')
            if compact and not np.all((part>=0)&(part<=255)&(part==np.floor(part))):raise ValueError('D128 compact domain requires integers in 0..255')
            h.update(memoryview(np.ascontiguousarray(part,dtype=np.uint8 if compact else np.float32)).cast('B'))
        checked=time.perf_counter();self._init(*x.shape,compact,h.hexdigest())
        data=np.ascontiguousarray(x,dtype=np.float32);converted=time.perf_counter()
        self.handle=self.lib.v4_create(data.ctypes.data,self.n,self.d,int(compact))
        if not self.handle:raise RuntimeError('Native construction failed')
        self.stages={'validation_hash':checked-start,'input_conversion':converted-checked,'native_build':time.perf_counter()-converted}
    def configure(self,cpus):
        cpus=tuple(cpus)
        if not cpus or any(type(c)!=int for c in cpus) or len(set(cpus))!=len(cpus) or not set(cpus)<=os.sched_getaffinity(0):raise ValueError('Invalid CPU set')
        with self._lock:
            self._require();arr=(ct.c_int*len(cpus))(*cpus)
            if self.lib.v4_threads(self.handle,arr,len(cpus)):raise RuntimeError('Native thread configuration failed')
            self.cpus=cpus;self.threads=len(cpus);self.selection={}
        return self
    def modes(self,nq):
        if not self.compact:return [7,120] if self.d==25 and nq>=8 else [7,121] if self.d==25 else [7,0,1,2,3,4,5]
        m=[7,100]
        if nq>=8:m += [200,201,202,203]
        if nq>=8 and self.avx512:m += [300,301,302,303]
        return m
    def plans(self,nq):
        result=[]
        for tq in range(1,self.threads+1):
            if self.threads%tq:continue
            tn=self.threads//tq
            for mode in self.modes(nq):
                grain=16 if mode in [302,303] else 8 if nq>=8 else 1
                groups=(nq+grain-1)//grain
                if tq>groups or tn>(self.n+7)//8:continue
                sub=(groups//tq)*grain
                if mode not in self.modes(min(nq,sub)):continue
                result.append((mode,tq,tn))
        return result
    def _require(self):
        if not self.handle:raise RuntimeError('Closed index')
    def search(self,q,k,plan=None):
        with self._lock:
            self._require()
            if isinstance(k,(bool,np.bool_)) or not isinstance(k,(int,np.integer)) or not 1<=k<=self.n:raise ValueError('Invalid K')
            if not isinstance(q,np.ndarray) or q.dtype not in [np.dtype('float32'),np.dtype('uint8')]:raise ValueError('Expected float32 or uint8 queries')
            if q.ndim!=2 or q.shape[1]!=self.d or not 1<=len(q)<=2147483631 or not np.isfinite(q).all():raise ValueError('Invalid query')
            if self.compact and not np.all((q>=0)&(q<=255)&(q==np.floor(q))):raise ValueError('Query outside compact domain')
            allowed=os.sched_getaffinity(0)
            if not set(self.cpus)<=allowed:raise RuntimeError('Configured CPU set no longer available')
            q=np.ascontiguousarray(q,dtype=np.float32)
            if plan is None:
                plan=self.selection.get((len(q),int(k)))
                if plan is None:
                    tq=min(self.threads,max(1,len(q)//8))
                    while self.threads%tq:tq-=1
                    tn=self.threads//tq
                    plan=(7,tq,tn) if tn<=(self.n+7)//8 else (7,1,1)
            plan=tuple(plan)
            if len(plan)!=3 or any(type(x)!=int for x in plan):raise ValueError('Invalid plan')
            mode,tq,tn=plan
            if mode not in self.modes(len(q)) or tq<1 or tn<1 or tq*tn>self.threads:raise ValueError('Inapplicable plan')
            ds=np.empty((len(q),k),'float32');ids=np.empty((len(q),k),'int32')
            pin_one=self.threads==1 and allowed!={self.cpus[0]}
            if pin_one:os.sched_setaffinity(0,{self.cpus[0]})
            try:code=self.lib.v4_search(self.handle,q.ctypes.data,len(q),int(k),mode,tq,tn,ds.ctypes.data,ids.ctypes.data)
            finally:
                if pin_one:os.sched_setaffinity(0,allowed)
            if code:raise RuntimeError(f'Native search rejected input: {code}')
            self.last_plan=plan;return ds,ids
    def stats(self):
        with self._lock:
            self._require();values=(ct.c_double*3)();self.lib.v4_stats(self.handle,values)
            return dict(scan_max=values[0],scan_sum=values[1],merge=values[2])
    def parts(self):
        self._require();result=[]
        for part in range(2 if self.compact else 1):
            size=ct.c_size_t();ptr=self.lib.v4_part(self.handle,part,ct.byref(size))
            result.append(np.ctypeslib.as_array((ct.c_uint8*size.value).from_address(ptr)))
        return result
    @property
    def payload_bytes(self):
        with self._lock:return sum(x.nbytes for x in self.parts())
    def save(self,path):
        from index_io import save
        with self._lock:return save(self,path)
    def load_profile(self,path,query_hash=None):
        import selection
        with self._lock:
            self._require();payload,reason=selection.read(path,selection.identity(self.cpus))
            self.selection={}
            if payload is not None:
                try:selection.install(self,payload,query_hash)
                except (ValueError,TypeError,KeyError):self.selection={};reason='inapplicable entries'
            self.profile_status=reason
            return reason
    @classmethod
    def load(cls,path,mapped=True):
        from index_io import load
        return load(cls,path,mapped)
    def close(self):
        with self._lock:
            if self.handle:self.lib.v4_destroy(self.handle);self.handle=None
            self._owners.clear()
            if self._mapping is not None:self._mapping.close();self._mapping=None
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
    def __del__(self):
        if getattr(self,'handle',None):self.close()
