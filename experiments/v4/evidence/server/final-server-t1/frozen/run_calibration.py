import os,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2];where=sys.argv[1]
sets=[[0],[0,1,2,3],list(range(8))] if where=='local' else [[19],list(range(16,20)),list(range(12,20))]
env=os.environ.copy();env['PYTHONPATH']=str(root/'baseline/.deps');env['OMP_NUM_THREADS']='1';env['OPENBLAS_NUM_THREADS']='1'
for cpus in sets:
 out=root/f'experiments/v4/runs/cal-{where}-t{len(cpus)}';profile=root/f'experiments/v4/runs/profile-{where}-t{len(cpus)}.json'
 cmd=[sys.executable,str(root/'experiments/v4/calibrate_v4.py'),'--data',str(root/'baseline/data'),'--cache',str(root/'experiments/v4/runs/.oracle_cache'),'--indexes',str(root/'experiments/v4/runs/indexes'),'--out',str(out),'--profile',str(profile),'--cpus',','.join(map(str,cpus))]
 if len(cpus)>1:cmd+=['--prior',str(root/f'experiments/v4/runs/profile-{where}-t1.json')]
 with out.with_suffix('.log').open('w') as f:subprocess.run(cmd,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 print('finished',out.name,flush=True)
