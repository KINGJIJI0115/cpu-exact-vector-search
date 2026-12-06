"""Recheck observed T1 changes on development queries without changing choices."""
import argparse
from common import *
from integrated import SearchIndex as V3


def main():
    ap=argparse.ArgumentParser()
    for name in ['data','indexes','profile','v3-profile','out']:
        ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True);a=ap.parse_args()
    os.sched_setaffinity(0,{a.cpu});os.nice(10)
    before={str(p):sha(p) for p in [a.profile,a.v3_profile]}
    x,queries=data_load(a.data,'sift1m');rows=[]
    with V3(x,profile=a.v3_profile) as old, SearchIndex(x).configure([a.cpu]) as owned, SearchIndex.load(a.indexes/'sift1m.v4idx').configure([a.cpu]) as mapped:
        assert old.profile_status=='matched'
        assert owned.load_profile(a.profile)=='matched' and mapped.load_profile(a.profile)=='matched'
        for k in [1,10,100]:
            for batch,indices in enumerate(query_splits()['train']):
                q=np.ascontiguousarray(queries[indices[:8]])
                calls={'v3':lambda:old.search(q,k),'v4_owned':lambda:owned.search(q,k),'v4_mapped':lambda:mapped.search(q,k)}
                reference=calls['v3']()
                for name,call in calls.items():
                    ds,ids=call();assert np.array_equal(ds,reference[0]) and np.array_equal(ids,reference[1]),name
                raw,med=time_calls(calls,9,seed=2026120690+len(rows))
                rows.append(dict(dataset='sift1m',nq=8,k=k,batch=batch,query_indices=indices[:8],plan=list(mapped.last_plan),raw=raw,medians=med,
                                 gain_owned=med['v3']/med['v4_owned'],gain_mapped=med['v3']/med['v4_mapped'],correct=True))
    assert before=={str(p):sha(p) for p in [a.profile,a.v3_profile]}
    dump(a.out,dict(status='passed',cpu=a.cpu,rows=rows,profile_sha256=before,
                   scope='Diagnostic recheck on development query batches; Q8/K1 and K10 plus K100 control, nine interleaved calls. Frozen choices and kernels are unchanged. Formal confirmation records remain authoritative.'))


if __name__=='__main__':main()
