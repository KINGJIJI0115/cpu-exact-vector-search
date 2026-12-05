"""Recompute round-five results from archived raw measurements; no benchmark run."""
import argparse
import csv
import hashlib
import json
import math
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p, v): Path(p).write_text(json.dumps(v, indent=2)+'\n', encoding='utf-8')


def timing(record, repeats):
    raw = record['raw']
    med = record.get('medians_ms', record.get('medians'))
    assert len(raw) == len(med)*repeats
    for method, value in med.items():
        rr = [r for r in raw if str(r['method']) == str(method)]
        assert sorted(r['repeat'] for r in rr) == list(range(repeats))
        assert all(math.isfinite(r['ms']) and r['ms'] > 0 for r in rr)
        assert st.median(r['ms'] for r in rr) == value
    checks = record.get('checks', record.get('validation'))
    assert set(map(str, checks)) == set(map(str, med))
    assert all(c['correct'] for c in checks.values())


def aggregate(rows):
    return dict(cases=len(rows), faster_or_equal=sum(r['faster_or_equal'] for r in rows),
                gain_min=min(r['gain'] for r in rows), gain_max=max(r['gain'] for r in rows),
                gain_geomean=math.exp(st.mean(math.log(r['gain']) for r in rows)),
                slower=[r for r in rows if not r['faster_or_equal']])


