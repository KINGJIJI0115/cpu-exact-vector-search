"""Verify fourth-round provenance and regenerate concise result tables."""
import hashlib
import json
import math
import statistics as st
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    audit={'status':'passed','policy':{},'native':{}}
    lines=['# v3 第四轮：少候选校准与 AVX-512 原型','',
           '作者：赵信喆（51295903131）　日期：2026 年 12 月 5 日','',
           '本轮完成少候选校准优化，并验证复用紧凑索引的自研 AVX-512 整数搜索原型。旧版本继续保留。','',
           '## 1. 首次准备与应用总耗时','',
           '每组为三个独立进程的中位数。总耗时包含启动、当前配置校准、数据加载、建索引和 100 批查询；参考答案已有缓存。新旧版本使用相同原生库和搜索接口。','',
           '| 机器 | 配置 | 原校准（秒） | 新校准（秒） | 原应用总耗时（秒） | 新应用总耗时（秒） |',
           '|---|---|---:|---:|---:|---:|']
    for host,title in [('local','本机'),('server','学校服务器')]:
        folder=HERE/f'evidence/round4-{host}-20261205'
        for artifact in read(folder/'export.json')['files']:
            assert sha(folder/artifact['path'])==artifact['sha256'], artifact['path']
        policy=folder/'round4-policy'; plan=read(policy/'plan.json'); rows=read(policy/'rows.json')
        assert read(policy/'SUCCESS.json')=={'status':'passed','workers':12} and len(rows)==12
        for name in ['compact.py','integrated.py','application_worker.py','build/compact.so']:
            assert plan['sources']['old'][name]==plan['sources']['new'][name]
        for version in ['old','new']:
            for name in ['halving_policy.py','calibrate_integrated.py']:
                assert sha(folder/f'policy-source-{version}'/name)==plan['sources'][version][name]
                if version=='new': assert sha(HERE/name)==plan['sources'][version][name]
        for r in rows:
            result=read(policy/r['result']); case=Path(r['result']).parts[0]
            assert result['status']=='passed' and all(c['correct'] for c in result['checks'])
            assert result['source_sha256']==sha(HERE/'application_worker.py')
            assert result['answers_sha256']==sha(policy/case/'answers.npz')
            assert all(p['num_threads']==1 for p in result['threadpools'])
            profile=policy/case/f"{r['version']}-{r['repeat']}-profile.json"
            assert result['profile_sha256']==sha(profile)
            assert result['checkpoints'][-1]['total_seconds']==r['total100']
            caldir=(policy/r['result']).parent/'calibration'; cal=read(caldir/'SUCCESS.json')
            assert cal['status']=='passed' and cal['build']['reused']
            assert all(c['cache_hits']==c['queries'] for c in cal['oracle_calls'])
            splits=read(caldir/'policy.json')['splits']
            assert not set(sum(result['query_indices'],[]))&set(sum(splits['train']+splits['validation'],[]))
            if r['version']=='new':
                record=read(caldir/f'{case}_screening.json')
                assert record['strategy']=='direct_fine' and record['kept']==record['all_modes']
        summary=[]
        for label in sorted(set(r['label'] for r in rows)):
            values={v:{key:st.median(r[key] for r in rows if r['label']==label and r['version']==v)
                       for key in ['calibration_seconds','total100']} for v in ['old','new']}
            ranges={v:[min(r['total100'] for r in rows if r['label']==label and r['version']==v),
                       max(r['total100'] for r in rows if r['label']==label and r['version']==v)] for v in ['old','new']}
            summary.append(dict(label=label,medians=values,total100_ranges=ranges))
            o,n=values['old'],values['new']
            lines.append(f"| {title} | {label} | {o['calibration_seconds']:.3f} | {n['calibration_seconds']:.3f} | {o['total100']:.3f} | {n['total100']:.3f} |")
        grid=read(folder/'round4-small-grid/SUCCESS.json'); reuse=read(folder/'round4-small-reuse/SUCCESS.json')
        assert grid['status']=='passed' and grid['newly_calibrated']==10 and grid['screening_counts']['direct_fine']==10
        assert reuse['status']=='passed' and reuse['reused']==10 and reuse['newly_calibrated']==0
        assert read(folder/'round4-cache-check.json')['profiles_unchanged']
        regression=read(folder/'round4-integrated-tests.json')
        assert regression['status']=='passed'
        assert [regression[k] for k in ['searches','cache_cases','rejections','ownership']]==[552,192,40,2]
        formal=read(folder/'round4-aligned-formal.json')
        assert formal['status']=='passed' and len(formal['checks'])==8 and all(r['result']=='unsat' for r in formal['checks'])
        assert formal['source_sha256']==sha(HERE/'formal_avx512.py') and formal['candidate_source_sha256']==sha(HERE/'avx512_candidate.cpp')
        audit['policy'][host]=dict(summary=summary,workers=12,grid=grid['elapsed_seconds'],reuse=reuse['elapsed_seconds'])
    folder=HERE/'evidence/round4-server-20261205'
    layout_dir=HERE/'evidence/round4-local-20261205/code-layout'
    layout=read(layout_dir/'comparison.json')
    assert layout['old']['instruction_count']==layout['new']['instruction_count']==1151
    assert layout['old']['histogram']==layout['new']['histogram']
    assert int(layout['new']['address'],16)-int(layout['old']['address'],16)==48
    for version in ['old','new']:
        assert sha(layout_dir/f'{version}-r16.asm')==layout[version]['assembly_sha256']
    frozen=read(folder/'round4-aligned-selection.json')
    training=read(folder/'round4-aligned-train/training.json')
    names=[n for n in training[0]['medians_ms'] if n!='avx2']
    best=min(names,key=lambda n:sum(math.log(r['medians_ms'][n]) for r in training))
    assert best==frozen['name'] and read(folder/'round4-aligned-train/SUCCESS.json')['selected']==best
    build=read(folder/'native-build/build.json')
    assert build['candidate_source_sha256']==sha(HERE/'avx512_candidate.cpp')
    assert build['library_sha256']==frozen['sources']['build/avx512/candidate.so']
    for name,value in frozen['sources'].items():
        if not name.startswith('build/'): assert sha(HERE/name)==value
    safety=read(folder/'round4-aligned-native-safety.json')
    assert safety['native_cases']==432 and safety['asan_ubsan']
    assert read(HERE/'evidence/round4-local-20261205/round4-aligned-native-safety.json')['unsupported_guard']
    lines += ['', '少候选配置现在直接精测全部候选，避免先粗筛再重复测量。双机各十项受影响配置和选择复用均通过，旧策略选择文件会被识别为过期。GloVe 的改动幅度较小，三次进程耗时范围保存在审计 JSON 中。','',
              '## 2. 服务器大批量搜索','',
              f"训练阶段冻结的组合为 **{frozen['shape'][0]} 条查询一组、数据库块大小 {frozen['shape'][1]}**。下表耗时为三批确认查询各自中位数的中位数，加速比范围覆盖这三批。每批有五次随机交错计时。",'']
    for blas in ['default','Haswell']:
        run=folder/f'round4-aligned-{blas}'; plan=read(run/'plan.json'); success=read(run/'SUCCESS.json'); rows=read(run/'results.json')
        assert success['status']=='passed' and success['cases']==len(rows)==9
        assert success['selection_sha256']==sha(folder/'round4-aligned-selection.json')
        assert plan['sources']==frozen['sources'] and plan['host']==frozen['host']
        assert all(p['num_threads']==1 for p in success['threadpools'])
        architecture=[p['architecture'] for p in success['threadpools'] if p['prefix']=='libopenblas']
        assert len(architecture)==1
        summary=[]
        lines += [f"### {'默认' if blas=='default' else '固定 Haswell'} BLAS（实际 {architecture[0]}）",'',
                  '| SIFT 配置 | AVX2（毫秒） | 新 AVX-512（毫秒） | Faiss BLAS（毫秒） | 相对 Faiss 加速比范围 |',
                  '|---|---:|---:|---:|---:|']
        for row in rows:
            assert all(row['checks'].values()) and len(row['raw'])==15
            assert not set(row['query_indices'])&set(sum(frozen['query_indices'],[]))
            for name,ms in row['medians_ms'].items():
                assert ms==st.median(r['ms'] for r in row['raw'] if r['method']==name)
        for label in dict.fromkeys(r['label'] for r in rows):
            rr=[r for r in rows if r['label']==label]; assert sorted(r['batch'] for r in rr)==[0,1,2]
            med={n:st.median(r['medians_ms'][n] for r in rr) for n in ['avx2','avx512','faiss_blas']}
            gains=[r['medians_ms']['faiss_blas']/r['medians_ms']['avx512'] for r in rr]
            summary.append(dict(label=label,medians_ms=med,gains=gains))
            lines.append(f"| {label} | {med['avx2']:.1f} | {med['avx512']:.1f} | {med['faiss_blas']:.1f} | {min(gains):.3f}–{max(gains):.3f}× |")
        audit['native'][blas]=dict(architecture=architecture[0],summary=summary,cases=9,faster=sum(r['medians_ms']['avx512']<r['medians_ms']['faiss_blas'] for r in rows))
        lines += ['',f"这组对照中，新内核在 {audit['native'][blas]['faster']}/9 项配置与查询批次组合上快于 Faiss BLAS，全部结果通过独立答案核对。",'']
    lines += ['## 3. 实现复查','',
              '增加极大 N/Q 的整数边界拒绝条件后，16 查询候选的耗时一度从约 540 毫秒升至约 835 毫秒。反汇编显示函数位置偏移了 48 字节，函数大小与指令种类计数未变。指定 32 字节循环对齐后，重新训练恢复了原有速度；上表使用这份源码重新完成的独立确认结果。初步版、边界保护版和对齐版的原始记录全部保留，未改写前两份成绩。','',
              '## 4. 已完成的检查与下一步','',
              '双机组合接口各通过 552 项搜索、192 项缓存检查、40 项拒绝检查和 2 项内存所有权检查；服务器新内核通过 432 项原生测试及 ASan/UBSan，本机通过不支持 AVX-512 时的安全拒绝检查。双机各通过八项 Z3 规约检查。','',
              '少候选规则已更新到 v3 开发接口。AVX-512 原型保持独立，下一步将它作为支持机器上的可选候选加入自动校准，补齐候选身份、缓存与回退检查，再冻结实现并进行正式双机 78 项验证。','',
              '实验方法、运行命令和实现依据见 [ROUND4_METHOD.md](ROUND4_METHOD.md)。数据位于 `evidence/round4-local-20261205/` 与 `evidence/round4-server-20261205/`，审计命令为 `python3 experiments/v3/audit_round4.py`。','',
              '补充：AVX-512 性能表使用服务器单线程的三个大批量配置、每项三批独立查询；它尚未进入默认自动分派。本轮对照为 Faiss BLAS，课程完整路径集合与端到端应用收益在集成后统一确认。代码位置变化与对齐收益已有测量记录，具体硬件缓存原因仍需硬件计数器进一步分析。','']
    (HERE/'ROUND4_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
    (HERE/'round4-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__': main()
