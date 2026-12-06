"""Bundled real workload: all native plans, mmap and same-resource Faiss."""
import argparse,tempfile
from common import *
def main():
    ap=argparse.ArgumentParser()
    for key in ['data','cache','out']:ap.add_argument('--'+key,type=Path,required=True)
    ap.add_argument('--cpus',required=True);a=ap.parse_args();cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus))
    x=load_vectors(a.data/'siftsmall_base.fvecs');queries=load_vectors(a.data/'siftsmall_query.fvecs');rows=[]
    with tempfile.TemporaryDirectory(prefix='v4-real-') as temp:
        with SearchIndex(x) as idx:idx.save(Path(temp)/'small.v4idx')
        for group in [[cpus[0]],cpus] if len(cpus)>1 else [cpus]:
            with SearchIndex.load(Path(temp)/'small.v4idx') as idx:
                idx.configure(group);f=FaissMethods(x,len(group))
                for nq in [1,8,32,100]:
                    q=np.ascontiguousarray(queries[:nq]);od,oi,meta=exact_oracles(x,q,100,None,a.cache)
                    for k in [1,10,100]:
                        for plan in idx.plans(nq):
                            verify(x,q,k,idx.search(q,k,plan),od[:,:k],oi[:,:k]);rows.append(dict(threads=len(group),nq=nq,k=k,plan=list(plan),correct=True))
                        for name in f.names():
                            f.prepare(name,nq);verify(x,q,k,f.search(name,q,k),od[:,:k],oi[:,:k],False)
    dump(a.out,dict(status='passed',native_cases=len(rows),rows=rows,faiss_correct=True,n=len(x),d=x.shape[1]));print(json.dumps(dict(status='passed',native_cases=len(rows))))
if __name__=='__main__':main()
