"""Exploratory v2 vs Faiss gate: separate processes for default and Haswell BLAS.

No tuning: replays this host's archived v2 selection and verifies its data key.
The final 78-case experiment remains separate from this three-repeat pilot.
"""
import argparse, json, os, subprocess, sys, time, hashlib, ctypes, struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def dump(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')

def pmu_probe():
    import platform
    result={'paranoid':Path('/proc/sys/kernel/perf_event_paranoid').read_text().strip(),
            'scope':'per-process user-space perf_event_open access probe; no system changes', 'events':{}}
    if platform.machine() != 'x86_64':
        result['unsupported_probe_architecture']=True;return result
    lib=ctypes.CDLL(None,use_errno=True)
    for name,typ,config in [('cycles',0,0),('instructions',0,1),('L1-icache-load-misses',3,1|(1<<16)),('L1-dcache-load-misses',3,1<<16),('dTLB-load-misses',3,3|(1<<16)),('page-faults',1,2)]:
        attr=ctypes.create_string_buffer(128)
        struct.pack_into('IIQ',attr,0,typ,128,config)
        struct.pack_into('Q',attr,40,1|(1<<5)|(1<<6))
        fd=lib.syscall(298,ctypes.byref(attr),0,-1,-1,0)
        if fd>=0:os.close(fd);result['events'][name]={'accessible':True}
        else:err=ctypes.get_errno();result['events'][name]={'accessible':False,'errno':err,'error':os.strerror(err)}
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--profile',type=Path,required=True);ap.add_argument('--cache',type=Path,required=True);ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--repeats',type=int,default=3);ap.add_argument('--child',choices=['default','Haswell']);ap.add_argument('--extended',action='store_true');a=ap.parse_args()
    if not a.child:
        a.out.mkdir(parents=True,exist_ok=True);dump(a.out/'pmu_probe.json',pmu_probe())
        env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_VERBOSE='2')
        for mode in ['Haswell','default']:
            if mode=='default':env.pop('OPENBLAS_CORETYPE',None)
            else:env['OPENBLAS_CORETYPE']=mode
            with (a.out/(mode+'.log')).open('a') as log:
                cmd=[sys.executable,__file__,*sys.argv[1:],'--child',mode]
                subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
            print('COMPLETE',mode,flush=True)
        dump(a.out/'SUCCESS.json',{'status':'passed','modes':['Haswell','default'],'scope':'pilot, not full 78-case confirmation'});return
    os.sched_setaffinity(0,{a.cpu});os.nice(15)
    import numpy as np, faiss, random, statistics
    from threadpoolctl import threadpool_limits,threadpool_info
    sys.path.insert(0,str(ROOT/'autotune_v2'))
    from adaptive import AdaptiveIndex,host_facts,digest
    from oracle_cache import exact_oracles
    def vectors(p,integer=False):
        x=np.fromfile(p,dtype='<i4');d=int(x[0]);x=x.reshape(-1,d+1);assert np.all(x[:,0]==d)
        return np.ascontiguousarray(x[:,1:] if integer else x[:,1:].view('<f4'))
    wrapper=json.loads(a.profile.read_text());payload=wrapper['payload'];assert wrapper['sha256']==digest(payload)
    entries={e['label']:e for e in payload['entries'].values()}
    scope=json.loads((ROOT/'autotune_v2/goal_scope.json').read_text())
    train=set(random.Random(scope['baseline_seed']).sample(range(128,10000),256))
    ids=random.Random(scope['confirmation_seed']).sample([i for i in range(128,10000) if i not in train],768)[:256]
    configs=[('sift1m',128,1),('sift1m',128,100),('sift1m',256,100)]
    if a.extended:configs+=[('sift1m',1,10),('glove25',1,10),('glove25',128,10)]
    assert all(f'{d}_q{q}_k{k}' in entries for d,q,k in configs)
    result={'blas_setting':a.child,'cpu':a.cpu,'identity':host_facts(),'faiss_version':faiss.__version__,'faiss_compile_options':faiss.get_compile_options(),'profile_sha256':hashlib.sha256(a.profile.read_bytes()).hexdigest(),'query_indices':ids,'repeats':a.repeats,'selection':'replay archived selection on matching host model, database key and kernel source; no recalibration','cases':[]}
    faiss.omp_set_num_threads(1)
    with threadpool_limits(limits=1):
      result['threadpools']=threadpool_info();assert all(p['num_threads']==1 for p in result['threadpools'])
      assert result['identity']['cpu']['model name']==payload['identity']['cpu']['model name']
      source=ROOT/'autotune_v2/src/autotune_kernels.cpp'
      assert hashlib.sha256(source.read_bytes()).hexdigest()==payload['identity']['src/autotune_kernels.cpp']
      previous=a.out/(a.child+'.json')
      if previous.exists():
        old=json.loads(previous.read_text())
        assert sorted(old['threadpools'],key=lambda t:t['filepath'])==sorted(result['threadpools'],key=lambda t:t['filepath'])
        for field in ['blas_setting','cpu','identity','profile_sha256','query_indices','repeats']:
            assert old[field]==result[field],f'Resume identity differs: {field}'
        result['cases']=old['cases']
      done={row['label'] for row in result['cases']}
      for dataset in dict.fromkeys(c[0] for c in configs):
        pending=[c for c in configs if c[0]==dataset and f'{c[0]}_q{c[1]}_k{c[2]}' not in done]
        if not pending:continue
        prefix='sift' if dataset=='sift1m' else 'glove'
        x=vectors(a.data/dataset/(prefix+'_base.fvecs'));queries=vectors(a.data/dataset/(prefix+'_query.fvecs'))
        gt=vectors(a.data/dataset/(prefix+'_groundtruth.ivecs'),True) if dataset=='sift1m' else None
        start=time.perf_counter();index=AdaptiveIndex(x);build_seconds=time.perf_counter()-start
        flat=faiss.IndexFlatL2(x.shape[1]);flat.add(x);sq=None
        if dataset=='sift1m':sq=faiss.IndexScalarQuantizer(x.shape[1],faiss.ScalarQuantizer.QT_8bit_direct,faiss.METRIC_L2);sq.train(x);sq.add(x)
        for _,nq,k in pending:
            label=f'{dataset}_q{nq}_k{k}';entry=entries[label];q=np.ascontiguousarray(queries[ids[:nq]])
            key=index.key(nq,k,index.prepare(q,k)[1]);assert key in payload['entries']
            index.profile={'entries':{key:entry}}
            od,oi,meta=exact_oracles(x,q,k,gt[ids[:nq]] if gt is not None else None,a.cache)
            def path(threshold):
                prev=faiss.cvar.distance_compute_blas_threshold
                try:faiss.cvar.distance_compute_blas_threshold=threshold;return flat.search(q,k)
                finally:faiss.cvar.distance_compute_blas_threshold=prev
            methods={'v2':lambda:index.search(q,k),'faiss_flat':lambda:flat.search(q,k),'faiss_direct':lambda:path(10**9),'faiss_blas':lambda:path(0)}
            if sq is not None:methods['faiss_sq8_direct']=lambda:sq.search(q,k)
            checks={}
            for name,call in methods.items():
                ds,found=call();assert found.shape==(nq,k) and np.all((found>=0)&(found<len(x)))
                assert all(len(set(row))==k for row in found)
                truth=np.sum((x[found].astype('float64')-q[:,None,:].astype('float64'))**2,axis=2)
                np.testing.assert_allclose(ds,truth,rtol=1e-5,atol=1e-4)
                np.testing.assert_allclose(truth,od,rtol=1e-5 if dataset=='glove25' else 0,atol=1e-6 if dataset=='glove25' else 0)
                checks[name]={'passed':True,'max_rank_gap':float(np.max(abs(truth-od)))}
            raw=[];rng=random.Random(2026120501)
            for rep in range(a.repeats):
                order=list(methods);rng.shuffle(order)
                for name in order:
                    start=time.perf_counter_ns();methods[name]();elapsed=(time.perf_counter_ns()-start)/1e6
                    raw.append({'repeat':rep,'method':name,'ms':elapsed})
            med={name:statistics.median(r['ms'] for r in raw if r['method']==name) for name in methods}
            best=min([n for n in med if n.startswith('faiss')],key=med.get)
            row={'label':label,'mode':entry['mode'],'index_build_seconds':build_seconds,'medians_ms':med,'best_faiss':best,'gain':med[best]/med['v2'],'checks':checks,'oracle':meta,'raw':raw}
            result['cases'].append(row);dump(a.out/(a.child+'.json'),result);print(label,row['gain'],flush=True)
        index.close();del index,x,queries,flat,sq,gt
    result['status']='passed';dump(a.out/(a.child+'.json'),result)

if __name__=='__main__':main()
