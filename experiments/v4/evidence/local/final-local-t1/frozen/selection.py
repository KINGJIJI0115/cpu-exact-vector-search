"""Validated, atomic machine/resource-specific selection cache; no online AI."""
import hashlib,json,os,platform,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROTOCOL={'version':1,'budget_seconds':6.0,'fine_repeats':3,'close_repeats':2,
          'close_ratio':1.05,'improvement_ratio':1.03,'coarse_topologies':'all divisors of fixed T',
          'queries':'v3 disjoint train/validation/confirmation partitions'}
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def identity(cpus):
    info=Path('/proc/cpuinfo').read_text().split('\n\n')[0]
    fields=dict(line.split(':',1) for line in info.splitlines() if ':' in line)
    facts={k:next((v.strip() for a,v in fields.items() if a.strip()==k),'') for k in ['model name','flags','vendor_id','cpu family','model','stepping']}
    paths=['parallel_index.py','index_io.py','selection.py','calibrate_v4.py','common.py','build/libv4.so']
    return dict(schema=1,cpus=list(cpus),threads=len(cpus),machine=platform.machine(),cpu=facts,protocol=PROTOCOL,
                sources={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in paths})
def key(index,nq,k):return f'{index.database_hash}:{index.n}:{index.d}:{nq}:{k}'
def valid_entry(k,e):
    if not isinstance(e,dict) or e.get('validated') is not True:return False
    if any(type(e.get(x))!=int for x in ['n','d','nq','k']):return False
    if not (1<=e['k']<=e['n']<=2147483391 and 1<=e['d']<=65536 and 1<=e['nq']<=2147483631):return False
    h=e.get('database_hash','');qh=e.get('query_sha256','');p=e.get('plan')
    if any(not isinstance(v,str) or len(v)!=64 or any(c not in '0123456789abcdef' for c in v) for v in [h,qh]):return False
    return k==f"{h}:{e['n']}:{e['d']}:{e['nq']}:{e['k']}" and isinstance(p,list) and len(p)==3 and all(type(v)==int for v in p) and p[1]>0 and p[2]>0
def read(path,expected):
    try:
        value=json.loads(Path(path).read_text());p=value['payload']
        if value['sha256']!=digest(p):return None,'checksum mismatch'
        if p.get('schema')!=1 or p.get('complete') is not True:return None,'incomplete profile'
        if p['identity']!=expected:return None,'machine, CPU set, code or protocol changed'
        if not isinstance(p.get('entries'),dict) or not all(valid_entry(k,e) for k,e in p['entries'].items()):return None,'invalid entries'
        return p,'matched'
    except (OSError,ValueError,KeyError,TypeError,AttributeError):return None,'missing or invalid'
def save(path,payload):
    if payload.get('schema')!=1 or payload.get('complete') is not True or not all(valid_entry(k,e) for k,e in payload['entries'].items()):raise ValueError('Only complete validated entries can be saved')
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);temp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',dir=path.parent,prefix=path.name+'.',delete=False) as f:
            temp=Path(f.name);json.dump({'payload':payload,'sha256':digest(payload)},f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(temp,path);fd=os.open(path.parent,os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:
        if temp is not None and temp.exists():temp.unlink()
def install(index,payload,query_hash=None):
    choices={}
    for e in payload['entries'].values():
        if (e['database_hash'],e['n'],e['d'])!=(index.database_hash,index.n,index.d):continue
        if query_hash is not None and e['query_sha256']!=query_hash:continue
        plan=tuple(e['plan'])
        if plan not in index.plans(e['nq']):raise ValueError('Profile plan incompatible with current resources')
        choices[(e['nq'],e['k'])]=plan
    with index._lock:index._require();index.selection=choices
    return len(choices)