def config_stats(rows,q,k):
    selected=[r for r in rows if r['dataset']=='sift1m' and r['q']==q and r['k']==k]
    assert sorted(r['batch'] for r in selected)==[0,1,2]
    return dict(custom_ms=st.median(r['custom_ms'] for r in selected),
                faiss_ms=st.median(r['best_faiss_ms'] for r in selected),
                gain_min=min(r['gain'] for r in selected),gain_max=max(r['gain'] for r in selected))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--host',choices=['local','server'],help='Audit one completed archive; omit for both and the full report')
    args=ap.parse_args()
    audit = dict(status='passed', hosts={})
    common_queries = common_sources = common_data = None
    all_rows = []
    for host in ([args.host] if args.host else ['local', 'server']):
        folder = HERE/f'evidence/round5-{host}-20261205'
        for entry in read(folder/'export.json')['files']:
            assert sha(folder/entry['path']) == entry['sha256'], entry['path']
        p = folder/'round5'
        full, reuse = read(p/'full26/SUCCESS.json'), read(p/'reuse/SUCCESS.json')
        assert full['status'] == reuse['status'] == 'passed'
        assert full['full_scope'] and full['newly_calibrated'] == 26 and full['reused'] == 0
        assert reuse['full_scope'] and reuse['reused'] == 26 and reuse['newly_calibrated'] == 0
        assert all(r['cache_hits'] == r['queries'] for r in full['oracle_calls'])
        wrapped = read(p/'profile.json')
        profile = wrapped['payload']
        assert wrapped['sha256'] == hashlib.sha256(json.dumps(profile,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        assert profile['complete'] and len(profile['entries']) == 26
        identity = profile['identity']
        assert identity['capabilities']['avx512'] == (host == 'server')
        plan = read(p/'post-plan.json')
        assert plan['native_unchanged_from_previous']
        assert plan['profile_sha256'] == sha(p/'profile.json') == read(p/'SUCCESS.json')['profile_sha256']
        archived_only=[]
        for name, value in plan['source_sha256'].items():
            assert sha(folder/'source'/name) == value
            if host=='server' and name=='recheck_grid3.py':
                # The isolated server directory retained this unused round-three
                # helper. Keep its original bytes, rather than add it to the API.
                assert not any(name in ' '.join(s['command']) for s in read(p/'steps.json'))
                archived_only.append(name)
            else: assert sha(HERE/name) == value, name
        assert plan['cpp_sha256'] == sha(HERE/'avx512_candidate.cpp')
        assert full['source_sha256'] == reuse['source_sha256'] == sha(HERE/'calibrate_integrated.py')
        build = read(p/'build.json')['manifest']
        for name, value in build['inputs'].items(): assert sha(ROOT/name) == value
        for name, value in build['products'].items():
            if name.startswith('experiments/v3/build/') and not name.endswith('.so'):
                assert sha(folder/'native-build'/name.removeprefix('experiments/v3/build/')) == value
        old = HERE/f'evidence/round4-{host}-20261205'
        assert read(old/'native-build/build.json')['library_sha256'] == build['products']['experiments/v3/build/avx512/candidate.so']
        assert read(old/'round4-policy/plan.json')['sources']['new']['build/compact.so'] == build['products']['experiments/v3/build/compact.so']
        safety = read(old/'round4-aligned-native-safety.json')
        assert safety['status'] == 'passed'
        if host == 'server': assert safety['native_cases'] == 432 and safety['asan_ubsan']
        else: assert safety['unsupported_guard']
        regression, dispatch = read(p/'integrated-tests.json'), read(p/'dispatch-tests.json')
        assert regression['status'] == dispatch['status'] == 'passed'
        assert regression['searches'] == (552 if host == 'local' else 600)
        assert [regression[k] for k in ['cache_cases','rejections','ownership']] == [192,40,2]
        assert dispatch['avx512'] == (host == 'server') and dispatch['range_checks'] == 10
        assert [dispatch[k] for k in ['searches','cache_rejections','unavailable_rejections']] == ([0,1,12] if host == 'local' else [12,85,0])
        proof = read(p/'formal/SUCCESS.json')
        assert proof['status'] == 'passed' and proof['unguarded_mutant'] == 'sat'
        assert len(proof['proofs']) == 7 and all(r['result'] == 'unsat' for r in proof['proofs'])
        assert proof['source_sha256'] == sha(HERE/'formal_registry.py')
        assert proof['registry_sha256'] == sha(HERE/'candidate_registry.py')
        small = read(p/'siftsmall.json')
        assert small['status'] == 'passed' and small['cases'] == len(small['rows']) == (114 if host == 'local' else 150)
        assert all(r['correct'] for r in small['rows'])
        assert len(read(p/'steps.json')) == 6 and all(r['exit_code'] == 0 for r in read(p/'steps.json'))
        policy = read(p/'full26/policy.json')
        assert policy['identity'] == identity
        entries = {r['label']:r for r in profile['entries'].values()}
        for label, entry in entries.items():
            assert entry['validated']
            train = read(p/f'full26/{label}_training.json')
            screening = read(p/f'full26/{label}_screening.json')
            validation = read(p/f'full26/{label}_validation.json')
            assert train['selected']['mode'] == entry['mode']
            assert entry['mode'] in screening['kept']
            eligible = [m for m in entry['trained_modes'] if m != 7 and all(r['medians']['7']/r['medians'][str(m)] >= policy['protocol']['threshold'] for r in train['batches'])]
            chosen = min(eligible,key=lambda m:sum(math.log(r['medians'][str(m)]) for r in train['batches'])) if eligible else 7
            assert chosen == entry['mode']
            if host == 'local': assert all(m < 300 for m in screening['all_modes'])
            for split, records in [('train',train['batches']),('validation',validation)]:
                assert len(records) == 2
                for batch, rec in enumerate(records):
                    timing(rec,5)
                    assert rec['query_indices'] == policy['splits'][split][batch][:entry['nq']]
        host_result = dict(calibration_seconds=full['elapsed_seconds'], reuse_seconds=reuse['elapsed_seconds'],
                           modes={k:v['mode'] for k,v in entries.items()}, regression=regression, dispatch=dispatch,
                           siftsmall_cases=small['cases'], formal_proofs=7, archived_only_sources=archived_only, groups={})
        for setting in ['default','Haswell']:
            run = p/(setting+'78')
            manifest, success = read(run/'manifest.json'), read(run/'SUCCESS.json')
            assert manifest['status'] == success['status'] == 'passed'
            assert manifest['expected_cases'] == manifest['correct_cases'] == 78 and manifest['repeats'] == 7
            assert manifest['identity'] == identity and manifest['blas_setting'] == setting
            assert manifest['cpu'] == (0 if host == 'local' else 19)
            assert all(t['num_threads'] == 1 for t in manifest['threadpools'])
            arch = [t['architecture'] for t in manifest['threadpools'] if t['prefix'] == 'libopenblas']
            assert len(arch) == 1
            assert arch[0] == ('Haswell' if setting == 'Haswell' else ('Prescott' if host == 'local' else 'SkylakeX'))
            assert manifest['external_sha256']['profile'] == sha(p/'profile.json') == sha(run/'frozen/profile.json')
            source = manifest['source_sha256']
            for name,value in source.items():
                if name.endswith('.so'): assert build['products']['experiments/v3/'+name] == value
                else: assert sha(HERE/name) == sha(run/'frozen'/name) == value
            for key, path in [('scope','goal_scope.json'),('oracle','oracle_cache.py'),('adaptive','adaptive.py')]:
                assert manifest['external_sha256'][key] == sha(ROOT/'autotune_v2'/path)
            assert manifest['external_sha256']['legacy_library'] == build['products']['autotune_v2/build/libautotune.so']
            comparable_sources = {k:v for k,v in source.items() if not k.endswith('.so')}
            if common_queries is None: common_queries, common_sources = manifest['query_indices'], comparable_sources
            assert manifest['query_indices'] == common_queries and comparable_sources == common_sources
            assert len(common_queries) == len(set(common_queries)) == 768
            assert manifest['splits'] == policy['splits']
            assert not set(common_queries) & set(sum(policy['splits']['train']+policy['splits']['validation'],[]))
            setup = read(run/'setup.json')
            data = {d:{k:s[k] for k in ['database_hash','query_sha256']} for d,s in setup.items()}
            if common_data is None: common_data = data
            assert data == common_data
            rows=[]
            for dataset, q, k in manifest['scope']['configs']:
                for batch in range(3):
                    label=f'{dataset}_q{q}_k{k}_b{batch}'
                    record=read(run/(label+'.json')); row=record['summary']; timing(record,7)
                    assert row['label']==label and (row['dataset'],row['q'],row['k'],row['batch'])==(dataset,q,k,batch)
                    assert row['correct'] and record['query_indices']==common_queries[batch*256:batch*256+q]
                    entry=entries[f'{dataset}_q{q}_k{k}']
                    assert (row['mode'],row['block'])==(entry['mode'],entry['block'])
                    assert entry['database_hash']==data[dataset]['database_hash'] and entry['query_file_sha256']==data[dataset]['query_sha256']
                    methods=manifest['scope']['faiss_methods'][dataset]
                    med=record['medians_ms']; best=min(methods,key=med.get)
                    assert set(med)==set(methods)|{'v3'} and best==row['best_faiss_method']
                    assert med['v3']==row['custom_ms'] and med[best]==row['best_faiss_ms']
                    assert row['gain']==med[best]/med['v3'] and row['faster_or_equal']==(row['gain']>=1)
                    rows.append(row)
            assert len({r['label'] for r in rows})==78 and rows==read(run/'partial.json')
            with (run/'summary.csv').open(newline='') as f: csvrows=list(csv.DictReader(f))
            assert [r['label'] for r in csvrows]==[r['label'] for r in rows]
            assert all(float(c['gain'])==r['gain'] for c,r in zip(csvrows,rows))
            stats=aggregate(rows)
            for key in ['faster_or_equal','gain_min','gain_geomean']: assert math.isclose(success[key],stats[key],rel_tol=1e-12)
            stats.update(architecture=arch[0],seconds=success['seconds'],
                         datasets={d:aggregate([r for r in rows if r['dataset']==d]) for d in ['glove25','sift1m']},
                         key_configs={f'{q}/{k}':config_stats(rows,q,k) for q,k in [(128,1),(128,100),(256,100)]})
            host_result['groups'][setting]=stats; all_rows+=rows
        audit['hosts'][host]=host_result
    audit['overall']=aggregate(all_rows)
    followup=HERE/'evidence/round5-local-20261205/round5/q1-followup'
    if 'local' in audit['hosts'] and followup.exists():
        plan=read(followup/'plan.json'); success=read(followup/'SUCCESS.json')
        assert plan['source_sha256']==sha(HERE/'recheck_round5_q1.py')
        assert plan['independent_processes']==3 and plan['repeats']==21 and not plan['change_to_search_or_selection']
        local=followup.parent
        assert plan['profile_sha256']==sha(local/'profile.json')
        assert plan['formal_manifest_sha256']==sha(local/'Haswell78/manifest.json')
        assert plan['frozen_source_sha256']==read(local/'Haswell78/manifest.json')['source_sha256']
        repeated=[]
        for process in range(3):
            run=followup/f'process-{process}'; checks=read(run/'SUCCESS.json'); rows=read(run/'results.json')
            assert checks['status']=='passed' and checks['worker']==process and checks['cpu']==0
            assert checks['source_sha256']==plan['source_sha256'] and checks['profile_sha256']==plan['profile_sha256']
            assert all(p['num_threads']==1 for p in checks['threadpools'])
            assert {r['summary']['label'] for r in rows}=={f'glove25_q1_k{k}_b{b}' for k in [10,100] for b in range(3)}
            for r in rows:
                timing(r,21); row=r['summary']; assert row['process']==process and row['mode']==7
                med=r['medians_ms']; best=min((n for n in med if n!='v3'),key=med.get)
                assert row['gain']==med[best]/med['v3'] and row['faster_or_equal']==(row['gain']>=1)
                assert r['query_indices']==common_queries[row['batch']*256:row['batch']*256+1]
                repeated.append(row)
        audit['q1_followup']=aggregate(repeated)
        assert success['status']=='passed' and success['cases']==18 and success['faster_or_equal']==audit['q1_followup']['faster_or_equal']
        audit['q1_followup']['rows']=repeated
    dump(HERE/(f'round5-{args.host}-audit.json' if args.host else 'round5-audit.json'),audit)
    if not args.host: report(audit)
    print(json.dumps(dict(status='passed',overall=audit['overall'],groups={h:{s:{k:r[k] for k in ['cases','faster_or_equal','gain_min','gain_geomean']} for s,r in v['groups'].items()} for h,v in audit['hosts'].items()}),indent=2))


def report(a):
    lines=['# v3 第五轮：自动选择 AVX2 / AVX-512 与双机完整对照','',
           '作者：赵信喆（51295903131）　实验日期：2026 年 12 月 5–6 日','',
           '本轮将第四轮的新内核接入自动校准和公开搜索接口。同一套程序在本机选择 AVX2，在学校服务器的大批量整数搜索中选择 AVX-512。查询时执行保存的选择，不调用 BLAS，也不在搜索过程中重新调参。','',
           '## 1. 完整性能结果','',
           '每组覆盖 26 个配置、每个配置三批独立查询，共 78 项。每项七次随机交错计时，比较对象取 Faiss 默认、强制直接计算、强制 BLAS 以及 SIFT 精确 SQ8 路径中的最快者。加速比为 Faiss 耗时除以本项目耗时，大于 1 表示本项目更快。','',
           '| 机器 | BLAS 实际架构 | 正确项数 | 更快或相同 | 最小加速比 | 几何平均加速比 |',
           '|---|---|---:|---:|---:|---:|']
    titles={'local':'本机','server':'学校服务器'}
    for host,v in a['hosts'].items():
        for setting,r in v['groups'].items():
            lines.append(f"| {titles[host]} | {setting} / {r['architecture']} | 78/78 | {r['faster_or_equal']}/78 | {r['gain_min']:.3f}× | {r['gain_geomean']:.3f}× |")
    losers=[(host,setting,r) for host,v in a['hosts'].items() for setting,g in v['groups'].items() for r in g['slower']]
    if losers:
        lines+=['','以下项目在正式对照中较慢，原始成绩保留：','', '| 机器 / BLAS 组 | 配置与批次 | 本项目（毫秒） | 最快 Faiss（毫秒） | 加速比 |', '|---|---|---:|---:|---:|']
        for host,setting,r in losers:
            lines.append(f"| {titles[host]} / {setting} | {r['label']} | {r['custom_ms']:.3f} | {r['best_faiss_ms']:.3f} | {r['gain']:.3f}× |")
    if 'q1_followup' in a:
        r=a['q1_followup']
        lines+=['',f"针对本机 Haswell 组的 GloVe Q1 结果，另用三次独立进程复查 Q1、K=10/100 的全部六个配置与批次组合，每项 21 次随机交错计时。代码与选择文件不变。复查共 {r['faster_or_equal']}/18 项领先或相同，加速比范围为 {r['gain_min']:.3f}–{r['gain_max']:.3f}×。这些记录单独归档，不替换上表的正式结果。"]
    lines+=['','### 默认 BLAS 下的主要短板配置','',
            '下表取三批查询各自中位耗时的中位数，单位为毫秒。每批的全部原始计时均保留。','',
            '| 机器 | SIFT 配置 | 本项目 | 最快 Faiss | 三批加速比范围 |', '|---|---|---:|---:|---:|']
    for host,v in a['hosts'].items():
        for config,r in v['groups']['default']['key_configs'].items():
            lines.append(f"| {titles[host]} | Q/K={config} | {r['custom_ms']:.2f} | {r['faiss_ms']:.2f} | {r['gain_min']:.3f}–{r['gain_max']:.3f}× |")
    lines+=['','### 按负载汇总','', '| 机器 | BLAS 组 | 负载 | 更快或相同 | 最小–最大加速比 | 几何平均 |', '|---|---|---|---:|---:|---:|']
    for host,v in a['hosts'].items():
        for setting,g in v['groups'].items():
            for dataset,r in g['datasets'].items():
                lines.append(f"| {titles[host]} | {setting} | {dataset} | {r['faster_or_equal']}/{r['cases']} | {r['gain_min']:.3f}–{r['gain_max']:.3f}× | {r['gain_geomean']:.3f}× |")
    lines+=['','SIFTsmall 用于更换数据库后的正确性和回退验证，本轮不对它新增性能结论。', '',
            '## 2. 校准和选择复用','', '| 机器 | 完整 26 项校准 | 26 项全部复用 |', '|---|---:|---:|']
    for host,v in a['hosts'].items():
        lines.append(f"| {titles[host]} | {v['calibration_seconds']:.2f} 秒 | {v['reuse_seconds']:.2f} 秒 |")
    lines+=['','以上为当前调用的内部计时，编译产物与参考答案缓存已有。复用过程包括读取负载、检查索引身份和选择文件；选择文件逐字节保持不变。','',
            '| 配置 | 本机内核 | 服务器内核 |', '|---|---:|---:|']
    for label,mode in a['hosts']['local']['modes'].items():
        lines.append(f"| {label} | {mode} | {a['hosts']['server']['modes'][label]} |")
    lines+=['','300/301 表示每组八条查询，302/303 表示每组十六条查询；每块数据库分别包含 128/256 条向量。原 AVX2 候选继续保留。选择同时检查 CPU 能力、数据布局和配置。','',
            '## 3. 正确性、兼容性和复现材料','',
            '- 本机通过 552 项接口搜索检查，服务器通过 600 项；两台机器各通过 192 项缓存检查、40 项输入拒绝检查和两项所有权检查。',
            '- 新增 AVX-512 能力、缓存身份、内核编号和分块一致性检查；不支持的机器排除新候选，缓存不适用时使用原默认路径。',
            '- SIFTsmall 在本机通过 114 项、服务器通过 150 项候选搜索校验。',
            '- 两台机器各通过七项 Z3 分派规约检查；去掉保护条件的对照模型产生反例。C++ 源码和本轮原生二进制与第四轮相同，沿用对应的原生安全检查。',
            '- 正式查询与校准训练、验证查询互不重叠；两台机器、两组 BLAS 使用相同确认查询。四组对照前均冻结源码和选择文件。','',
            '方法和完整命令见 [ROUND5_METHOD.md](ROUND5_METHOD.md)。原始数据位于 `evidence/round5-local-20261205/` 和 `evidence/round5-server-20261205/`。运行 `python3 experiments/v3/audit_round5.py` 可核对文件哈希、查询划分、七次计时和汇总结果，不需要重跑性能实验。','',
            '## 4. 下一步','',
            '完成集成版的首次准备与持续请求端到端测量，再整理 v3 报告、复现入口和完整提交包。已发布 v2 与原提交目录继续保留，本轮结果先保存在开发分支。','',
            '补充：本轮数字对应记录中的两台机器、单线程、数据和配置。表中搜索耗时包含公开接口的输入检查与输出分配，建索引、自动校准和独立答案计算单列。形式化检查针对明确写出的分派模型，原生实现另由实际正确性测试及第四轮安全检查覆盖。换机后重新校准，再运行同样的 Faiss 对照。','']
    (HERE/'ROUND5_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__=='__main__': main()
