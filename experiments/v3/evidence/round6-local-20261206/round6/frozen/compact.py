"""Explicit D=128 uint8-domain index; owns no float database copy."""
import ctypes as ct,hashlib,json,os,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'autotune_v2'))
from adaptive import candidates,DOT_MODES,digest,host_facts,mode_block

class CompactIndex:
    def __init__(self,x,profile=None):
        self.facts=host_facts();self.handle=None
        if not isinstance(x,np.ndarray) or x.dtype not in [np.dtype('uint8'),np.dtype('float32')]:raise ValueError('Expected uint8 or float32 array')
        if x.ndim!=2 or x.shape[1]!=128 or not 1<=len(x)<=2147483640:raise ValueError('Expected nonempty N x 128 input')
        self.n,self.d=x.shape;h=hashlib.sha256()
        # Bounded validation/hash scratch; do not retain the caller's array.
        for begin in range(0,len(x),8192):
            part=x[begin:begin+8192]
            if x.dtype==np.float32 and not np.all((part>=0)&(part<=255)&(part==np.floor(part))):raise ValueError('Compact input must be finite integers in 0..255')
            h.update(np.ascontiguousarray(part,dtype=np.uint8).tobytes())
        self.database_hash=h.hexdigest();data=np.ascontiguousarray(x)
        libpath=ROOT/'experiments/v3/build/compact.so';self.lib=ct.CDLL(str(libpath))
        fp=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');up=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS');ip=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        for name,pointer in [('compact_create_u8',up),('compact_create_f32',fp)]:
            f=getattr(self.lib,name);f.argtypes=[pointer,ct.c_int,ct.c_int];f.restype=ct.c_void_p
        self.lib.compact_search.argtypes=[ct.c_void_p,fp,ct.c_int,ct.c_int,ct.c_int,ct.c_int,fp,ip]
        self.lib.packed_destroy.argtypes=[ct.c_void_p]
        for name in ['compact_payload','compact_float_payload']:
            f=getattr(self.lib,name);f.argtypes=[ct.c_void_p];f.restype=ct.c_size_t
        create=self.lib.compact_create_u8 if x.dtype==np.uint8 else self.lib.compact_create_f32
        self.handle=create(data,self.n,self.d)
        if not self.handle:raise MemoryError('Compact native allocation or validation failed')
        self.identity={'layout':'compact_uint8_d128_v1','host':self.facts,'native_sha256':hashlib.sha256(libpath.read_bytes()).hexdigest(),'wrapper_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'candidate_version':1}
        self.profile={};self.profile_status='missing; byte dispatcher';self.last_mode=7
        if profile is not None:self.load_profile(profile)
    def key(self,nq,k):return f'compact:{self.database_hash}:{self.n}:128:{nq}:{k}'
    def load_profile(self,path):
        self.profile={};self.profile_status='invalid; byte dispatcher'
        try:
            wrapped=json.loads(Path(path).read_text());p=wrapped['payload']
            if wrapped['sha256']!=digest(p) or p['identity']!=self.identity:return
            if not isinstance(p.get('entries'),dict):return
            for e in p['entries'].values():
                if not isinstance(e,dict):return
                if any(type(e.get(field)) is not int for field in ['mode','block','nq']):return
                if not 1<=e['nq']<=2147483640:return
                if e['mode'] not in candidates('byte',128,e['nq']) or e['block']!=mode_block(e['mode']):return
            self.profile=p['entries'];self.profile_status='matched'
        except (OSError,ValueError,KeyError,TypeError):pass
    def prepare(self,q,k):
        if not self.handle:raise RuntimeError('Closed index')
        if sorted(os.sched_getaffinity(0))!=self.facts['affinity']:raise RuntimeError('CPU affinity changed')
        if not isinstance(q,np.ndarray) or q.dtype not in [np.dtype('uint8'),np.dtype('float32')]:raise ValueError('Expected uint8 or float32 queries')
        if q.ndim!=2 or q.shape[1]!=128 or not 1<=len(q)<=2147483640 or not isinstance(k,(int,np.integer)) or not 1<=k<=self.n:raise ValueError('Invalid query or K')
        if q.dtype==np.float32 and not np.all((q>=0)&(q<=255)&(q==np.floor(q))):raise ValueError('Compact query must be finite integers in 0..255')
        return np.ascontiguousarray(q,dtype=np.float32)
    def invoke(self,q,k,mode):
        ds=np.empty((len(q),k),'float32');ids=np.empty((len(q),k),'int32');native,block=DOT_MODES.get(mode,(mode,256))
        code=self.lib.compact_search(self.handle,q,len(q),k,native,block,ds,ids)
        if code:raise RuntimeError(f'Compact native rejection: {code}')
        self.last_mode=mode;return ds,ids
    def search(self,q,k):
        q=self.prepare(q,k);entry=self.profile.get(self.key(len(q),k),{});mode=entry.get('mode',7)
        if mode not in candidates('byte',128,len(q)) or entry.get('block',mode_block(mode))!=mode_block(mode):mode=7
        return self.invoke(q,k,mode)
    def forced(self,q,k,mode):
        q=self.prepare(q,k)
        if mode not in candidates('byte',128,len(q)):raise ValueError('Inapplicable compact candidate')
        return self.invoke(q,k,mode)
    @property
    def payload_bytes(self):
        if not self.handle:raise RuntimeError('Closed index')
        assert self.lib.compact_float_payload(self.handle)==0
        return int(self.lib.compact_payload(self.handle))
    def close(self):
        if self.handle:self.lib.packed_destroy(self.handle);self.handle=None
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
    def __del__(self):
        if getattr(self,'handle',None):self.close()
