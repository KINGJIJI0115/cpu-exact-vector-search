"""4096-byte aligned, checksummed and versioned packed index. No executable pickle."""
import hashlib,json,mmap,os,struct,tempfile,time
from pathlib import Path
import numpy as np
MAGIC=b'VEC4IDX\0';PAGE=4096
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest_array(a):return hashlib.sha256(memoryview(a).cast('B')).hexdigest()
def save(index,path):
    start=time.perf_counter();path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    parts=index.parts();meta=dict(schema=1,n=index.n,d=index.d,compact=index.compact,database_hash=index.database_hash,endian='little',parts=[])
    offset=PAGE
    for a in parts:
        meta['parts'].append(dict(offset=offset,bytes=a.nbytes,sha256=digest_array(a)));offset=((offset+a.nbytes+PAGE-1)//PAGE)*PAGE
    meta['file_bytes']=offset;meta['header_sha256']=hashlib.sha256(canonical(meta)).hexdigest();raw=canonical(meta)
    if len(raw)>PAGE-16:raise ValueError('Header too large')
    fd,name=tempfile.mkstemp(dir=path.parent,prefix=path.name+'.',suffix='.tmp')
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(struct.pack('<8sII',MAGIC,1,len(raw))+raw);f.write(bytes(PAGE-16-len(raw)))
            for a,part in zip(parts,meta['parts']):
                f.seek(part['offset']);f.write(memoryview(a).cast('B'))
            f.truncate(offset);f.flush();os.fsync(f.fileno())
        os.replace(name,path)
        directory=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(directory)
        finally:os.close(directory)
    finally:
        if os.path.exists(name):os.unlink(name)
    return dict(seconds=time.perf_counter()-start,bytes=offset,metadata=meta)

def validate_header(f,size):
    prefix=f.read(16)
    if len(prefix)!=16:raise ValueError('Truncated header')
    magic,version,length=struct.unpack('<8sII',prefix)
    if magic!=MAGIC or version!=1 or not 1<=length<=PAGE-16:raise ValueError('Unsupported or corrupt header')
    m=json.loads(f.read(length));claimed=m.pop('header_sha256',None)
    if claimed!=hashlib.sha256(canonical(m)).hexdigest():raise ValueError('Header checksum mismatch')
    n,d=m.get('n'),m.get('d');compact=m.get('compact');parts=m.get('parts')
    if type(n)!=int or type(d)!=int or not 1<=n<=2147483391 or not 1<=d<=65536 or type(compact)!=bool or (compact and d!=128):raise ValueError('Invalid shape/domain')
    if m.get('schema')!=1 or m.get('endian')!='little' or m.get('file_bytes')!=size:raise ValueError('Invalid format/length')
    database_hash=m.get('database_hash')
    if not isinstance(database_hash,str) or len(database_hash)!=64 or any(c not in '0123456789abcdef' for c in database_hash):raise ValueError('Invalid database identity')
    padded=(n+7)//8*8;expected=[padded*d,padded*4] if compact else [padded*d*4]
    if not isinstance(parts,list) or len(parts)!=len(expected):raise ValueError('Invalid sections')
    end=PAGE
    for part,expected_size in zip(parts,expected):
        offset=part.get('offset');count=part.get('bytes')
        if type(offset)!=int or type(count)!=int or offset<PAGE or offset%PAGE or offset<end or count!=expected_size or offset>size or count>size-offset:raise ValueError('Section bounds/alignment mismatch')
        end=offset+count
    if ((end+PAGE-1)//PAGE)*PAGE!=size:raise ValueError('Unexpected trailing content')
    return m

def load(cls,path,mapped=True):
    start=time.perf_counter();mapping=None;obj=None;arrays=[]
    try:
        with Path(path).open('rb') as f:
            m=validate_header(f,os.fstat(f.fileno()).st_size)
            mapping=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        header_done=time.perf_counter()
        for part in m['parts']:
            view=np.frombuffer(mapping,dtype=np.uint8,count=part['bytes'],offset=part['offset'])
            if digest_array(view)!=part['sha256']:raise ValueError('Section checksum mismatch')
            if mapped:arrays.append(view)
            else:
                raw=np.empty(len(view)+63,np.uint8);shift=(-raw.ctypes.data)%64;owned=raw[shift:shift+len(view)];owned[:]=view;arrays.append(owned)
            del view
        if m['compact']:
            norms=arrays[1].view('<i4')
            if np.any(norms<0) or np.any(norms>128*255*255):raise ValueError('Norm outside exact integer range')
            del norms
        elif not np.isfinite(arrays[0].view('<f4')).all():raise ValueError('Nonfinite stored floats')
        verified=time.perf_counter();obj=cls.__new__(cls);obj._init(m['n'],m['d'],m['compact'],m['database_hash'])
        obj.handle=obj.lib.v4_bind(obj.n,obj.d,int(obj.compact),arrays[0].ctypes.data,arrays[1].ctypes.data if obj.compact else None)
        if not obj.handle:raise ValueError('Native view rejected')
        for a in arrays:a.flags.writeable=False
        obj._owners=arrays
        if mapped:obj._mapping=mapping
        else:mapping.close()
        mapping=None
        obj.stages=dict(header_mapping=header_done-start,checksum_and_copy=verified-header_done,native_bind=time.perf_counter()-verified)
        return obj
    except Exception:
        if obj is not None:obj.close()
        arrays.clear()
        if 'view' in locals():del view
        if 'norms' in locals():del norms
        if mapping is not None:mapping.close()
        raise
