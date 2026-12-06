"""v4: bundled data, native tests, calibration, confirmation and a generated PDF."""
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent;V4=ROOT/'experiments/v4';V3=ROOT/'experiments/v3'
def dump(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read(p):return json.loads(Path(p).read_text())
def select_cpus(allowed):
    groups={}
    for cpu in sorted(allowed):
        folder=Path(f'/sys/devices/system/cpu/cpu{cpu}/topology')
        try:socket=int((folder/'physical_package_id').read_text());core=int((folder/'core_id').read_text())
        except (OSError,ValueError):socket,core=0,cpu
        nodes=list(folder.parent.glob('node[0-9]*'));node=int(nodes[0].name[4:]) if nodes else -1
        groups.setdefault((socket,node),{})
        groups[(socket,node)].setdefault(core,cpu)
    return list(max(groups.values(),key=len).values())[:8]
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--quick',action='store_true',help='Correctness, formal, sanitizers and real SIFTsmall; no full performance claim')
    ap.add_argument('--cpus',help='Comma-separated allowed logical CPUs; default up to 8 distinct visible physical cores in one visible NUMA node/socket')
    ap.add_argument('--threads',default='1,4,8',help='Fixed resource groups, filtered to available selected CPUs; default 1,4,8')
    ap.add_argument('--extended',action='store_true',help='Also repeat startup/application experiments, three processes per state/configuration')
    ap.add_argument('--out',type=Path);ap.add_argument('--cache',type=Path,default=V4/'runs/.oracle_cache');ap.add_argument('--profile-dir',type=Path,default=V4/'runs/profiles');a=ap.parse_args()
    if a.quick and a.extended:ap.error('--extended requires full mode')
    if not hasattr(os,'sched_getaffinity'):ap.error('Use x86-64 Linux/Ubuntu WSL')
    allowed=os.sched_getaffinity(0);cpus=list(map(int,a.cpus.split(','))) if a.cpus else select_cpus(allowed)
    if not cpus or len(set(cpus))!=len(cpus) or not set(cpus)<=allowed:ap.error('Invalid allowed CPU set')
    wanted=list(dict.fromkeys(map(int,a.threads.split(','))))
    if any(t<1 or t>128 for t in wanted):ap.error('Thread counts must be 1..128')
    groups=sorted(t for t in wanted if t<=len(cpus))
    if not groups:ap.error('No requested thread group fits the CPU set')
    os.sched_setaffinity(0,set(cpus));os.nice(10)
    out=(a.out or ROOT/'results'/('v4_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))).resolve();out.mkdir(parents=True,exist_ok=False)
    env=os.environ.copy();env.pop('PYTHONPATH',None);env.pop('OPENBLAS_CORETYPE',None);env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_WAIT_POLICY='PASSIVE',OMP_MAX_ACTIVE_LEVELS='1')
    data_id=hashlib.sha256((ROOT/'DATA_MANIFEST.json').read_bytes()).hexdigest()[:16]
    steps=[];started=time.perf_counter();base=ROOT/'baseline';indexes=V4/'runs/indexes'/data_id;indexes.mkdir(parents=True,exist_ok=True);a.profile_dir.mkdir(parents=True,exist_ok=True)
    def step(name,script,args=(),deps=False,extra=None):
        e=dict(env);e.update(extra or {})
        if deps:e['PYTHONPATH']=str(base/'.deps')
        cmd=[sys.executable,str(script),*map(str,args)];s=time.perf_counter();print('RUN',name,flush=True)
        with (out/(name+'.log')).open('w') as f:r=subprocess.run(cmd,cwd=ROOT,env=e,stdout=f,stderr=subprocess.STDOUT)
        steps.append(dict(name=name,command=cmd,seconds=time.perf_counter()-s,exit_code=r.returncode));dump(out/'steps.json',steps)
        if r.returncode:raise RuntimeError(f'{name} failed; see {out/(name+".log")}')
    try:
        if (ROOT/'MANIFEST.json').exists():step('verify_bundle',ROOT/'verify_bundle.py')
        step('verify_workloads',ROOT/'tools/verify_workloads.py')
        step('environment',base/'check_environment.py',['--json',out/'environment.json'])
        dump(out/'resources.json',dict(cpus=cpus,threads=groups,visible_topology='One visible core per NUMA node/socket/core pair; explicit --cpus overrides selection. WSL reports virtual topology.'))
        step('build',V4/'build.py',deps=True);shutil.copy2(V4/'build/build.json',out/'build.json')
        step('native_audit',V4/'audit_native.py',['--out',out/'native-audit.json'])
        step('index_tests',V4/'test_index.py',['--out',out/'index-tests.json'],True)
        step('selection_tests',V4/'test_selection.py',['--out',out/'selection-tests.json'],True)
        step('formal_v4',V4/'formal.py',['--out',out/'formal-v4'])
        step('asan_ubsan',V4/'sanitizers.py',['--kind','address','--out',out/'asan-ubsan'])
        step('tsan',V4/'sanitizers.py',['--kind','thread','--out',out/'tsan'])
        formal=out/'formal-v1';formal.mkdir()
        for name in ['formal_verify.py','formal_verify_byte.py']:
            shutil.copy2(base/name,formal/name);step(name,formal/name)
        for name,script in [('formal_dot',ROOT/'experiments/v2/formal_dot.py'),('formal_compact',V3/'formal_compact.py'),('formal_avx512',V3/'formal_avx512.py'),('formal_registry',V3/'formal_registry.py')]:
            step(name,script,['--out',out/(name+'.json' if name=='formal_avx512' else name)])
        # Preparation scripts read only the bundled raw archives, never fetch datasets.
        step('prepare_siftsmall',base/'prepare_data.py',deps=True)
        step('siftsmall',V4/'test_siftsmall.py',['--data',base/'data','--cache',a.cache,'--cpus',','.join(map(str,cpus[:min(4,len(cpus))])),'--out',out/'siftsmall.json'],True)
        performance={}
        if not a.quick:
            for name in ['prepare_sift1m.py','prepare_glove.py']:step(name,base/name,deps=True)
            step('verify_prepared',ROOT/'tools/verify_workloads.py',['--prepared'])
            for t in groups:
                group=','.join(map(str,cpus[:t]));profile=a.profile_dir/f't{t}.json'
                args=['--data',base/'data','--cache',a.cache,'--indexes',indexes,'--out',out/f'cal-t{t}','--profile',profile,'--cpus',group]
                if t>1 and 1 in groups:args+=['--prior',a.profile_dir/'t1.json']
                step(f'calibrate_t{t}',V4/'calibrate_v4.py',args,True)
                step(f'confirm_t{t}',V4/'benchmark.py',['--data',base/'data','--cache',a.cache,'--indexes',indexes,'--profile',profile,'--cpus',group,'--out',out/f'confirm-t{t}'],True)
                performance[str(t)]=read(out/f'confirm-t{t}/SUCCESS.json')
                if a.extended:
                    controls=out/f'app-controls-t{t}';step(f'app_controls_t{t}',V4/'prepare_app_controls.py',['--data',base/'data','--out',controls,'--cpus',group],True)
                    step(f'application_t{t}',V4/'application.py',['--data',base/'data','--cache',a.cache,'--indexes',indexes,'--profile',profile,'--faiss-indexes',controls,'--pilot',controls/'SUCCESS.json','--cpus',group,'--out',out/f'application-t{t}'],True)
            step('bandwidth',V4/'bandwidth.py',['--cpus',','.join(map(str,cpus)),'--out',out/'bandwidth'])
        report=out/'report';report.mkdir();lines=['# 本机 v4 自动校准复现报告','',f'使用逻辑 CPU：{cpus}。固定线程组：{groups}。','']
        if a.quick:lines+=['本次完成原生构建、接口与缓存检查、三组新增规约和六组既有规约、ASan/UBSan、TSan，以及包内 SIFTsmall 实际负载检查。快速模式未运行完整性能矩阵。','']
        else:
            lines+=['每个线程组先校准 26 个配置，再冻结选择，与 Faiss 在 3 批独立查询上进行 78 项对照。每项随机交错测量 7 次。','', '| 线程 | 正确配置/批次 | 不慢于最快 Faiss | 几何平均加速比 | 最小加速比 |','|---:|---:|---:|---:|---:|']
            for t,r in performance.items():lines.append(f'| {t} | {r["correct_cases"]}/78 | {r["faster_or_equal"]}/78 | {r["gain_geomean"]:.3f} | {r["gain_min"]:.3f} |')
            lines+=['','逐项计时、对照库线程设置、正确性记录和完整 CSV 在各 confirm 目录中。加速比为最快适用 Faiss 路径耗时除以自研耗时。','']
            plot_args=[]
            for t in groups:plot_args+=['--group',f'{t}={out/f"confirm-t{t}"}']
            step('figures',V4/'plot_reproduction.py',plot_args+['--out',report/'figures'])
            lines+=['![本机对照结果](figures/performance.png)','']
        lines+=['## 流程耗时','','| 步骤 | 秒 |','|---|---:|']+[f'| {s["name"]} | {s["seconds"]:.2f} |' for s in steps]
        lines+=['','补充：结果对应本次机器、CPU 集合和所测配置；数据准备、校准和查询分别计时。程序正确完成与是否快于 Faiss 分别记录。首次安装依赖需要网络，三份数据均从包内读取。','']
        (report/'reproduction_report.md').write_text('\n'.join(lines),encoding='utf-8')
        step('render_report',ROOT/'packaging/render_report.py',extra=dict(VECTOR_REPORT_DIR=str(report),VECTOR_REPORT_STEM='reproduction_report',VECTOR_REPORT_TITLE='本机 v4 自动校准复现报告'))
        assert (report/'reproduction_report.pdf').read_bytes().startswith(b'%PDF-')
        result=dict(status='passed',mode='quick' if a.quick else 'extended' if a.extended else 'full',cpus=cpus,threads=groups,correctness='passed',performance=performance or {'status':'not_evaluated'},steps=steps,total_seconds=time.perf_counter()-started)
        dump(out/'SUCCESS.json',result);print(json.dumps(dict(status='passed',out=str(out)),ensure_ascii=False),flush=True)
    except BaseException as error:
        dump(out/'FAILED.json',dict(status='failed',error=repr(error),steps=steps));raise
if __name__=='__main__':main()
