"""Sequential, explicitly scoped additions after the full search/application run."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('host',choices=['local','server']);a=ap.parse_args()
    run=HERE/'runs';host=a.host;cpu=0 if host=='local' else 19
    sets=[[0,1,2,3],list(range(8))] if host=='local' else [list(range(16,20)),list(range(12,20))]
    env=os.environ.copy();env.update(PYTHONPATH=str(ROOT/'baseline/.deps'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',OMP_WAIT_POLICY='PASSIVE',OMP_MAX_ACTIVE_LEVELS='1')
    os.nice(10)
    rows=[]
    def run_step(name,script,args):
        cmd=[sys.executable,str(HERE/script),*map(str,args)];start=time.perf_counter()
        with (run/(name+'.log')).open('w') as fp:subprocess.run(cmd,env=env,stdout=fp,stderr=subprocess.STDOUT,check=True)
        rows.append(dict(name=name,seconds=time.perf_counter()-start,command=cmd));print('finished',name,flush=True)
    run_step('native-audit-'+host,'audit_native.py',['--out',run/f'native-audit-{host}.json'])
    if host=='server':run_step('bandwidth-final-server','bandwidth.py',['--cpus','19,18,17,16,15,14,13,12','--out',run/'bandwidth-final-server'])
    for cpus in sets:
        t=len(cpus);run_step(f'decompose-{host}-t{t}','decompose.py',['--data',ROOT/'baseline/data','--indexes',run/'indexes','--profile',run/f'profile-{host}-t{t}.json','--cpus',','.join(map(str,cpus)),'--out',run/f'decompose-{host}-t{t}.json'])
    run_step('calibration-comparison-'+host,'calibration_comparison.py',['--data',ROOT/'baseline/data','--cache',run/'.oracle_cache','--indexes',run/'indexes','--out',run/f'calibration-comparison-{host}','--cpu',cpu])
    if host=='server':run_step('single-thread-recheck-server','check_single_thread.py',['--data',ROOT/'baseline/data','--indexes',run/'indexes','--profile',run/'profile-server-t1.json','--v3-profile',run/'v3-profile.json','--cpu',cpu,'--out',run/'single-thread-recheck-server.json'])
    (run/f'supplement-{host}.json').write_text(json.dumps(dict(status='passed',steps=rows),indent=2)+'\n')

if __name__=='__main__':main()
