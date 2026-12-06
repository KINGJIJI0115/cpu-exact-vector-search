"""Accept the final complete ZIP in a fresh directory without repeating the full matrix."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time,zipfile
from pathlib import Path

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ['archive','workdir','out']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--wheel-cache',type=Path);ap.add_argument('--cpus',default='0,1,2,3');a=ap.parse_args()
    work=a.workdir.resolve();out=a.out.resolve();assert not work.exists() and not out.exists(),'Fresh directories required'
    work.mkdir(parents=True);out.mkdir(parents=True)
    with zipfile.ZipFile(a.archive) as z:
        assert len(z.namelist())==len(set(z.namelist()))
        for info in z.infolist():
            assert (work/info.filename).resolve().is_relative_to(work) and '\\' not in info.filename
        z.extractall(work)
    assert not (work/'baseline/.deps').exists() and not (work/'experiments/v4/runs').exists()
    env=os.environ.copy();env.pop('PYTHONPATH',None);env.pop('OPENBLAS_CORETYPE',None)
    env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_WAIT_POLICY='PASSIVE',OMP_MAX_ACTIVE_LEVELS='1')
    if a.wheel_cache:env.update(PIP_NO_INDEX='1',PIP_FIND_LINKS=str(a.wheel_cache.resolve()))
    steps=[];python=sys.executable
    def step(name,command,deps=False):
        e=dict(env)
        if deps:e['PYTHONPATH']=str(work/'baseline/.deps')
        start=time.perf_counter()
        with (out/(name+'.log')).open('w') as fp:r=subprocess.run(list(map(str,command)),cwd=work,env=e,stdout=fp,stderr=subprocess.STDOUT)
        row=dict(name=name,command=list(map(str,command)),seconds=time.perf_counter()-start,exit_code=r.returncode);steps.append(row)
        (out/'steps.json').write_text(json.dumps(steps,indent=2)+'\n');print(json.dumps(row),flush=True);r.check_returncode()
    step('manifest_before',[python,'verify_bundle.py']);step('raw_workloads',[python,'tools/verify_workloads.py'])
    step('importer_regression',[python,'packaging/test_v3_packaging.py'])
    quick=work/'results/acceptance-quick-v4'
    step('quick',['bash','reproduce.sh','--quick','--cpus',a.cpus,'--threads','1,4','--out',quick])
    step('check_environment',['bash','reproduce.sh','--check-env'])
    offline="""import runpy,socket,urllib.request
def denied(*args,**kwargs):raise RuntimeError('Network disabled for workload preparation acceptance')
socket.socket.connect=denied
socket.socket.connect_ex=denied
socket.create_connection=denied
urllib.request.urlopen=denied
for name in ['prepare_data.py','prepare_sift1m.py','prepare_glove.py']:runpy.run_path('baseline/'+name,run_name='__main__')
"""
    step('offline_prepare_all_workloads',[python,'-c',offline],True)
    step('prepared_workloads',[python,'tools/verify_workloads.py','--prepared'])
    v4=work/'experiments/v4';data=work/'baseline/data';run=v4/'runs';profile=run/'acceptance-selection.json';cache=run/'.oracle_cache';indexes=run/'acceptance-indexes'
    cal=work/'results/acceptance-calibration';reuse=work/'results/acceptance-reuse';confirm=work/'results/acceptance-confirmation'
    shared=['--data',data,'--profile',profile,'--cache',cache,'--indexes',indexes,'--cpus',a.cpus]
    command=[python,v4/'calibrate_v4.py',*shared,'--configs','glove25:1:10,sift1m:1:10']
    step('two_config_calibration',command+['--out',cal],True)
    step('two_config_reuse',command+['--out',reuse],True)
    assert len(read(cal/'SUCCESS.json')['records'])==2 and all(r['status']=='calibrated' for r in read(cal/'SUCCESS.json')['records'])
    assert len(read(reuse/'SUCCESS.json')['records'])==2 and all(r['status']=='reused' for r in read(reuse/'SUCCESS.json')['records'])
    step('two_config_confirmation',[python,v4/'benchmark.py',*shared,'--out',confirm,'--smoke'],True)
    assert read(confirm/'SUCCESS.json')['correct_cases']==2
    step('confirmation_figure',[python,v4/'plot_reproduction.py','--group',f'{len(a.cpus.split(","))}={confirm}','--out',out/'confirmation-figure'])
    step('manifest_after',[python,'verify_bundle.py'])
    success=read(quick/'SUCCESS.json');assert success['status']=='passed' and success['mode']=='quick'
    assert success['performance']['status']=='not_evaluated'
    for src,name in [(quick,'quick-result'),(cal,'calibration'),(reuse,'reuse'),(confirm,'confirmation')]:shutil.copytree(src,out/name,ignore=shutil.ignore_patterns('check-address','check-thread','triad'))
    shutil.copy2(profile,out/'two-config-profile.json');shutil.copy2(__file__,out/'accept_v4_release.py')
    record=dict(status='passed',archive_sha256=sha(a.archive),archive_bytes=a.archive.stat().st_size,independent_extraction=True,fresh_dependency_directory=True,fresh_selection=True,
                software_install='official pinned wheels from external software cache' if a.wheel_cache else 'configured repositories',
                bundled_raw_workloads=3,workload_preparation_network_disabled=True,prepared_files_verified=8,calibration_configs=2,reused_configs=2,
                confirmation_cases=2,quick=success,steps=steps,full_468_repeated=False,root_entry='reproduce.sh -> reproduce_v4.sh -> reproduce_v4.py',
                scope='Final artifact acceptance; formal 468-case performance and full application data are preserved in experiments/v4/evidence. Packaging smoke results do not replace them.')
    (out/'SUBMISSION_VERIFIED.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='passed',archive_sha256=record['archive_sha256'],steps=len(steps))),flush=True)

if __name__=='__main__':main()
