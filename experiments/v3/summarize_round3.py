"""Produce a Chinese report from audited full-grid and application evidence."""
import json
import math
import statistics
from pathlib import Path

from summarize_application import summarize, read, sha

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / 'evidence'
NAMES = {'A': 'A 原布局＋完整校准', 'D': 'D 紧凑布局＋快速校准',
         'faiss_flat': 'Faiss 默认 Flat', 'faiss_direct': 'Faiss 直接计算',
         'faiss_blas': 'Faiss BLAS', 'faiss_sq8': 'Faiss SQ8 direct'}
STATES = {'warm_answers': '新校准／已有答案', 'reuse': '复用选择' , 'cold_answers': '新校准／空答案缓存'}
LABELS = {'sift1m_q1_k10': 'SIFT Q1/K10', 'sift1m_q128_k100': 'SIFT Q128/K100', 'glove25_q8_k10': 'GloVe Q8/K10'}


def display_order(row):
    if row['method'] in ['A', 'D']:
        return (['warm_answers', 'reuse', 'cold_answers'].index(row['state']), row['method'])
    return (3 + ['faiss_flat', 'faiss_direct', 'faiss_blas', 'faiss_sq8'].index(row['method']), row['blas'])


def crossover_summary(root):
    plan, final = read(root / 'plan.json'), read(root / 'SUCCESS.json')
    assert final['status'] == 'passed'
    assert plan['source_sha256'] == sha(HERE / 'confirm_crossover.py')
    assert plan['worker_sha256'] == sha(HERE / 'application_worker.py')
    assert plan['summary_source_sha256'] == sha(HERE / 'summarize_application.py')
    rows = []
    for case in plan['cases']:
        if case['skipped_reason']:
            rows.append(dict(label=case['label'], skipped_reason=case['skipped_reason'],
                             reference=case['reference'], estimate=case['estimated_recovery_batches'],
                             per_batch_saving_seconds=case['per_batch_saving_seconds'], extra_ready_seconds=case['extra_ready_seconds']))
            continue
        methods = ['D', case['reference']]
        results = {m: [read(root / case['label'] / f'{m}-{rep}/SUCCESS.json') for rep in range(3)] for m in methods}
        for method in methods:
            for r in results[method]:
                assert r['status'] == 'passed' and all(c['correct'] for c in r['checks'])
                assert r['source_sha256'] == plan['worker_sha256']
                assert [c['requests'] for c in r['checkpoints']] == case['checkpoints']
                assert len(r['raw']) == max(case['checkpoints'])
                assert all(p['num_threads'] == 1 for p in r['threadpools'])
                for c in r['checkpoints']:
                    assert math.isclose(c['total_seconds'], r['ready_seconds'] + c['query_loop_seconds'], abs_tol=1e-6)
        points = []
        for count in case['checkpoints']:
            times = {m: statistics.median(next(c['total_seconds'] for c in r['checkpoints'] if c['requests'] == count) for r in results[m]) for m in methods}
            points.append(dict(requests=count, seconds=times, gain=times[case['reference']] / times['D']))
        rows.append(dict(label=case['label'], reference=case['reference'], estimate=case['estimated_recovery_batches'],
                         points=points, modes=[r['mode'] for r in results['D']], skipped_reason=None))
    assert final['workers'] == 6 * sum(not r['skipped_reason'] for r in rows)
    return rows


