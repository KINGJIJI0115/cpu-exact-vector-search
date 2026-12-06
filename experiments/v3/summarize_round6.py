"""Rebuild round-six audit and report from preserved raw data, without benchmarking."""
import json
from pathlib import Path
from summarize_round6_e2e import summarize, read, sha
from audit_round6_crossover import summarize_crossover

HERE=Path(__file__).resolve().parent
LABELS={'sift1m_q1_k10':'SIFT Q1/K10','glove25_q8_k10':'GloVe Q8/K10',
        'sift1m_q128_k100':'SIFT Q128/K100','sift1m_q256_k100':'SIFT Q256/K100'}
NAMES={'faiss_flat':'Faiss 默认 Flat','faiss_direct':'Faiss direct','faiss_blas':'Faiss BLAS','faiss_sq8':'Faiss SQ8 direct'}
STATES={'warm_answers':'首次校准（已有答案）','reuse':'复用选择','cold_answers':'首次校准（空答案缓存）'}


def main():
    hosts={}
    for host in ['local','server']:
        folder=HERE/'evidence'/f'round6-{host}-20261206'
        export=read(folder/'export.json')
        for p,value in export['files'].items():assert sha(folder/p)==value,p
        prior=HERE/'evidence'/f'round5-{host}-20261205'/'round5'
        plan=read(folder/'round6/plan.json')
        assert plan['prior_manifest_sha256']==sha(prior/'default78/manifest.json')
        assert plan['prior_profile_sha256']==sha(prior/'profile.json')
        prior_manifest=read(prior/'default78/manifest.json')
        assert all(plan['source_sha256'][p]==v for p,v in prior_manifest['source_sha256'].items())
        for key,name in [('adaptive','adaptive.py'),('oracle','oracle_cache.py'),('scope','goal_scope.json')]:
            assert sha(folder/'source/autotune_v2'/name)==prior_manifest['external_sha256'][key]
        assert plan['build']['manifest']['products']['autotune_v2/build/libautotune.so']==prior_manifest['external_sha256']['legacy_library']
        app=summarize(folder/'round6');cross=summarize_crossover(folder/'crossover',folder/'round6')
        smoke=read(folder/'smoke/SUCCESS.json');assert smoke['status']=='passed' and smoke['workers']==6
        hosts[host]=dict(application=app,crossover=cross,archive_files=len(export['files']),smoke_workers=6)
    audit=dict(status='passed',hosts=hosts,script_sha256=sha(__file__))
    (HERE/'round6-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    lines=['# v3 第六轮：首次使用与持续查询的完整耗时','',
        '作者：赵信喆（51295903131）　日期：2026 年 12 月 6 日','',
        '本轮把最新版放进实际应用流程，测量从启动到完成查询的全部时间。核心代码沿用第五轮已经验证的版本：本机使用 AVX2，学校服务器的大批量 SIFT 使用 AVX-512，实际选择仍由当前配置的校准决定。','',
        '## 1. 本轮回答的问题','',
        '第五轮已经比较了索引准备完成后的搜索速度。本轮进一步回答两个问题：第一次使用的校准成本有多大；持续查询多少批后，较快的搜索能够收回这笔成本。','',
        '两台机器各完成 84 个应用进程，每项重复三次。另有各六个短流程检查，以及按预设预算执行的回收点补测。所有搜索在同一条指定 CPU 上单线程运行，服务器使用低优先级，不调整其他程序或系统设置。','',
        '总时间从父进程启动应用前开始，包含解释器启动、导入、按需校准、读取数据、建立索引、释放输入和实际查询。三批确认查询轮流提交，每次调用都重新搜索。校准只使用原先划分的训练与验证查询，确认查询不参与选择。','',
        '“首次校准（已有答案）”有独立参考答案缓存，但没有内核选择；“复用选择”在新进程读取刚保存的选择。SIFT Q1/K10 还单独测量空参考答案缓存。“已有答案”用于检验正确性，不缓存检索输出。','',
        '依赖和编译产物提前准备；正确性核对在应用计时结束后执行。当前准备命令和应用各自读取数据、建立索引，这两次实际开销都计入首次使用总时间。','',
        '## 2. 完成 100 批请求时的结果','',
        '下表单位为秒，数值取三个独立进程的中位数。Faiss 对照在同批数实测的默认库路径中取总耗时最小者。小批量测了全部路径；大批量的 Flat、direct、SQ8 测到 10 批，100 批对照为 BLAS。固定 Haswell 组另列。','',
        '| 机器 | 配置 | 首次校准＋100 批 | 复用选择＋100 批 | 默认 Faiss | Haswell BLAS |',
        '|---|---|---:|---:|---:|---:|']
    for host,content in hosts.items():
        title='本机' if host=='local' else '服务器';comp=content['application']['comparisons']
        for label,name in LABELS.items():
            warm=next(r for r in comp if r['label']==label and r['state']=='warm_answers' and r['requests']==100)
            reuse=next(r for r in comp if r['label']==label and r['state']=='reuse' and r['requests']==100)
            lines.append(f"| {title} | {name} | {warm['own_seconds']:.3f} | {reuse['own_seconds']:.3f} | {warm['best_default_seconds']:.3f} | {warm['haswell_seconds']:.3f} |")
    lines+=['','首次使用与复用选择应分别看。只有少量请求时，准备时间占比更高；持续运行时，每批搜索节省的时间逐渐累积。','']
    for host, content in hosts.items():
        rows=[r for r in content['application']['comparisons'] if r['requests']==100]
        counts={state:sum(r['own_seconds']<=r['best_default_seconds'] for r in rows if r['state']==state)
                for state in ['warm_answers','reuse']}
        name='本机' if host=='local' else '服务器'
        lines.append(f"{name}首次校准组有 {counts['warm_answers']}/4 项总耗时更低，复用组为 {counts['reuse']}/4。")
        for r in rows:
            if r['state']=='reuse' and r['own_seconds']>r['best_default_seconds']:
                lines.append(f"其中 {LABELS[r['label']]} 的复用总时间为 {r['own_seconds']:.3f} 秒，默认最快对照为 {r['best_default_seconds']:.3f} 秒。")
        lines.append('')
    lines += ['下一节保留各路径和三个请求规模的完整结果。','']
    for host,content in hosts.items():
        title='本机' if host=='local' else '学校服务器';app=content['application']
        root=HERE/'evidence'/f'round6-{host}-20261206'/'round6'
        record=read(root/'sift1m_q128_k100/faiss_blas-default-0-reuse/SUCCESS.json')
        actual=[p.get('architecture') for p in record['threadpools'] if p.get('prefix')=='libopenblas']
        lines += [f'## 3.{1 if host=="local" else 2}. {title}完整结果','',
            f"Faiss 版本为 {record['faiss_version']}，默认 OpenBLAS 架构记录为 {'/'.join(actual)}。三次进程的原始值、所选内核、常驻内存、峰值内存和分阶段计时均保留。",'',
            f'![{title}小批量端到端测量](figures/round6-application-{host}-small.png)','',
            f'![{title}大批量端到端测量](figures/round6-application-{host}-large.png)','',
            '图中 Faiss 默认库曲线选用本轮稳态搜索最快的默认路径，图题标明具体方法。点表示实测中位数，误差线为三次进程的最小值至最大值。','']
        for label,name in LABELS.items():
            lines += [f'#### {name}','','| 方法与状态 | 1 批总时间 | 10 批总时间 | 100 批总时间 | 稳态每批（毫秒） |','|---|---:|---:|---:|---:|']
            for row in [r for r in app['summary'] if r['label']==label]:
                name2='自研／'+STATES[row['state']] if row['method']=='D' else NAMES[row['method']]+'／'+row['blas']
                vals=[f"{row['total_seconds'][str(n)]:.3f}" if str(n) in row['total_seconds'] else '—' for n in [1,10,100]]
                lines.append(f"| {name2} | {' | '.join(vals)} | {1000*row['steady_batch_seconds']:.3f} |")
            lines.append('')
        lines += ['### 首次校准的成本回收','','用准备时间差除以每批搜索节省的时间，得到回收批数的估计。对默认 Faiss 的正向估计，按照事先设定的预算，在估计值的 0.75 倍和 1.25 倍附近各测三次独立进程。每次自研进程都重新校准当前配置，校准也计入总时间。','',
            '| 配置 | 默认对照 | 估计批数 | 实测批数 | 自研总时间 | Faiss 总时间 | Faiss / 自研 |',
            '|---|---|---:|---:|---:|---:|---:|']
        for case in content['crossover']['cases']:
            if case['skipped_reason']:
                reason='稳态搜索未节省时间' if case['per_batch_saving_seconds']<=0 else '准备成本已更低' if case['extra_ready_seconds']<=0 else '超过补测预算'
                estimate=case['estimated_recovery_batches']
                lines.append(f"| {LABELS[case['label']]} | {NAMES[case['reference']]} | {estimate if estimate is not None else '—'} | {reason} | — | — | — |")
            else:
                for p in case['points'][1:]:
                    lines.append(f"| {LABELS[case['label']]} | {NAMES[case['reference']]} | {case['estimated_recovery_batches']} | {p['requests']} | {p['seconds']['D']:.3f} | {p['seconds'][case['reference']]:.3f} | {p['gain']:.3f}× |")
        lines += ['', '补测上点最多 5000 批，且按当前速度估算的参考方法查询耗时不超过 120 秒。超出预算的项保留估计；固定 Haswell 与选择复用状态的估计另存于审计 JSON。实际两点之间的精确交叉位置不作插值结论。','']
    lines+=['## 4. 对交付方式的影响','',
        '自动校准适合在应用准备阶段显式执行，选择文件保存后继续复用。课程复现时先校准，再运行冻结选择与 Faiss 的完整比较，同时分别输出准备时间和搜索时间。这样既能检查新机器选择了什么内核，也能看清实际收益来自哪里。','',
        '本轮增加端到端驱动、原始记录审计、成本回收补测和图表。距离计算、Top-K、索引、候选策略与第五轮保持相同，原有正式 312 项成绩继续保留。第四轮和第五轮的正确性、原生安全与形式化检查仍对应同一份核心实现。','',
        '已新增独立课程入口 reproduce_v3.sh，本机快速验收通过，运行说明见 REPRODUCE_V3.md。下一阶段制作包含全部负载的新提交包，执行独立解压验收。当前已发布 v2 和原提交材料保持原样。','',
        '## 5. 复现与数据','',
        '执行方法见 ROUND6_METHOD.md。原始记录位于 evidence/round6-local-20261206/ 与 evidence/round6-server-20261206/。每个目录保存源码快照、构建身份、查询编号、独立答案、逐批计时、校准日志、选择文件、环境及文件哈希。','',
        '不重跑实验即可核对数据并重建本报告：','',
        '- 核对记录并生成结果：`python3 experiments/v3/summarize_round6.py`。',
        '- 重建图表：`python3 experiments/v3/plot_round6.py --font /path/to/chinese-font.ttf`。','',
        'AI 辅助用于实验驱动、核对和文档整理；实验运行无需在线 AI。绘图与排版工具、版本及技能来源见 ROUND6_TOOLING.md。','',
        '补充：结果对应本轮两台机器、单线程和四个代表配置。这里的首次使用不清空操作系统页缓存，空参考答案缓存只在 SIFT Q1/K10 测量。稳定阶段使用第 11–100 批的平均搜索时间；只测到 10 批的慢路径使用第 4–10 批。回收估计和实测点分别保存，未测批数不生成数据。应用总时间不包含安装、编译、事后答案核对和报告生成，课程完整复现耗时会在交付验收时另行记录。','']
    (HERE/'ROUND6_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps(dict(status='passed',application_workers=sum(v['application']['workers'] for v in hosts.values()),crossover_workers=sum(v['crossover']['workers'] for v in hosts.values())),indent=2))


if __name__=='__main__':main()
