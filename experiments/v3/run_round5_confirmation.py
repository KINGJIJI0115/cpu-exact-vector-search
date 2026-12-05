"""Continue after full calibration: reuse, real regression, then two frozen 78 grids."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
from integrated_build import sha

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def main():
    ap=argparse.ArgumentParser()
    for name in ['data','cache','baseline-cache','previous-root','out']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--z3-path',type=Path)
    a=ap.parse_args();os.sched_setaffinity(0,{a.cpu})
    assert (a.out/'full26/SUCCESS.json').exists() and not (a.out/'post-plan.json').exists()
    full=json.loads((a.out/'full26/SUCCESS.json').read_text());assert full['status']=='passed' and full['newly_calibrated']==26
    profile=a.out/'profile.json';before=sha(profile)
    for product in ['build/compact.so','build/avx512/candidate.so']:
        assert sha(HERE/product)==sha(a.previous_root/'experiments/v3'/product),product
    plan=dict(cpu=a.cpu,profile_sha256=before,native_unchanged_from_previous=True,
              source_sha256={p.name:sha(p) for p in HERE.glob('*.py')},cpp_sha256=sha(HERE/'avx512_candidate.cpp'))
    (a.out/'post-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    env.pop('OPENBLAS_CORETYPE',None)
    steps=[]
    def run(name,script,args,extra=None):
        command=[sys.executable,str(HERE/script),*map(str,args)]
        started=time.perf_counter();child_env=dict(env);child_env.update(extra or {})
        with (a.out/(name+'.log')).open('w') as log:
            child=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=child_env)
            for line in child.stdout:
                log.write(line);log.flush();print(name+': '+line.rstrip(),flush=True)
            code=child.wait()
        steps.append(dict(name=name,command=command,seconds=time.perf_counter()-started,exit_code=code))
        (a.out/'steps.json').write_text(json.dumps(steps,indent=2)+'\n')
        if code:raise RuntimeError(f'{name} failed with exit code {code}')
    run('reuse','calibrate_integrated.py',['--data',a.data,'--oracle-cache',a.cache,'--profile',profile,'--out',a.out/'reuse','--cpu',a.cpu])
    reuse=json.loads((a.out/'reuse/SUCCESS.json').read_text());assert reuse['reused']==26 and reuse['newly_calibrated']==0
    assert sha(profile)==before
    proof_env={'PYTHONPATH':str(a.z3_path)+os.pathsep+env.get('PYTHONPATH','')} if a.z3_path else None
    run('formal','formal_registry.py',['--out',a.out/'formal'],proof_env)
    combined=a.out/'.oracle_cache';combined.mkdir()
    counts={}
    for source in [a.cache,a.baseline_cache]:
        count=0
        for old in source.glob('*.npz'):
            dst=combined/old.name
            if dst.exists():continue
            try:os.link(old,dst)
            except OSError:shutil.copy2(old,dst)
            count+=1
        counts[str(source)]=count
    (a.out/'reference-cache.json').write_text(json.dumps(counts,indent=2)+'\n')
    run('siftsmall','test_integrated_small.py',['--data',a.data,'--cache',combined,'--profile',profile,'--cpu',a.cpu,'--out',a.out/'siftsmall.json'])
    common=['--data',a.data,'--cache',combined,'--profile',profile,'--cpu',a.cpu]
    run('smoke','confirm_integrated78.py',common+['--out',a.out/'smoke','--smoke'])
    run('default78','confirm_integrated78.py',common+['--out',a.out/'default78'])
    run('Haswell78','confirm_integrated78.py',common+['--out',a.out/'Haswell78'],{'OPENBLAS_CORETYPE':'Haswell'})
    assert sha(profile)==before
    result=dict(status='passed',profile_sha256=before,default=json.loads((a.out/'default78/SUCCESS.json').read_text()),
                Haswell=json.loads((a.out/'Haswell78/SUCCESS.json').read_text()))
    (a.out/'SUCCESS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