def main():
    grid = EVIDENCE / 'round3-server-20261205/round3-grid'
    full, reuse = read(grid / 'full26/SUCCESS.json'), read(grid / 'full26-reuse/SUCCESS.json')
    compare, results = read(grid / 'combined26/SUCCESS.json'), read(grid / 'combined26/results.json')
    assert full['status'] == reuse['status'] == compare['status'] == 'passed'
    assert full['newly_calibrated'] == 26 and full['full_scope'] and full['reused'] == 0
    assert full['source_sha256'] == sha(HERE / 'calibrate_integrated.py')
    assert all(c['cache_hits'] == c['queries'] for c in full['oracle_calls']) and full['build']['reused']
    assert reuse['reused'] == 26 and reuse['newly_calibrated'] == 0 and reuse['oracle_calls'] == []
    assert compare['configs'] == len(results) == 26 and compare['source_sha256'] == sha(HERE / 'compare_combined26.py')
    assert compare['combined_profile_sha256'] == sha(grid / 'full26-profile.json')
    assert compare['original_profile_sha256'] == sha(EVIDENCE / 'server-20261205/cost-profile-full26.json')
    assert all(c['correct'] for r in results for c in r['checks'].values())
    gains = [r['gain'] for r in results]
    flagged = [r['label'] for r in results if r['gain'] < 1 / 1.03]
    assert not flagged
    policy = read(grid / 'full26/policy.json')
    forbidden = set(sum(policy['splits']['train'] + policy['splits']['validation'], []))
    assert all(not set(r['query_indices']) & forbidden for r in results)
    grid_summary = dict(calibration_seconds=full['elapsed_seconds'], reuse_seconds=reuse['elapsed_seconds'],
                        gain_range=[min(gains), max(gains)], slower_than_three_percent=flagged,
                        phases=full['exclusive_seconds'], status='passed')
    lines = ['# v3 第三轮：完整网格与应用端到端结果', '',
             '作者：赵信喆（51295903131）　日期：2026 年 12 月 5 日', '',
             '本轮补齐服务器组合版完整 26 配置，并测量程序从启动到完成真实检索请求的总耗时。自研搜索、紧凑布局与校准算法沿用第二轮实现，本轮新增测量、复核与汇总脚本。原提交目录和已发布 v2 保持原样。', '',
             '## 1. 服务器完整 26 配置', '',
             f"26 配置全部通过校准和独立正确性检查，校准耗时 **{full['elapsed_seconds']:.2f} 秒**；再次执行时 26 项选择全部复用，耗时 **{reuse['elapsed_seconds']:.2f} 秒**。两次均复用编译产物，校准参考答案全部命中缓存。", '',
             f"与第一轮完整校准所得的实际 v2 搜索接口比较，组合版的 26 项加速比为 **{min(gains):.3f}–{max(gains):.3f}×**。没有项目超过预设的 3% 变慢复查线，全部搜索结果正确。", '',
             '| 校准阶段 | 耗时（秒） |', '|---|---:|']
    labels = {'compilation': '构建检查与复用', 'index_and_data_load': '数据读取与索引构建',
              'oracle_validation': '参考答案读取与正确性核对', 'candidate_training': '候选训练测量', 'independent_validation': '独立校准验证'}
    for key, value in full['exclusive_seconds'].items(): lines.append(f'| {labels.get(key, key)} | {value:.2f} |')
    lines += ['', '## 2. 应用实验怎样测', '',
              'A 为原有布局与完整候选策略，D 为紧凑布局与快速校准，二者采用同一准备和搜索接口。每组在独立进程运行三次，表格给出中位数。总耗时从父进程启动子进程前开始，到规定批数搜索结束为止，包括启动、导入、显式准备、读数据、建索引和搜索。', '',
              '每项配置循环使用三个固定的确认查询批次，搜索结果不缓存。SIFT Q128 的 100 批代表 12,800 条查询向量。校准训练、校准验证与这些查询完全分离。依赖和编译产物提前准备，参考答案核对在计时结束后完成。', '',
              '初版统一测量到 100 批；发现大批量直接计算路径每批耗时数秒后，将后续较慢路径限制为 10 批。本机保留此前已完成的 39 个进程记录，一个未完成的慢路径记录为中断后重新测量。服务器直接采用调整后的批数。表中的“—”表示没有进行该批数测量。', '']
    all_hosts = {}
    for host, title in [('local', '本机'), ('server', '学校服务器')]:
        folder = EVIDENCE / f'round3-{host}-20261205'
        app = summarize(folder / 'application')
        cross = crossover_summary(folder / 'crossover')
        all_hosts[host] = dict(application=app, crossover=cross)
        (folder / 'application-summary.json').write_text(json.dumps(app, indent=2) + '\n')
        blas_records = {mode: read(folder / f'application/sift1m_q128_k100/faiss_blas-{mode}-0-reuse/SUCCESS.json') for mode in ['default', 'Haswell']}
        actual = {mode: [p['architecture'] for p in record['threadpools'] if p['prefix'] == 'libopenblas'] for mode, record in blas_records.items()}
        assert all(len(v) == 1 for v in actual.values())
        lines += [f'## 3.{1 if host == "local" else 2} {title}应用结果', '',
                  '单位为秒。A、D 的“新校准”只准备当前这一项配置；“复用选择”直接加载已经验证的选择文件。Faiss 无需本项目的内核校准，表中列出它自身读数据、建索引和搜索的总时间。', '',
                  f"该机器记录的 Faiss 版本为 {blas_records['default']['faiss_version']}；其 OpenBLAS 默认架构为 **{actual['default'][0]}**，固定组为 **{actual['Haswell'][0]}**。两组均为单线程。图中的默认对照按照稳态搜索耗时选择，首次准备成本另行计入。", '',
                  f'![{title}应用总耗时](figures/application-{host}.png)', '']
        for label in dict.fromkeys(r['label'] for r in app['summary']):
            lines += [f'### {LABELS[label]}', '', '| 方法 | 启动状态／BLAS 设置 | 1 批总时间 | 10 批总时间 | 100 批总时间 | 稳态每批（毫秒） |', '|---|---|---:|---:|---:|---:|']
            for row in sorted([r for r in app['summary'] if r['label'] == label], key=display_order):
                state = STATES[row['state']] if row['method'] in ['A', 'D'] else '机器默认' if row['blas'] == 'default' else row['blas']
                vals = [f"{row['total_seconds'][str(n)]:.3f}" if str(n) in row['total_seconds'] else '—' for n in [1, 10, 100]]
                lines.append(f"| {NAMES[row['method']]} | {state} | {' | '.join(vals)} | {row['steady_batch_seconds'] * 1000:.3f} |")
            lines.append('')
        lines += ['### 首次准备的成本回收', '',
                  '先按准备时间差和每批耗时差估计回收点，再针对每个正向回收点，在估计值的 75% 和 125% 附近实际测量三轮。对照取本轮默认运行库下实测搜索最快的 Faiss 路径。', '',
                  '| 配置 | 对照 | 估计批数 | 实测批数 | D 总时间 | Faiss 总时间 | Faiss / D |', '|---|---|---:|---:|---:|---:|---:|']
        for row in cross:
            if row['skipped_reason']:
                reason = '搜索慢于对照，无回收点' if row['per_batch_saving_seconds'] <= 0 else '准备成本已更低' if row['extra_ready_seconds'] <= 0 else '超出本轮补测预算'
                lines.append(f"| {LABELS[row['label']]} | {NAMES[row['reference']]} | {reason} | — | — | — | — |")
            else:
                for point in row['points'][1:]:
                    lines.append(f"| {LABELS[row['label']]} | {NAMES[row['reference']]} | {row['estimate']} | {point['requests']} | {point['seconds']['D']:.3f} | {point['seconds'][row['reference']]:.3f} | {point['gain']:.3f}× |")
        lines += ['', f'![{title}成本回收点补测](figures/crossover-{host}.png)', '',
                  '固定 Haswell BLAS 的回收估计另存于 `application-summary.json`，原始的 1、10、100 批总时间也在上表展示。', '']
    lines += ['## 4. 本轮得到的结论', '',
              'SIFT 的准备成本明显下降。包含当前配置首次校准和 100 批查询时，Q128/K100 在本机从 63.98 秒降到 40.50 秒，在服务器从 233.40 秒降到 159.74 秒。搜索核心沿用原来的自研实现，新增收益主要来自紧凑布局和减少校准测量。', '',
              'GloVe 继续使用浮点布局。本机总耗时基本不变，服务器首次准备加 100 批查询从 7.07 秒变为 7.35 秒；选择缓存复用时均约 3.47 秒。这类配置只有两个候选，后续可以直接进入精测，省掉额外粗筛。', '',
              '启动更快与搜索更快需要分别看。服务器 SIFT Q1/K10 的自研搜索快于 SQ8，但索引准备和首次校准仍有成本；本轮实测到数千批时才收回首次校准开销。服务器 Q128/K100 在选择复用组每批约 697 毫秒，默认 SkylakeX BLAS 约 656 毫秒，当前仍慢约 6.1%；固定 Haswell BLAS 约 837 毫秒，自研路径继续领先。', '',
              '## 5. 复现与后续工作', '',
              '脚本和计时口径见 [APPLICATION_EXPERIMENT.md](APPLICATION_EXPERIMENT.md)。原始数据位于 `evidence/round3-local-20261205/` 与 `evidence/round3-server-20261205/`，包含配置、源码哈希、逐批计时、库线程设置、选择文件、校准日志、独立参考答案与正确性检查。绘图环境、AI 辅助过程与所用技能来源见 [ROUND3_TOOLING.md](ROUND3_TOOLING.md)。', '',
              '下一步先为少候选配置省去粗筛，再评估服务器上的自研 AVX-512 整数候选，集中处理默认 BLAS 下的大批量差距。实现冻结后完成正式双机 78 项确认，更新课程报告和完整提交包。校准进程与应用进程分别建索引的重复成本也已计入，可作为后续统一索引生命周期的优化依据。', '',
              '补充：本轮覆盖两个主数据集的三个代表配置，SIFTsmall 回归沿用第二轮记录。结果对应当前机器、单线程、库版本和所测查询流；新启动进程不等于清空操作系统页缓存。无参考答案的首次使用只在 SIFT Q1/K10 上测量。成本回收估计与实测点分别保存；默认 BLAS 和固定 Haswell 分开报告。正式双机 78 项、课程复现全流程耗时及提交包验收将在实现冻结后进行。', '']
    (HERE / 'ROUND3_RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
    audit = dict(status='passed', server_grid=grid_summary, hosts=all_hosts)
    (HERE / 'round3-audit.json').write_text(json.dumps(audit, indent=2) + '\n')
    print(json.dumps(dict(status='passed', server_grid=grid_summary,
                         workers={h: r['application']['workers'] for h, r in all_hosts.items()}), indent=2))


if __name__ == '__main__':
    main()
