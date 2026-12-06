"""Independent v3 reproduction entry; the published v2 entry is preserved."""
import argparse
import csv
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
V3=ROOT/'experiments/v3'


def read(p):return json.loads(Path(p).read_text())
def dump(p,obj):Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--quick',action='store_true',help='Build, API/cache tests, formal checks and SIFTsmall; no calibration or performance claim')
    ap.add_argument('--cpu',type=int,help='One allowed logical CPU; defaults to lowest allowed')
    ap.add_argument('--both-blas',action='store_true',help='Also run a separate Haswell 78-case comparison after the default group')
    ap.add_argument('--force-calibration',action='store_true',help='Recalibrate all 26 configurations instead of reusing valid saved entries')
    ap.add_argument('--require-performance-target',action='store_true',help='After writing results, exit 3 unless every requested 78-case group is faster or equal')
    ap.add_argument('--out',type=Path,help='Fresh output directory')
    ap.add_argument('--profile',type=Path,default=V3/'runs/reproduction-selection.json')
    ap.add_argument('--cache',type=Path,default=V3/'runs/.oracle_cache')
    a=ap.parse_args()
    if a.quick and (a.both_blas or a.require_performance_target or a.force_calibration):ap.error('Performance/calibration options require full mode')
    if not hasattr(os,'sched_getaffinity'):ap.error('Run inside x86-64 Linux or Ubuntu/WSL')
    allowed=os.sched_getaffinity(0);cpu=a.cpu if a.cpu is not None else min(allowed)
    if cpu not in allowed:ap.error('CPU outside allowed affinity')
    os.sched_setaffinity(0,{cpu});os.nice(10)
    out=(a.out or ROOT/'results'/('v3_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))).resolve()
    out.mkdir(parents=True,exist_ok=False)
    profile=a.profile.resolve();cache=a.cache.resolve();base=ROOT/'baseline'
    env=os.environ.copy();env.pop('PYTHONPATH',None);env.pop('OPENBLAS_CORETYPE',None)
    env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    started=time.perf_counter();steps=[];performance=dict(status='not_evaluated',target_met=None,groups={})
    def step(name,script,args=(),deps=False,extra=None):
        e=dict(env);e.update(extra or {})
        if deps:e['PYTHONPATH']=str(base/'.deps')
        command=[sys.executable,str(script),*map(str,args)]
        print('RUN',name,flush=True);begin=time.perf_counter()
        with (out/(name+'.log')).open('w') as log:
            done=subprocess.run(command,cwd=ROOT,env=e,stdout=log,stderr=subprocess.STDOUT)
        steps.append(dict(name=name,command=command,seconds=time.perf_counter()-begin,exit_code=done.returncode,
                          blas_setting=e.get('OPENBLAS_CORETYPE','default')))
        dump(out/'steps.json',steps)
        if done.returncode:raise RuntimeError(f'{name} failed; see {out/(name+".log")}')
    try:
        step('environment',base/'check_environment.py',['--json',out/'environment.json'])
        step('build',V3/'integrated_build.py',deps=True)
        shutil.copy2(V3/'build/integrated-build.json',out/'build.json')
        step('integrated_tests',V3/'test_integrated.py',['--cpu',cpu,'--out',out/'integrated-tests.json'],True)
        step('dispatch_tests',V3/'test_avx512_dispatch.py',['--cpu',cpu,'--out',out/'dispatch-tests.json'],True)
        formal=out/'formal';formal.mkdir()
        for name in ['formal_verify.py','formal_verify_byte.py']:
            shutil.copy2(base/name,formal/name);step(name,formal/name)
        for name,target in [('formal_dot',out/'formal-dot'),('formal_compact',out/'formal-compact'),
                            ('formal_avx512',out/'formal-avx512.json'),('formal_registry',out/'formal-registry')]:
            script=ROOT/'experiments/v2/formal_dot.py' if name=='formal_dot' else V3/(name+'.py')
            step(name,script,['--out',target])
        step('prepare_siftsmall',base/'prepare_data.py',deps=True)
        if a.quick:
            selected=out/'quick-empty-selection.json'
            step('quick_empty_profile',V3/'create_quick_profile.py',['--cpu',cpu,'--out',selected],True)
        else:
            for name in ['prepare_sift1m.py','prepare_glove.py']:step(name,base/name,deps=True)
            args=['--data',base/'data','--profile',profile,'--oracle-cache',cache,'--out',out/'full26','--cpu',cpu]
            if a.force_calibration:args.append('--force')
            step('calibration',V3/'calibrate_integrated.py',args,True)
            calibration=read(out/'full26/SUCCESS.json')
            assert calibration['status']=='passed' and calibration['configs']==read(ROOT/'autotune_v2/goal_scope.json')['configs'] and calibration['full_scope']
            selected=out/'profile.json';shutil.copy2(profile,selected)
            assert len(read(selected)['payload']['entries'])==26
        selected_sha=sha(selected)
        step('siftsmall_tests',V3/'test_integrated_small.py',['--data',base/'data','--profile',selected,
             '--cache',cache,'--cpu',cpu,'--out',out/'siftsmall.json'],True)
        if not a.quick:
            groups={}
            for setting in ['default','Haswell'] if a.both_blas else ['default']:
                target=out/('default78' if setting=='default' else 'Haswell78')
                step(setting+'78',V3/'confirm_integrated78.py',['--data',base/'data','--profile',selected,
                     '--cache',cache,'--cpu',cpu,'--out',target],True,{'OPENBLAS_CORETYPE':'Haswell'} if setting=='Haswell' else None)
                m=read(target/'manifest.json');assert m['status']=='passed' and m['correct_cases']==78
                groups[setting]=dict(cases=78,correct=78,faster_or_equal=m['faster_or_equal'],gain_min=m['gain_min'],
                    gain_geomean=m['gain_geomean'],target_met=m['faster_or_equal']==78,threadpools=m['threadpools'])
            performance=dict(status='evaluated',target_met=all(g['target_met'] for g in groups.values()),groups=groups)
        assert sha(selected)==selected_sha
        report=out/'report';report.mkdir()
        lines=['# 本机 v3 自动校准版复现报告','',f'逻辑 CPU：{cpu}。自研、Faiss 与 BLAS 均为单线程。','']
        if a.quick:
            lines+=['本次为快速功能验收：完成原生构建、接口与缓存回归、六组形式化脚本及 SIFTsmall 实际负载检查。',
                    '选择文件为空，仅用于检查数据库回退。未进行 26 配置校准和 78 项性能比较，性能状态为 not_evaluated。','']
        else:
            lines += [f"本次完成 26 配置准备，其中新校准 {calibration['newly_calibrated']} 项、复用 {calibration['reused']} 项。选择冻结后与 Faiss 同轮比较。",'']
            for setting,g in performance['groups'].items():
                lines += [f'## {setting} BLAS 对照','',f"正确性 78/78，通过性能目标 {g['faster_or_equal']}/78，几何平均加速比 {g['gain_geomean']:.3f}×。",'',
                          '| 配置／批次 | 自研毫秒 | 最快 Faiss 毫秒 | Faiss／自研 |','|---|---:|---:|---:|']
                target=out/('default78' if setting=='default' else 'Haswell78')
                with (target/'summary.csv').open() as f:
                    for r in csv.DictReader(f):lines.append(f"| {r['label']} | {float(r['custom_ms']):.3f} | {float(r['best_faiss_ms']):.3f} | {float(r['gain']):.3f} |")
                lines.append('')
        lines+=['## 流程耗时','','| 步骤 | 秒数 |','|---|---:|']
        lines += [f"| {s['name']} | {s['seconds']:.3f} |" for s in steps]
        lines+=['','全部命令和日志保存在上级目录。性能比较结果与执行成功状态分别记录。',
                '补充：表中的搜索时间对应准备好的索引，数据准备与校准时间另列；快速模式不提供性能结论。端到端应用与成本回收实验使用 experiments/v3/ROUND6_METHOD.md 中的独立入口。','']
        (report/'reproduction_report.md').write_text('\n'.join(lines),encoding='utf-8')
        step('render_report',ROOT/'packaging/render_report.py',extra=dict(VECTOR_REPORT_DIR=str(report),
             VECTOR_REPORT_STEM='reproduction_report',VECTOR_REPORT_TITLE='本机 v3 自动校准版复现报告'))
        assert (report/'reproduction_report.pdf').read_bytes().startswith(b'%PDF-')
        result=dict(status='passed',execution_status='completed',correctness_status='passed',mode='quick' if a.quick else 'full',
                    cpu=cpu,performance=performance,selection_sha256=selected_sha,total_seconds=time.perf_counter()-started,
                    selection_entries=len(read(selected)['payload']['entries']),
                    source_sha256=sha(__file__),siftsmall_cases=read(out/'siftsmall.json')['cases'])
        dump(out/'performance.json',performance);dump(out/'SUCCESS.json',result)
        archive=out/'reproduction_evidence.zip'
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for p in sorted(out.rglob('*')):
                if p.is_file() and p!=archive and '.oracle_cache' not in p.parts and p.suffix!='.lock':z.write(p,p.relative_to(out))
        print(json.dumps(dict(output=str(out),**result),ensure_ascii=False),flush=True)
        return 3 if a.require_performance_target and not performance['target_met'] else 0
    except Exception as exc:
        (out/'SUCCESS.json').unlink(missing_ok=True)
        dump(out/'FAILED.json',dict(status='failed',error=str(exc),steps=steps))
        print(str(exc),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
