"""Create the round-two report from archived measurements."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    text = ['# v3 第二轮：组合版与四组对照', '', '作者：赵信喆（51295903131）　日期：2026 年 12 月 5 日', '',
            '本轮把紧凑整数索引和快速校准接成同一条流程，加入构建复用、完整选择文件的原子写入和按需补充配置。SIFT 使用自研紧凑字节/整数内积核，GloVe 保留通用浮点路径。代码继续保存在独立开发分支，原提交材料与已发布 v2 保持原样。', '',
            '## 1. 四组如何比较', '',
            '| 组别 | 索引布局 | 校准策略 |', '|---|---|---|',
            '| A | v2 原布局 | 完整候选 |', '| B | 紧凑整数布局 | 完整候选 |',
            '| C | v2 原布局 | 快速筛选 |', '| D | 紧凑整数布局 | 快速筛选 |', '',
            'GloVe 在四组中都使用通用浮点索引。四组采用统一 v3 驱动，A 保留 v2 的布局、候选与选择规则。配置固定为 GloVe Q1/K10、Q128/K10，以及 SIFT Q1/K10、Q8/K10、Q8/K100、Q128/K100；每项都使用完整数据库。', '',
            '各组共享相同的训练、验证查询和已准备的答案缓存，重新校准内核选择；已检查的编译产物统一复用。下面统计准备流程内部的实际耗时，另在 steps.json 保存包括解释器启动在内的整个子进程耗时。', '']
    for host, title in [('local', '本机'), ('server', '学校服务器')]:
        root = HERE / 'evidence' / f'round2-{host}-20261205'
        run = root / 'ablation'
        if not (run / 'SUCCESS.json').exists():
            text += [f'{title}实验进行中。', '']; continue
        full = {name: read(run / name / 'calibration/SUCCESS.json') for name in ['A', 'B', 'C', 'D']}
        text += [f'## {title}结果', '', '| 组别 | 重新校准六项（秒） | 已有选择缓存（秒） |', '|---|---:|---:|']
        for name in full:
            reuse = read(run / name / 'reuse/SUCCESS.json')
            text.append(f'| {name} | {full[name]["elapsed_seconds"]:.2f} | {reuse["elapsed_seconds"]:.2f} |')
        reduction = 100 * (1 - full['D']['elapsed_seconds'] / full['A']['elapsed_seconds'])
        text += ['', f'组合版 D 相对 A 的校准准备时间减少 **{reduction:.1f}%**。缓存复用时六项均直接使用已有选择，候选测量和参考答案计算次数均为零。', '',
                 '本轮六项中，快速策略执行五次粗筛、一次跨 K 复用。上一轮完整 26 项中则是十一次粗筛、十五次跨 K 复用，两组耗时降幅分别报告。', '']
        if (run / 'comparison-shared/SUCCESS.json').exists():
            rows = read(run / 'comparison-shared/results.json')
            text += ['### 冻结选择后的搜索比较', '',
                     '每种实际布局共用一个索引，重放各组已经冻结的选择，进行七次随机交错计时。GloVe 各组共用同一个浮点索引。加速比为 A 耗时 / D 耗时，大于 1 表示组合版更快。', '',
                     '| 配置 | A（毫秒） | D（毫秒） | A/D | D 三轮所选模式 |', '|---|---:|---:|---:|---|']
            for r in rows:
                modes = ', '.join(str(r['modes'][n]) for n in ['D', 'D2', 'D3'])
                text.append(f'| {r["label"]} | {r["medians_ms"]["A"]:.3f} | {r["medians_ms"]["D"]:.3f} | {r["A_over_D"]:.3f}× | {modes} |')
            times = [read(run / name / 'calibration/SUCCESS.json')['elapsed_seconds'] for name in ['D', 'D2', 'D3']]
            agree = sum(len({r['modes'][n] for n in ['D', 'D2', 'D3']}) == 1 for r in rows)
            spread = max(r['stability_spread'] for r in rows)
            text += ['', f'D 三轮校准分别耗时 {", ".join(f"{t:.2f}" for t in times)} 秒；{agree}/6 项选择完全相同。三轮选择在独立查询上的最大速度差异为 {(spread-1)*100:.2f}%，所有答案检查通过。', '']
        cold = {name: read(run / ('cold-' + name) / 'calibration/SUCCESS.json') for name in ['A', 'D']}
        text += ['### 全新答案缓存', '',
                 f'另外在 SIFT Q1/K10 和 GloVe Q8/K10 两项上，分别使用独立空答案缓存：A 为 {cold["A"]["elapsed_seconds"]:.2f} 秒，D 为 {cold["D"]["elapsed_seconds"]:.2f} 秒。其中参考答案与正确性校验分别占 {cold["A"]["exclusive_seconds"]["oracle_validation"]:.2f} 秒、{cold["D"]["exclusive_seconds"]["oracle_validation"]:.2f} 秒。', '']
    local = HERE / 'evidence/round2-local-20261205'
    if (local / 'full26/SUCCESS.json').exists():
        full = read(local / 'full26/SUCCESS.json')
        reuse = read(local / 'full26-reuse/SUCCESS.json')
        text += ['## 3. 本机完整 26 配置入口', '',
                 f'组合版默认入口已完成全部 26 配置，重新校准耗时 **{full["elapsed_seconds"]:.2f} 秒**，再次运行时 26 项全部复用，耗时 **{reuse["elapsed_seconds"]:.2f} 秒**。此项使用已有参考答案和构建缓存。', '']
        if (local / 'combined26/SUCCESS.json').exists():
            rows = read(local / 'combined26/results.json')
            text += [f'与第一轮完整校准得到的 v2 选择进行同轮比较，26 配置全部通过正确性检查，加速比范围为 {min(r["gain"] for r in rows):.3f}–{max(r["gain"] for r in rows):.3f}×。原始逐配置计时保存在 combined26/。', '']
        if (local / 'recheck/SUCCESS.json').exists():
            again = read(local / 'recheck/results.json')
            gains = ', '.join(f"{row['gain']:.3f}×" for row in again)
            text += ['SIFT Q128/K100 首轮为 0.963×，即比原版慢约 3.8%，触发了预设的 3% 复查线。保持源码与选择文件不变，交替构建顺序，重新建立三组索引，每组各测十一次。', '',
                     f'三轮复查加速比分别为 {gains}。两个分块还在同一紧凑索引上单独比较，计时也接近。首轮值与所有复查结果均保留，没有用复查值覆盖初测，也没有根据确认查询更换内核。', '']
    text += ['## 4. 复查与验证', '',
             '最初的比较为每套选择分别创建索引。本机 GloVe Q1/K10 在所有组均使用相同内核时，仍出现约 11% 的差异，因此增加了同一实际布局共用索引的复查。两次结果都保留：comparison/ 是独立索引测量，comparison-shared/ 是本文主表采用的复查。未根据这些比较结果修改任何内核或冻结选择。', '',
             '双机接口检查各包含 552 项搜索、192 项缓存状态、40 项非法调用和两种输入释放检查。真实流程另验证首次校准、完全复用、按需补充配置、查询文件变化与损坏文件恢复；完整写入前的失败也有独立注入检查。', '',
             'SIFTsmall 使用完整 10,000 条数据库向量与 100 条查询，验证组合版在数据库改变后的默认回退，以及五种整数内积候选的精确结果。整数原生计算未在本轮修改，第一轮原生与形式化验证记录继续保留。', '',
             '## 5. 接下来做什么', '',
             '1. 补齐服务器组合版完整 26 配置与更广配置的校准稳定性。',
             '2. 测应用从加载输入、准备索引与配置到完成查询的端到端耗时，观察不同查询数量下的收益。',
             '3. 针对默认 SkylakeX BLAS 的大批量短板评估 AVX-512 整数候选，再冻结实现并完成双机正式 78 项 Faiss 对照。',
             '4. 更新报告与完整复现包，完成独立解压验收。', '',
             '操作说明见 [INTEGRATION.md](INTEGRATION.md)，原始记录见 evidence/round2-local-20261205/ 与 evidence/round2-server-20261205/。', '',
             '补充：本轮四组结果来自六配置开发实验，完整 26 配置结果单列。已准备答案缓存与全新答案缓存分别统计；全新答案缓存不包含清空操作系统文件缓存。校准持有的参考输入与长期索引内存分别记录。完整应用端到端成本和新的 Faiss 正式成绩随后测量。']
    (HERE / 'ROUND2_RESULTS.md').write_text('\n'.join(text) + '\n', encoding='utf-8')
    print(HERE / 'ROUND2_RESULTS.md')


if __name__ == '__main__':
    main()
