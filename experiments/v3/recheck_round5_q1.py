"""Separate fixed-code follow-up for all six GloVe Q1 confirmation cases."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v): Path(p).write_text(json.dumps(v,indent=2)+'\n')


def main():
    ap=argparse.ArgumentParser()
    for name in ['data','cache','profile','frozen-run','out']: ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True)
    ap.add_argument('--worker',type=int,choices=range(3))
    a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    os.sched_setaffinity(0,{a.cpu})
    os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_CORETYPE='Haswell')
    original=read(a.frozen_run/'manifest.json')
    assert original['status']=='passed' and original['blas_setting']=='Haswell'
    assert original['external_sha256']['profile']==sha(a.profile)
    here=Path(__file__).resolve().parent
    assert all(sha(here/name)==value for name,value in original['source_sha256'].items())
    if a.worker is None:
        plan=dict(reason='Follow-up to one GloVe Q1/K10 batch slower in local Haswell formal run; original 78-case results retained.',
                  independent_processes=3,repeats=21,cases='GloVe Q1, K=10/100, all three original confirmation batches',
                  source_sha256=sha(__file__),frozen_source_sha256=original['source_sha256'],
                  profile_sha256=sha(a.profile),formal_manifest_sha256=sha(a.frozen_run/'manifest.json'),
                  change_to_search_or_selection=False)
        dump(a.out/'plan.json',plan)
        for repeat in range(3):
            command=[sys.executable,__file__]
            for name in ['data','cache','profile','frozen_run','cpu']:
                command+=['--'+name.replace('_','-'),str(getattr(a,name))]
            command+=['--out',str(a.out/f'process-{repeat}'),'--worker',str(repeat)]
            with (a.out/f'process-{repeat}.log').open('w') as log:
                subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
        rows=[r for repeat in range(3) for r in read(a.out/f'process-{repeat}/results.json')]
        result=dict(status='passed',cases=len(rows),faster_or_equal=sum(r['summary']['faster_or_equal'] for r in rows),
                    gain_min=min(r['summary']['gain'] for r in rows))
        dump(a.out/'SUCCESS.json',result);print(json.dumps(result),flush=True)
        return
    import math,random,statistics,time
    from confirm_integrated78 import np,faiss,threadpool_info,SearchIndex,load_vectors,exact_oracles,verify
    faiss.omp_set_num_threads(1)
    x=load_vectors(a.data/'glove25/glove_base.fvecs')
    queries=load_vectors(a.data/'glove25/glove_query.fvecs')
    index=SearchIndex(x,profile=a.profile);assert index.profile_status=='matched'
    flat=faiss.IndexFlatL2(25);flat.add(x)
    cases=[(k,batch) for k in [10,100] for batch in range(3)]
    rng=random.Random(2026120600+a.worker);rng.shuffle(cases)
    rows=[]
    def path(q,k,threshold):
        previous=faiss.cvar.distance_compute_blas_threshold
        try:faiss.cvar.distance_compute_blas_threshold=threshold;return flat.search(q,k)
        finally:faiss.cvar.distance_compute_blas_threshold=previous
    for k,batch in cases:
        ids=original['query_indices'][batch*256:batch*256+1]
        q=np.ascontiguousarray(queries[ids]);od,oi,_=exact_oracles(x,q,k,None,a.cache)
        methods=dict(v3=lambda:index.search(q,k),faiss_flat=lambda:flat.search(q,k),
                     faiss_direct=lambda:path(q,k,10**9),faiss_blas=lambda:path(q,k,0))
        checks={name:verify(x,q,k,call(),od,oi,name=='v3') for name,call in methods.items()}
        raw=[]
        for repeat in range(21):
            order=list(methods);rng.shuffle(order)
            for name in order:
                start=time.perf_counter_ns();methods[name]();elapsed=(time.perf_counter_ns()-start)/1e6
                raw.append(dict(method=name,repeat=repeat,ms=elapsed))
        med={name:statistics.median(r['ms'] for r in raw if r['method']==name) for name in methods}
        best=min((n for n in methods if n!='v3'),key=med.get)
        summary=dict(label=f'glove25_q1_k{k}_b{batch}',process=a.worker,k=k,batch=batch,mode=index.last_mode,
                     custom_ms=med['v3'],best_faiss_method=best,best_faiss_ms=med[best],
                     gain=med[best]/med['v3'],faster_or_equal=med['v3']<=med[best])
        rows.append(dict(summary=summary,raw=raw,medians_ms=med,checks=checks,query_indices=ids))
    pools=threadpool_info();assert all(p['num_threads']==1 for p in pools)
    assert sha(a.profile)==original['external_sha256']['profile']
    assert all(sha(here/name)==value for name,value in original['source_sha256'].items())
    index.close()
    dump(a.out/'results.json',rows)
    dump(a.out/'SUCCESS.json',dict(status='passed',threadpools=pools,cpu=a.cpu,worker=a.worker,
                                  source_sha256=sha(__file__),profile_sha256=sha(a.profile)))


if __name__=='__main__':main()
