"""Real SIFTsmall regression across all applicable integrated candidates."""
import argparse,json,os
from pathlib import Path
import numpy as np
from integrated import SearchIndex
from calibrate import load_vectors
from oracle_cache import exact_oracles


def main():
    ap=argparse.ArgumentParser()
    for name in ['data','profile','cache','out']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True);a=ap.parse_args();os.sched_setaffinity(0,{a.cpu})
    x=load_vectors(a.data/'siftsmall_base.fvecs');queries=load_vectors(a.data/'siftsmall_query.fvecs')
    rows=[]
    with SearchIndex(x,profile=a.profile) as index:
        assert index.profile_status=='matched'
        for nq in [1,8,32,100]:
            q=np.ascontiguousarray(queries[:nq]);od,oi,meta=exact_oracles(x,q,100,None,a.cache)
            for k in [1,10,100]:
                index.search(q,k);assert index.last_mode==7 # Different database => no matching saved entry.
                for mode in index.candidate_modes(nq,'byte'):
                    ds,ids=index.forced(q,k,mode)
                    np.testing.assert_array_equal(ds,od[:,:k]);np.testing.assert_array_equal(ids,oi[:,:k])
                    rows.append(dict(q=nq,k=k,mode=mode,correct=True))
    a.out.write_text(json.dumps(dict(status='passed',n=len(x),d=x.shape[1],cases=len(rows),rows=rows),indent=2)+'\n')
    print(json.dumps(dict(status='passed',cases=len(rows))))


if __name__=='__main__':main()
