"""Independent float64 exhaustive references, exact integer ties, IO and lifetime tests."""
import argparse,json,os,sys,tempfile,struct,threading
from pathlib import Path
import numpy as np
from parallel_index import SearchIndex
from index_io import canonical,MAGIC,PAGE

def reference(x,q,k):
    ds=((q[:,None,:].astype('float64')-x[None,:,:].astype('float64'))**2).sum(2)
    ids=np.array([np.lexsort((np.arange(len(x)),row))[:k] for row in ds])
    return np.take_along_axis(ds,ids,axis=1),ids
def check(index,x,q,k,plan=None):
    ds,ids=index.search(q,k,plan);rd,ri=reference(x,q,k)
    assert np.array_equal(ids,ri),(x.shape,q.shape,k,plan,ids[:1],ri[:1])
    assert np.allclose(ds,rd,rtol=2e-5,atol=2e-4),(x.shape,k,plan)
    if x.shape[1]==128:assert np.array_equal(ds,rd)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    cpus=sorted(os.sched_getaffinity(0))[:4];rng=np.random.default_rng(20261206);cases=0;io=0;bad=0
    with tempfile.TemporaryDirectory(prefix='v4-test-') as temp:
        temp=Path(temp)
        for d in [25,128]:
            for n in [1,7,8,9,17,257]:
                x=(rng.integers(0,256,(n,d)).astype('float32') if d==128 else rng.normal(size=(n,d)).astype('float32'))
                if n>1:x[1]=x[0]
                with SearchIndex(x) as idx:
                    for t in [1,len(cpus)]:
                        idx.configure(cpus[:t])
                        for nq in [1,3,8,17,33]:
                            q=(rng.integers(0,256,(nq,d)).astype('float32') if d==128 else rng.normal(size=(nq,d)).astype('float32'));q[0]=x[0]
                            plans=idx.plans(nq) or [(7,1,1)]
                            for k in sorted({1,min(10,n),n}):
                                for plan in plans:check(idx,x,q,k,plan);cases+=1
                    path=temp/f'{n}-{d}.v4idx';idx.save(path)
                    for mapped in [False,True]:
                        with SearchIndex.load(path,mapped=mapped) as loaded:
                            loaded.configure(cpus);check(loaded,x,q,min(10,n));io+=1
                    originals=path.read_bytes()
                    for kind in ['truncate','header','section','offset','length']:
                        value=bytearray(originals)
                        if kind=='truncate':value=value[:-1]
                        elif kind=='header':value[24]^=1
                        elif kind=='section':value[PAGE]^=1
                        else:
                            _,_,length=struct.unpack('<8sII',value[:16]);m=json.loads(value[16:16+length]);m.pop('header_sha256')
                            m['parts'][0]['offset' if kind=='offset' else 'bytes']+=1
                            import hashlib
                            m['header_sha256']=hashlib.sha256(canonical(m)).hexdigest();raw=canonical(m)
                            value[:PAGE]=struct.pack('<8sII',MAGIC,1,len(raw))+raw+bytes(PAGE-16-len(raw))
                        wrong=temp/'broken.v4idx';wrong.write_bytes(value)
                        try:SearchIndex.load(wrong)
                        except (ValueError,KeyError,TypeError):bad+=1
                        else:raise AssertionError(kind)
                    for k in [0,n+1,True,1.5]:
                        try:idx.search(q,k)
                        except ValueError:bad+=1
                        else:raise AssertionError('invalid K')
        # All ties, tails, concurrent calls and closure serialize safely.
        x=np.zeros((73,128),np.float32);q=np.zeros((17,128),np.float32)
        with SearchIndex(x).configure(cpus) as idx:
            for plan in idx.plans(len(q)):check(idx,x,q,50,plan);cases+=1
            errors=[]
            def worker():
                try:
                    for _ in range(10):check(idx,x,q,20)
                except BaseException as exc:errors.append(repr(exc))
            workers=[threading.Thread(target=worker) for _ in range(3)]
            for t in workers:t.start()
            for t in workers:t.join()
            assert not errors,errors
        try:idx.search(q,1)
        except RuntimeError:bad+=1
        else:raise AssertionError('closed')
    result=dict(status='passed',search_cases=cases,io_roundtrips=io,rejections=bad,concurrent_calls=30,cpus=cpus)
    a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
