"""Frozen integrated v3: first-use and cached application costs versus Faiss."""
import argparse
import gc
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CONFIGS=[['sift1m',1,10],['glove25',8,10],['sift1m',128,100],['sift1m',256,100]]


def read(p): return json.loads(Path(p).read_text())
def dump(p,v): Path(p).write_text(json.dumps(v,indent=2)+'\n')


def main():
    ap=argparse.ArgumentParser()
    for name in ['data','cache','prior','out']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True)
    ap.add_argument('--smoke',action='store_true')
    ap.add_argument('--resume',action='store_true')
    a=ap.parse_args();os.sched_setaffinity(0,{a.cpu})
    os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    os.environ.pop('OPENBLAS_CORETYPE',None)
    import numpy as np
    from integrated_build import sha,ensure_build
    from calibrate_integrated import query_splits
    from calibrate import load_vectors
    from oracle_cache import exact_oracles
    from adaptive import host_facts
    prior=read(a.prior/'default78/manifest.json')
    assert prior['status']=='passed' and prior['correct_cases']==78
    sources=dict(prior['source_sha256'])
    for p in ['application_worker.py','run_round6_e2e.py']:sources[p]=sha(HERE/p)
    assert all(sha(HERE/p)==value for p,value in sources.items())
    build=ensure_build();assert build['reused']
    configs=[['glove25',8,10]] if a.smoke else CONFIGS
    repeats=1 if a.smoke else 3
    plan=dict(configs=configs,repeats=repeats,smoke=a.smoke,source_sha256=sources,
              prior_manifest_sha256=sha(a.prior/'default78/manifest.json'),
              prior_profile_sha256=sha(a.prior/'profile.json'),
              prior_choices={r['label']:r['mode'] for r in read(a.prior/'profile.json')['payload']['entries'].values()},
              host=host_facts(),cpu=a.cpu,build=build,query_indices=prior['query_indices'],splits=query_splits(),
              seed=2026120601,checkpoints=[1,10] if a.smoke else [1,10,100],
              crossover_budget=dict(max_requests=5000,max_reference_search_seconds=120,repeats=3,lower_factor=.75,upper_factor=1.25),
              short_methods=['faiss_flat','faiss_direct','faiss_sq8'],
              cold_scope='Three independent empty answer caches, D, SIFT Q1/K10' if not a.smoke else None,
              protocol='Three independent processes per arm, one CPU and one library thread. D calibrates each requested configuration on unchanged training queries, then pairs a new cached process with that choice. First-use includes prepare CLI, app input load, index construction and real searches. Correctness reference read only after application timing. Large-Q slow references stop at 10; compare measured common checkpoints only. No search-code changes or selection based on confirmation results.')
    a.out.mkdir(parents=True,exist_ok=a.resume)
    if a.resume:
        assert read(a.out/'plan.json')==plan
        assert not (a.out/'SUCCESS.json').exists(),'Completed run needs no resume'
    else:
        dump(a.out/'plan.json',plan)
        snap=a.out/'frozen';snap.mkdir()
        for name,value in sources.items():
            if name.endswith('.so'):continue
            target=snap/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((HERE/name).read_bytes())
    steps=read(a.out/'steps.json') if (a.out/'steps.json').exists() else []
    old={(r['label'],r['name']):r for r in steps};steps=[]
    rng=random.Random(plan['seed'])
    for dataset,nq,k in configs:
        label=f'{dataset}_q{nq}_k{k}';folder=a.out/label;folder.mkdir(exist_ok=True)
        ids=[prior['query_indices'][b*256:b*256+nq] for b in range(3)]
        assert not set(sum(ids,[]))&set(sum(plan['splits']['train']+plan['splits']['validation'],[]))
        if (folder/'answers.npz').exists():
            assert sha(folder/'answers.npz')==read(folder/'oracle.json')['answers_sha256']
            assert read(folder/'queries.json')==ids
        else:
            prefix='sift' if dataset=='sift1m' else 'glove'
            x=load_vectors(a.data/dataset/f'{prefix}_base.fvecs')
            queries=load_vectors(a.data/dataset/f'{prefix}_query.fvecs')
            answers={};meta=[]
            for b,batch in enumerate(ids):
                od,oi,m=exact_oracles(x,np.ascontiguousarray(queries[batch]),k,None,a.cache)
                assert m['cache_hits']==m['queries']
                answers[f'd{b}'],answers[f'i{b}']=od,oi;meta.append(m)
            np.savez(folder/'answers.npz',**answers);dump(folder/'queries.json',ids)
            dump(folder/'oracle.json',dict(metadata=meta,answers_sha256=sha(folder/'answers.npz')))
            del x,queries,answers,od,oi;gc.collect()
        jobs=[('D','default'),('faiss_flat','default'),('faiss_direct','default'),('faiss_blas','default'),('faiss_blas','Haswell')]
        if dataset=='sift1m':jobs.append(('faiss_sq8','default'))
        schedule=[]
        for repeat in range(repeats):
            order=list(jobs);rng.shuffle(order)
            for method,blas in order:
                for state in (['warm_answers','reuse'] if method=='D' else ['reuse']):schedule.append((repeat,method,blas,state))
        if not a.smoke and dataset=='sift1m' and nq==1:
            schedule.extend((repeat,'D','default','cold_answers') for repeat in range(repeats))
        for repeat,method,blas,state in schedule:
            name=f'{method}-{blas}-{repeat}-{state}';out=folder/name
            profile=folder/(f'{name}-profile.json' if state=='cold_answers' else f'{method}-{blas}-{repeat}-profile.json')
            cache=folder/(name+'-oracle-cache') if state=='cold_answers' else a.cache
            checkpoints=[1,10] if a.smoke or (nq>=128 and method in plan['short_methods']) else [1,10,100]
            if (out/'SUCCESS.json').exists():
                result=read(out/'SUCCESS.json')
                assert result['status']=='passed' and result['source_sha256']==sources['application_worker.py']
                assert (label,name) in old,'Completed output without supervisor record'
                step=old[label,name]
            else:
                assert not out.exists(),f'Incomplete process retained: {out}'
                assert all(sha(HERE/p)==value for p,value in sources.items())
                cmd=[sys.executable,str(HERE/'application_worker.py'),'--data',str(a.data),
                     '--profile',str(profile),'--cache',str(cache),'--queries',str(folder/'queries.json'),
                     '--answers',str(folder/'answers.npz'),'--out',str(out),'--method',method,'--state',state,
                     '--dataset',dataset,'--nq',str(nq),'--k',str(k),'--cpu',str(a.cpu),
                     '--checkpoints',','.join(map(str,checkpoints))]
                env=os.environ.copy()
                if blas=='Haswell':env['OPENBLAS_CORETYPE']='Haswell'
                else:env.pop('OPENBLAS_CORETYPE',None)
                with (folder/(name+'.log')).open('w') as log:
                    start=time.perf_counter_ns();cmd+=['--parent-start-ns',str(start)]
                    child=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
                step=dict(label=label,name=name,repeat=repeat,method=method,blas=blas,state=state,
                          command=cmd,returncode=child.returncode,process_wall_seconds=(time.perf_counter_ns()-start)/1e9)
                steps.append(step);dump(a.out/'steps.json',steps);child.check_returncode()
                result=read(out/'SUCCESS.json')
                assert result['status']=='passed' and all(c['correct'] for c in result['checks'])
                assert [c['requests'] for c in result['checkpoints']]==checkpoints
                print(f'{len(steps)} {label} {name} mode={result["mode"]} total={result["checkpoints"][-1]["total_seconds"]:.3f}s',flush=True)
                continue
            steps.append(step);dump(a.out/'steps.json',steps)
            print('RETAIN',label,name,flush=True)
    assert len(steps)==(6 if a.smoke else 84)
    assert all(sha(HERE/p)==value for p,value in sources.items())
    assert sha(a.prior/'profile.json')==plan['prior_profile_sha256']
    result=dict(status='passed',workers=len(steps),smoke=a.smoke,prior_profile_unchanged=True,
                application_worker_unchanged=True)
    dump(a.out/'SUCCESS.json',result);print(json.dumps(result),flush=True)


if __name__=='__main__':main()
