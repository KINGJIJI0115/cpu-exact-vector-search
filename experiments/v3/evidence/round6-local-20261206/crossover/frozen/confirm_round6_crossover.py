"""Measure first-use recovery using the predeclared round-six budget."""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path
from summarize_round6_e2e import HERE, read, sha, summarize


def dump(path, obj): path.write_text(json.dumps(obj, indent=2) + '\n')


def main():
    ap = argparse.ArgumentParser()
    for name in ['data','cache','prior','out']: ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True)
    a = ap.parse_args(); os.sched_setaffinity(0,{a.cpu})
    prior_plan = read(a.prior/'plan.json')
    assert prior_plan['cpu'] == a.cpu
    summary = summarize(a.prior); budget = prior_plan['crossover_budget']
    cases = []
    for row in summary['crossovers']:
        if row['state'] != 'warm_answers' or row['reference_blas'] != 'default': continue
        n = row['estimated_recovery_batches']; reason = None; points = None
        if n is None or row['extra_ready_seconds'] <= 0:
            reason = 'No positive recovery point: slower steady search or already lower startup cost'
        else:
            lower, upper = max(2,math.floor(n*budget['lower_factor'])), max(3,math.ceil(n*budget['upper_factor']))
            if upper > budget['max_requests'] or upper*row['reference_steady_seconds'] > budget['max_reference_search_seconds']:
                reason = 'Outside predeclared budget: 5000 requests or 120 seconds reference search per process'
            else: points = sorted(set([1,lower,upper]))
        cases.append(dict(row,skipped_reason=reason,checkpoints=points))
    a.out.mkdir(parents=True,exist_ok=False)
    sources = dict(prior_plan['source_sha256'])
    for p in ['summarize_round6_e2e.py','confirm_round6_crossover.py']: sources[p]=sha(HERE/p)
    plan=dict(prior_plan_sha256=sha(a.prior/'plan.json'),summary_sha256=None,
              source_sha256=sources,build=prior_plan['build'],cpu=a.cpu,cases=cases,budget=budget,
              seed=2026120602,scope='Each eligible default-Faiss recovery estimate gets three fresh paired processes at 0.75x and 1.25x estimate; D recalibrates unchanged training queries each time. Both methods run the original confirmation stream. Production search/profile unchanged.')
    dump(a.out/'prior-summary.json',summary);plan['summary_sha256']=sha(a.out/'prior-summary.json')
    dump(a.out/'plan.json',plan)
    snap=a.out/'frozen';snap.mkdir()
    for p in ['summarize_round6_e2e.py','confirm_round6_crossover.py']: (snap/p).write_bytes((HERE/p).read_bytes())
    rng=random.Random(plan['seed']);steps=[]
    for case in cases:
        if case['skipped_reason']:continue
        label=case['label'];dataset,qp,kp=label.split('_');nq,k=int(qp[1:]),int(kp[1:])
        prior=a.prior/label;folder=a.out/label;folder.mkdir()
        for p in ['queries.json','answers.npz','oracle.json']:(folder/p).write_bytes((prior/p).read_bytes())
        for repeat in range(budget['repeats']):
            methods=['D',case['reference']];rng.shuffle(methods)
            for method in methods:
                assert all(sha(HERE/p)==v for p,v in sources.items())
                state='warm_answers' if method=='D' else 'reuse';name=f'{method}-{repeat}'
                cmd=[sys.executable,str(HERE/'application_worker.py'),'--data',str(a.data),
                    '--profile',str(folder/(name+'-profile.json')),'--cache',str(a.cache),
                    '--queries',str(prior/'queries.json'),'--answers',str(prior/'answers.npz'),
                    '--out',str(folder/name),'--method',method,'--state',state,
                    '--dataset',dataset,'--nq',str(nq),'--k',str(k),'--cpu',str(a.cpu),
                    '--checkpoints',','.join(map(str,case['checkpoints']))]
                env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1');env.pop('OPENBLAS_CORETYPE',None)
                with (folder/(name+'.log')).open('w') as log:
                    start=time.perf_counter_ns();cmd+=['--parent-start-ns',str(start)]
                    child=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
                step=dict(label=label,name=name,repeat=repeat,method=method,state=state,blas='default',command=cmd,
                          returncode=child.returncode,process_wall_seconds=(time.perf_counter_ns()-start)/1e9)
                steps.append(step);dump(a.out/'steps.json',steps);child.check_returncode()
                r=read(folder/name/'SUCCESS.json');assert r['status']=='passed' and all(c['correct'] for c in r['checks'])
                print(label,name,round(step['process_wall_seconds'],3),flush=True)
    assert len(steps)==sum(not c['skipped_reason'] for c in cases)*budget['repeats']*2
    assert all(sha(HERE/p)==v for p,v in sources.items())
    dump(a.out/'steps.json',steps)
    dump(a.out/'SUCCESS.json',dict(status='passed',workers=len(steps)))


if __name__=='__main__':main()
