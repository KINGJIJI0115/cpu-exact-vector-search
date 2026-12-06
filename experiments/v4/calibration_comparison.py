"""Three fresh-process comparisons with the published v3 calibration strategy."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
CONFIGS='sift1m:1:10,sift1m:128:100,glove25:1:10,glove25:128:10'
def main():
    ap=argparse.ArgumentParser()
    for k in ['data','cache','indexes','out']:ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=False);os.sched_setaffinity(0,{a.cpu});rows=[]
    env=os.environ.copy();env.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    for repeat in range(3):
        for version in ['v3','v4'] if repeat%2==0 else ['v4','v3']:
            out=a.out/f'{version}-r{repeat}';profile=a.out/f'{version}-r{repeat}-profile.json'
            cmd=[sys.executable,str(ROOT/'experiments/v3/calibrate_integrated.py' if version=='v3' else HERE/'calibrate_v4.py'),'--data',str(a.data),'--out',str(out),'--profile',str(profile),'--configs',CONFIGS]
            if version=='v3':cmd+=['--oracle-cache',str(a.cache),'--cpu',str(a.cpu),'--strategy','halving']
            else:cmd+=['--cache',str(a.cache),'--indexes',str(a.indexes),'--cpus',str(a.cpu)]
            start=time.perf_counter()
            with (a.out/f'{version}-r{repeat}.log').open('w') as fp:subprocess.run(cmd,env=env,stdout=fp,stderr=subprocess.STDOUT,check=True)
            row=dict(version=version,repeat=repeat,wall_seconds=time.perf_counter()-start,result=json.loads((out/'SUCCESS.json').read_text()))
            rows.append(row);print(version,repeat,row['wall_seconds'],flush=True)
    (a.out/'SUCCESS.json').write_text(json.dumps(dict(status='passed',cpu=a.cpu,configs=CONFIGS,rows=rows,scope='Four representative configurations, three fresh processes. v3 published halving vs v4 budgeted selection; inspect exclusive calibration stages separately from index persistence and process startup.'),indent=2)+'\n')
    # Choices are now frozen. Independent confirmation only evaluates them.
    from common import data_load,SearchIndex,load_vectors,query_splits,exact_oracles,verify,time_calls,np
    from integrated import SearchIndex as V3
    from benchmark import confirmation_ids
    ids=confirmation_ids(json.loads((ROOT/'autotune_v2/goal_scope.json').read_text()));quality=[]
    for dataset in ['sift1m','glove25']:
        x,queries=data_load(a.data,dataset)
        for repeat in range(3):
            with SearchIndex.load(a.indexes/(dataset+'.v4idx')).configure([a.cpu]) as new, V3(x,profile=a.out/f'v3-r{repeat}-profile.json') as old:
                assert new.load_profile(a.out/f'v4-r{repeat}-profile.json')=='matched' and old.profile_status=='matched'
                for ds,nq,k in [item.split(':') for item in CONFIGS.split(',')]:
                    if ds!=dataset:continue
                    nq,k=int(nq),int(k);q=np.ascontiguousarray(queries[ids[:nq]]);od,oi,oracle=exact_oracles(x,q,k,None,a.cache)
                    calls={'v3':lambda:old.search(q,k),'v4':lambda:new.search(q,k)}
                    checks={name:verify(x,q,k,call(),od,oi) for name,call in calls.items()}
                    raw,med=time_calls(calls,5,seed=2026120631+repeat)
                    quality.append(dict(dataset=dataset,nq=nq,k=k,repeat=repeat,checks=checks,raw=raw,medians=med,gain=med['v3']/med['v4'],query_indices=ids[:nq]))
    (a.out/'confirmation.json').write_text(json.dumps(dict(status='passed',rows=quality,scope='Four configs x three independently calibrated profiles, frozen before confirmation; five interleaved public searches per version. No confirmation-based retuning.'),indent=2)+'\n')
if __name__=='__main__':main()
