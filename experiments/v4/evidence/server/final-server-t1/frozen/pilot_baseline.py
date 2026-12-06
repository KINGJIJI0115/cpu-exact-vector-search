"""E0: current v3 stages and same-process Faiss index IO; development queries only."""
import argparse, json, os, sys, time, resource, platform, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CONFIGS = [('sift1m',1,10),('sift1m',1,100),('sift1m',8,10),('sift1m',32,1000),('sift1m',128,100),('sift1m',256,100),('glove25',1,10),('glove25',8,10),('glove25',128,10)]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cpu',type=int,required=True);a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=False);os.sched_setaffinity(0,{a.cpu})
    os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    sys.path[:0]=[str(ROOT/'experiments/v3'),str(ROOT/'autotune_v2')]
    import numpy as np,faiss
    from calibrate import load_vectors
    from calibrate_integrated import query_splits
    from integrated import SearchIndex
    from integrated_build import ensure_build
    from threadpoolctl import threadpool_info
    build=ensure_build();faiss.omp_set_num_threads(1)
    records=[];chosen={}
    for dataset in ['sift1m','glove25']:
        prefix='sift' if dataset=='sift1m' else 'glove';start=time.perf_counter()
        x=load_vectors(a.data/dataset/(prefix+'_base.fvecs'));qall=load_vectors(a.data/dataset/(prefix+'_query.fvecs'))
        load=time.perf_counter()-start;qs=np.ascontiguousarray(qall[query_splits()['train'][0]])
        t=time.perf_counter();own=SearchIndex(x);construct=time.perf_counter()-t
        for _,nq,k in [c for c in CONFIGS if c[0]==dataset]:
            q=qs[:nq];modes=[m for m in [7,100,202,300,303] if m in own.candidate_modes(nq,own.database_kind)]
            candidates=[]
            for mode in modes:
                own.forced(q,k,mode);times=[]
                for _ in range(3):
                    t=time.perf_counter();ds,ids=own.forced(q,k,mode);times.append(time.perf_counter()-t)
                actual=np.sum((x[ids].astype('float64')-q[:,None,:].astype('float64'))**2,axis=2)
                assert np.allclose(actual,ds,rtol=2e-5,atol=2e-4)
                candidates.append(dict(mode=mode,seconds=times))
            best=min(candidates,key=lambda v:statistics.median(v['seconds']))
            chosen[f'{dataset}:{nq}:{k}']=best['mode']
            records.append(dict(dataset=dataset,nq=nq,k=k,method='v3',load_seconds=load,build_seconds=construct,payload=own.payload_bytes,candidates=candidates,selected=best['mode']))
        own.close()
        for method in ['faiss_flat']+(['faiss_sq8'] if dataset=='sift1m' else []):
            t=time.perf_counter();idx=faiss.IndexFlatL2(x.shape[1]) if method=='faiss_flat' else faiss.IndexScalarQuantizer(x.shape[1],faiss.ScalarQuantizer.QT_8bit_direct,faiss.METRIC_L2)
            if method=='faiss_sq8':idx.train(x)
            idx.add(x);build_time=time.perf_counter()-t
            fn=a.out/(dataset+'-'+method+'.index');t=time.perf_counter();faiss.write_index(idx,str(fn));save_time=time.perf_counter()-t
            del idx;t=time.perf_counter();idx=faiss.read_index(str(fn));read_time=time.perf_counter()-t
            for _,nq,k in [c for c in CONFIGS if c[0]==dataset]:
                for path in (['flat','direct','blas'] if method=='faiss_flat' else ['sq8']):
                    faiss.cvar.distance_compute_blas_threshold={'flat':20,'direct':10**9,'blas':0,'sq8':20}[path]
                    idx.search(qs[:nq],k);times=[]
                    for _ in range(3):
                        t=time.perf_counter();idx.search(qs[:nq],k);times.append(time.perf_counter()-t)
                    records.append(dict(dataset=dataset,nq=nq,k=k,method='faiss_'+path,load_seconds=load,build_seconds=build_time,save_seconds=save_time,index_load_seconds=read_time,bytes=fn.stat().st_size,seconds=times))
            del idx
        (a.out/'partial.json').write_text(json.dumps(records,indent=2))
    output=dict(status='passed',scope='Development pilot; current measured v3 candidates, not formal confirmation',records=records,chosen=chosen,build=build,cpu=a.cpu,platform=platform.platform(),threadpools=threadpool_info(),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (a.out/'SUCCESS.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps({'status':'passed','records':len(records),'selected':chosen}),flush=True)

if __name__=='__main__':main()
