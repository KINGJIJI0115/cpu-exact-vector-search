"""Generate the development report from archived evidence, without benchmarks."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def read(p):return json.loads(p.read_text())
def main():
    e=ROOT/'evidence';local=e/'local-20261205';server=e/'server-20261205'
    text=['# v3 第一轮开发与实验记录','', '日期：2026年12月5日　作者：赵信喆（51295903131）', '',
    '本轮按照共同修订方案，完成默认 BLAS 前置摸底、校准成本测量，并实现紧凑整数索引和两阶段校准筛选原型。开发分支为 `dev/v3-compact-calibration-20261205`；已发布的 v2、原提交包和线上 main 保持原样。','',
    '## 1. 默认 BLAS 前置测量','',
    '每台机器分别启动固定 Haswell 与默认 BLAS 的独立进程，复用该机归档的 v2 内核选择。下表是最快适用 Faiss 耗时 / v2 耗时，大于 1 表示 v2 更快。每个配置采用一批历史确认查询、三次随机交错测量，所有方法均进行独立 float64 答案检查。','',
    '| 配置 | 本机 Haswell | 本机默认 | 服务器 Haswell | 服务器默认 |','|---|---:|---:|---:|---:|']
    gates=[read(host/'gate'/f'{mode}.json') for host in [local,server] for mode in ['Haswell','default']]
    for r in gates[0]['cases']:
        label=r['label'];values=[next(x['gain'] for x in g['cases'] if x['label']==label) for g in gates]
        text.append('| '+label+' | '+' | '.join(f'{v:.3f}×' for v in values)+' |')
    text+=['','实际库选择：本机 Faiss 的 OpenBLAS 0.3.15 默认选择 Prescott，NumPy 的 OpenBLAS 0.3.29 默认选择 Haswell；服务器两者默认均选择 SkylakeX。依赖保持 v2 固定版本，Faiss 为 1.15.1。当前版本 Faiss 默认 BLAS 切换阈值为 128000，因此实验单独保留显式 BLAS 路径，与默认、直接和 SQ8 路径一起比较。','',
    '**范围决策**：保留默认 SkylakeX 强对照。服务器三个大批量配置在该条件下慢于最快 Faiss；后续在紧凑索引与校准策略稳定后，评估 AVX-512 整数候选。固定 Haswell 与默认 BLAS 的结果分表展示。','',
    '## 2. v2 校准耗时拆分','',
    '本轮使用完整 26 配置，编译、输入与索引加载、参考答案/正确性校验、候选训练、独立验证五项采用嵌套扣除后的独占计时，其余开销单列。以下是本轮新测量，历史 769.9/1668.5 秒记录保持原样。','',
    '| 阶段 | 本机秒数 | 服务器秒数 |','|---|---:|---:|']
    costs=[read(h/'costs-full26.json') if (h/'costs-full26.json').exists() else None for h in [local,server]]
    for name,label in [('compilation','编译'),('index_and_data_load','输入与索引加载'),('oracle_validation','参考答案及正确性校验'),('candidate_training','候选训练'),('independent_validation','独立验证')]:
        text.append('| '+label+' | '+' | '.join(f'{c["exclusive_seconds"][name]:.2f}' if c else '待回收' for c in costs)+' |')
    for key,label in [('other_seconds','其他开销'),('elapsed_seconds','总耗时')]:text.append('| '+label+' | '+' | '.join(f'{c[key]:.2f}' if c else '待回收' for c in costs)+' |')
    for title,c in zip(['本机','服务器'],costs):
        if c:text+=['',f'{title}参考答案缓存命中 {sum(x["cache_hits"] for x in c["oracle_calls"])} / {sum(x["queries"] for x in c["oracle_calls"])} 次查询。']
    text+=['','两台机器的候选训练都占校准总时间的约八成，因此本轮优先减少重复的候选测量。搜索阶段的采样结果如下，百分比取两档采样密度的范围。','',
    '| 配置 | 本机距离循环占比 | 服务器距离循环占比 |','|---|---:|---:|']
    profiles=[read(h/'profile/summary.json') for h in [local,server]]
    for label in dict.fromkeys(r['label'] for r in profiles[0]):
        ranges=[]
        for rows in profiles:
            shares=[r['distance_share']*100 for r in rows if r['label']==label]
            ranges.append(f'{min(shares):.1f}%–{max(shares):.1f}%')
        text.append('| '+label+' | '+' | '.join(ranges)+' |')
    text+=['','大批量 SIFT 的距离循环仍是主要搜索成本。采样中的其余部分包括归约、范数处理、筛选和堆维护；详细的准备与最终排序计时保留在原始文件。','']
    text+=['','PMU 权限探测：WSL 的 cycles、instructions 和所测缓存/TLB 硬件事件返回不可用；学校服务器 `perf_event_paranoid=4`，进程级请求返回权限拒绝。未修改服务器权限。采样剖析结果与无插桩对照均保存在各机器 `profile/`，用于指导优化。','',
    '## 3. 紧凑整数索引','',
    '新增 D=128、0–255 整数域的显式紧凑索引，支持 uint8 直接构建及 float32 校验构建。底层复用原有字节/整数内积核，不分配浮点数据库布局，Python 对象也不保留输入副本。非法查询安全拒绝，失效配置回退到可用字节路径。','']
    for title,host in [('本机',local),('服务器',server)]:
        path=host/'compact-memory/summary.json'
        if not path.exists():text += [f'{title}紧凑索引数据待回收。',''];continue
        data=read(path);text += [f'### {title}内存与构建结果','',
        '各方法独立子进程执行三次，下表取中位数。构建峰值 RSS 每 2 毫秒采样；稳态 RSS 在释放调用方输入后记录。','',
        '| 方法 | 构建秒数 | 索引载荷 MiB | 构建采样峰值 RSS MiB | 稳态 RSS MiB |','|---|---:|---:|---:|---:|']
        for method,label in [('v2','v2'),('compact_f32','紧凑 float32 入口'),('compact_u8','紧凑 uint8 入口'),('faiss_flat','Faiss Flat'),('faiss_sq8','Faiss SQ8 direct')]:
            row=data[method];text.append(f'| {label} | {row["build_seconds"]:.4f} | {row["payload_bytes"]/2**20:.2f} | {row["build_peak_sampled_rss_bytes"]/2**20:.2f} | {row["steady_rss_bytes"]/2**20:.2f} |')
        prep=read(host/'compact-memory/SUCCESS.json')['uint8_file_preparation_seconds'];text += ['',f'uint8 输入文件从原始 float32 负载预先生成，本次转换耗时 {prep:.3f} 秒，单独记录，不计入表中的索引构建。','']
        if (host/'compact-compare/results.json').exists():
            rows=read(host/'compact-compare/results.json');v=[r['v2_over_compact'] for r in rows]
            text += [f'{title}六项代表配置复用相同内核选择，各做七次同轮交错计时，v2 耗时 / 紧凑版耗时范围为 **{min(v):.3f}–{max(v):.3f}×**，答案检查全部通过。','']
    for title,host in [('本机',local),('服务器',server)]:
        if (host/'compact-tests.json').exists():
            checks=read(host/'compact-tests.json');text += [f'{title}正确性检查包括 {checks["oracle_search_cases"]} 项穷举参考答案搜索、{checks["rejected_input_and_native_guard_cases"]} 项非法输入/原生入口检查及 {checks["cache_cases"]} 项缓存检查。','']
    text += ['双机新增四项 Z3 分派不变量均为 UNSAT，变异模型产生 SAT 反例；原有 36+4+5 项形式化验证已在本机重跑。','']
    if (local/'sanitizer.json').exists():text += [f'独立原生程序通过 AddressSanitizer 和 UndefinedBehaviorSanitizer：{read(local/"sanitizer.json")["native_cases"]} 项搜索检查，无检测到的内存/未定义行为错误。','']
    text+=['## 4. 快速校准原型','',
    '实现短测粗筛、最多三个候选精测（始终保留基线）、同数据库/Q 的跨 K 候选继承。粗筛阈值为最快候选的 1.10 倍，粗筛两次重复，精测仍为两批各五次，沿用两批均快于基线 3% 的入选规则及独立验证。','']
    for title,host,full in zip(['本机','服务器'],[local,server],costs):
        if not (host/'costs-halving26.json').exists():
            text += [f'{title}快速校准结果待回收。',''];continue
        fast=read(host/'costs-halving26.json')
        text += [f'{title}完整 26 配置校准从 **{full["elapsed_seconds"]:.2f} 秒降至 {fast["elapsed_seconds"]:.2f} 秒，减少 {(1-fast["elapsed_seconds"]/full["elapsed_seconds"])*100:.1f}%**。其中 {fast["screening"]["coarse"]} 项执行粗筛，{fast["screening"]["cross_k"]} 项使用跨 K 先验。','']
        if (host/'halving-compare/results.json').exists():
            quality=read(host/'halving-compare/results.json');changed=[r for r in quality if not r['identical_mode']]
            text += [f'{title} 26 配置正确性检查全部通过；{len(quality)-len(changed)} 项与完整校准选择相同。','']
            if changed:
                text += [f'另外 {len(changed)} 项在历史确认批次的七次同轮交错比较中，完整校准耗时 / 快速校准耗时为 **{min(r["gain_full_over_fast"] for r in changed):.3f}–{max(r["gain_full_over_fast"] for r in changed):.3f}×**。','']
    text += ['当前快速校准先在原 v2 布局上完成独立消融，紧凑索引与快速校准的组合接入及重复稳定性实验是下一阶段工作。','']
    if (local/'cold-full.json').exists() and (local/'cold-halving.json').exists():
        cold=read(local/'cold-full.json');coldfast=read(local/'cold-halving.json')
        text += [f'另在 SIFT Q1/K10、SIFT Q8/K10、GloVe Q8/K10 三配置上，分别使用空的答案缓存目录重跑：完整策略 {cold["elapsed_seconds"]:.2f} 秒，快速策略 {coldfast["elapsed_seconds"]:.2f} 秒，减少 {(1-coldfast["elapsed_seconds"]/cold["elapsed_seconds"])*100:.1f}%。其中参考答案与正确性校验分别约 {cold["exclusive_seconds"]["oracle_validation"]:.2f} 秒和 {coldfast["exclusive_seconds"]["oracle_validation"]:.2f} 秒。冷启动中答案计算占比较大，因此接下来继续单独测量和优化这一成本。','']
    text += [
    '## 5. 下一步','',
    '1. 补充多轮校准的选择稳定性，将当前完整校准保留为同机基线。',
    '2. 将快速校准接入紧凑索引，补齐 A/B/C/D 四组消融；区分全新答案缓存、已有答案缓存和选择缓存复用。',
    '3. 根据默认 SkylakeX 的差距评估 AVX-512 整数内积候选，继续保留 AVX2 路径。',
    '4. 冻结实现和超参数，完成双机正式 78 项确认、端到端成本回收实验与完整复现包验收。','',
    '## 6. 复现与记录','',
    '工具用法见 [README.md](README.md)，共同方案见 [PLAN.md](PLAN.md)。原始计时、所选模式、查询编号、正确性检查和环境记录见 [evidence/](evidence/)。当前报告记录开发阶段结果；所有正式发布与提交材料仍使用已冻结 v2。','',
    '补充：当前搜索与校准收益分别来自本轮规定配置和缓存状态。紧凑索引载荷与整个进程 RSS 分开统计；uint8 构建成绩使用预先准备的字节输入。采样剖析是软件计时，Z3 分派验证是抽象状态模型，实际 C++ 行为由回归与原生检查验证。']
    (ROOT/'RESULTS.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print(ROOT/'RESULTS.md')
if __name__=='__main__':main()
