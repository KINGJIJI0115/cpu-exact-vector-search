import os,sys,subprocess
from pathlib import Path
r=Path(__file__).resolve().parents[2];v=r/'experiments/v4';env=os.environ.copy();env['PYTHONPATH']=str(r/'.tools')+':'+str(r/'baseline/.deps');env['OMP_NUM_THREADS']='1';env['OPENBLAS_NUM_THREADS']='1'
steps=[('test_index.py',['--out',v/'runs/test-index-final-server.json']),('test_selection.py',['--out',v/'runs/test-selection-final-server.json']),('test_siftsmall.py',['--data',r/'baseline/data','--cache',v/'runs/.oracle_cache','--cpus','16,17,18,19','--out',v/'runs/test-siftsmall-server.json']),('formal.py',['--out',v/'runs/formal-final-server']),('sanitizers.py',['--kind','address','--out',v/'runs/asan-final-server']),('sanitizers.py',['--kind','thread','--out',v/'runs/tsan-pinned-server']),('bandwidth.py',['--cpus','12,13,14,15,16,17,18,19','--out',v/'runs/bandwidth-server'])]
for script,args in steps[3:]:
 print('RUN',script,flush=True)
 with (v/'runs'/('validation-'+script+'.log')).open('w') as f:subprocess.run(['taskset','-c','12-19','python3',str(v/script),*map(str,args)],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 print('PASS',script,flush=True)
for script in ['run_calibration.py','run_final.py']:subprocess.run(['python3',str(v/script),'server'],env=env,check=True)
