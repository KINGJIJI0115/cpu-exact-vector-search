"""Assemble the v3 research draft from reviewed phase reports and audited totals."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def table_after(text, marker):
    tail=text.split(marker,1)[1];lines=tail.splitlines();start=next(i for i,v in enumerate(lines) if v.startswith('|'))
    out=[]
    for line in lines[start:]:
        if not line.startswith('|'):break
        out.append(line)
    return '\n'.join(out)


def main():
    first=(HERE/'RESULTS.md').read_text(encoding='utf-8')
    fifth=(HERE/'ROUND5_RESULTS.md').read_text(encoding='utf-8')
    sixth=(HERE/'ROUND6_RESULTS.md').read_text(encoding='utf-8')
    audit=json.loads((HERE/'round6-audit.json').read_text());assert audit['status']=='passed'
    text='''# 面向精确向量检索的紧凑索引与低开销跨机器自动校准

作者：赵信喆　学号：51295903131
版本：v3 研究报告整理稿　日期：2026 年 12 月 6 日

## 摘要

本项目研究精确向量检索在 CPU 上的性能优化。输入一个向量库和一批查询，程序返回每条查询距离最近的 K 个向量。前一版本已经实现自研 AVX2 检索和跨机器自动选择，本轮继续处理三个问题：整数数据的重复存储、首次校准时间较长，以及服务器默认 BLAS 条件下的大批量性能差距。

我们先拆分校准开销并测量搜索瓶颈，再实现紧凑整数索引、分阶段候选筛选和自研 AVX-512 候选。SIFT1M 索引载荷从 614.17 MiB 降到 125.89 MiB；独立策略消融中，完整 26 配置校准时间在两台机器上分别减少 59.9% 和 54.6%。集成后，同一程序按机器能力和训练计时选择 AVX2 或 AVX-512。

两台机器各进行默认库和固定 Haswell 两组完整对照，共 312 项配置与查询批次组合，全部通过正确性检查，其中 311 项比最快适用 Faiss 路径更快或相同。我们还把首次校准、加载数据、建索引和连续请求放在同一条计时线上，区分首次使用与选择复用，实际测量准备成本的回收过程。

## 1. 研究意义与任务

图像描述子和词向量检索都需要从大量向量中找到最近的若干条结果。数据库较大时，扫描距离和维护 Top-K 会消耗大量 CPU 时间；程序首次部署还需要读取数据、建立索引并确定适合当前机器的计算方法。因此，除了查询速度，索引内存和首次可用时间也是实际使用中的重要指标。

本项目使用 SIFT1M 的 1,000,000 条 128 维向量和 GloVe25 的 1,183,514 条 25 维词向量。SIFTsmall 的 10,000 条数据库向量用于更换数据库后的回退与正确性检查。研究对象是检索应用中的精确 Top-K 模块，查询会遍历完整数据库。

记 Q 为一次请求中的查询数，K 为每条查询返回的邻居数。例如 Q=128、K=100 表示一批包含 128 条查询，每条返回 100 个结果。本文报告整批请求耗时；吞吐可由 Q 除以批耗时得到。持续请求实验中的 100 批 Q128 共处理 12,800 条查询向量。

## 2. 初测发现了什么

前一版本已经采用流式 Top-K、向量布局优化、自研 AVX2 距离核和自动校准。继续优化前，我们在两台机器重新测量准备与搜索过程，将编译、输入和索引加载、参考答案核对、候选训练、独立验证分别计时。

完整 26 配置的校准分别耗时 390.37 秒和 1683.59 秒，其中候选训练为 324.17 秒和 1344.51 秒，占主要部分。搜索采样显示，SIFT Q128/K100 的距离循环约占本机 67.9%–68.5%、服务器 76.3%–76.5%。这些结果分别指向减少候选重复测量和改进大批量距离计算。

内存方面，SIFT 的值是 0–255 范围内的整数，旧索引同时保存浮点数据、字节布局和整数范数，净载荷为 614.17 MiB。对于明确使用整数输入的搜索，可以只保留需要的字节布局和范数。

默认 Faiss 对照还发现，学校服务器使用 SkylakeX BLAS 时，原来的 AVX2 大批量搜索存在差距。因此，我们保留这个对照，并为支持的 CPU 增加自己的 AVX-512 整数候选。

## 3. 研究方法

### 3.1 数据布局与内存层：紧凑整数索引

紧凑索引保存 128 MB 字节数据和 4 MB 整数范数，总载荷为 132,000,000 字节，即 125.89 MiB。它支持直接传入 uint8 数组，也支持将 float32 输入校验后转换。调用方释放原始输入后，索引不再保留浮点数据库副本。

SIFT1M 和 SIFTsmall 使用这一模式。GloVe25 继续使用通用浮点索引。紧凑模式检查输入范围、整数条件、维度和长度；损坏或不匹配的选择文件回退到有效的字节计算路径。

### 3.2 运行时策略层：按需校准与候选筛选

应用可以只准备实际需要的 Q/K 配置。可用候选较多时，先进行短测，保留接近最快结果的少量候选，再做完整精测；同一 Q 的其他 K 配置借用前一配置的候选集合进行复核。候选不超过三个时，直接精测全部候选，省去重复粗筛。

正式入选仍要求两批训练查询都达到原有 3% 门槛，并在独立验证查询上检查。选择文件绑定机器、CPU 绑定、代码与原生库、数据内容、布局和 Q/K。写入完成后再原子替换旧文件，查询阶段直接读取已保存选择。

### 3.3 指令与计算层：自研整数内积候选

平方欧氏距离可写成查询范数加数据库范数，再减去两倍内积。数据库范数在建索引时保存，查询时复用。SIFT 的整数范围使这条路径能使用精确整数计算。

AVX-512 候选延续自研整数内积实现，提供每组 8 或 16 条查询、数据库块大小 128 或 256 的四种组合。它们只在 CPU 支持 AVX-512F/BW、数据为适用整数布局且 Q≥8 时进入校准集合；原有 AVX2 路径继续保留。程序依据训练测量选择候选，正式搜索执行自研代码。

这三项分别对应数据布局与内存层、运行时选择层、指令与计算层。我们通过独立布局实验、独立校准策略实验和四组组合对照，区分各项改动的贡献。

## 4. 实验设计

本机为 Core Ultra 9 275HX 的 WSL 环境，服务器为 Xeon Gold 6133 的 Linux 环境。所有自研、Faiss 和 BLAS 测量均为单线程，分别绑定逻辑 CPU 0 和 19。服务器使用低优先级任务，未调整其他程序和全机配置。

正式比较包含 SIFT1M 的 19 个 Q/K 配置与 GloVe25 的 7 个配置，每项三批独立查询，共 78 项。校准训练、校准验证和正式确认查询互不重叠。每项做七次随机交错计时，记录公开搜索接口的输入检查、实际搜索和结果分配。

| 负载 | Q | K |
|---|---|---|
| SIFT1M | 1 | 1、10、100 |
| SIFT1M | 2、4 | 10 |
| SIFT1M | 8 | 1、10、100 |
| SIFT1M | 32 | 1、10、100、1000 |
| SIFT1M | 128 | 1、5、10、50、100 |
| SIFT1M | 256 | 10、100 |
| GloVe25 | 1、8、32 | 10、100 |
| GloVe25 | 128 | 10 |

Faiss 固定为 1.15.1，分别测量默认 Flat、强制 direct、强制 BLAS，以及适用 SIFT 整数负载的精确 SQ8 direct。比较时取实测最快的适用路径。默认 BLAS 与固定 Haswell 分进程运行；实际库架构和线程数写入记录。

Faiss 的 BLAS 路径将批量距离计算中的内积交给矩阵运算库，SQ8 direct 则提供字节向量的精确对照。本项目针对已有自研实现改进布局、整数计算和选择过程。我们同时保留这些成熟路径，让性能表反映不同实现处理同一检索任务的实际差别。

端到端测量覆盖 SIFT Q1/K10、Q128/K100、Q256/K100 和 GloVe Q8/K10，每组做三个独立进程。计时从启动应用前开始，包含按需校准、数据读取、建索引和真实请求；结果核对在计时结束后执行。完整方法与原始数据分别见各轮报告和 evidence 目录。

## 5. 实验结果

### 5.1 内存和索引构建

下表为三个独立进程的中位数。构建峰值采用 2 毫秒间隔采样，稳态 RSS 在释放调用方输入后记录。uint8 入口使用提前转换的输入，转换时间另记，本机为 0.386 秒，服务器为 1.568 秒。

#### 本机

{{MEM_LOCAL}}

#### 学校服务器

{{MEM_SERVER}}

紧凑索引净载荷减少约 79.5%，float32 入口构建时间分别从 1.3508 秒降到 0.5687 秒、从 3.3857 秒降到 1.4989 秒。相同内核选择的六配置对照中，搜索速度基本保持，主要收益来自更少的存储和准备工作。

### 5.2 校准成本与组合效果

保持原布局，仅引入快速策略时，完整 26 配置校准在本机从 390.37 秒降到 156.65 秒，在服务器从 1683.59 秒降到 764.24 秒。候选选择变化的项目另在独立查询上做同轮对照，所有答案正确。

第二轮将布局与策略交叉形成四组：A 为原布局和完整候选，B 只改布局，C 只改策略，D 同时改动。在固定六配置中，D 相对 A 的校准准备时间在本机减少 43.4%，在服务器减少 37.9%。三次独立校准后的搜索速度差异分别不超过 2.92% 和 1.27%。

加入少候选规则和 AVX-512 后，最新版完整 26 配置校准为本机 153.31 秒、服务器 707.10 秒；全部选择复用分别为 1.74 秒和 2.68 秒。这组时间使用已有编译产物与参考答案缓存，属于准备流程内部计时。

### 5.3 与 Faiss 的完整搜索比较

加速比为最快适用 Faiss 耗时除以自研耗时，大于 1 表示自研更快。

{{SEARCH}}

正式表中唯一落后项为本机 Haswell 组的 GloVe Q1/K10 第二批：自研 5.238 毫秒，Faiss 4.964 毫秒，加速比 0.948。保持代码和选择不变，另做三次独立进程、覆盖 Q1 的全部六项配置与批次组合的复查，共 18 项领先，加速比为 1.143–1.218。原始正式结果和复查分别保留。

服务器默认 SkylakeX 条件下，SIFT Q128/K100 的三批加速比为 1.061–1.200，Q256/K100 为 1.090–1.107。新增候选补齐了此前默认 BLAS 下的大批量搜索差距。SIFTsmall 用于正确性与回退检查。

### 5.4 从首次使用到完成请求

{{E2E}}

上表单位为秒，取三个独立进程的中位数。首次校准组已有参考答案缓存，但没有内核选择；复用组在新进程加载已保存选择。小批量默认 Faiss 从全部实测路径中取总时间最小者，大批量 100 批对照为 BLAS。完整的 1、10、100 批结果和回收点补测见第六轮报告。

{{E2E_READING}}

![本机小批量端到端耗时](figures/round6-application-local-small.png)

![本机大批量端到端耗时](figures/round6-application-local-large.png)

![服务器小批量端到端耗时](figures/round6-application-server-small.png)

![服务器大批量端到端耗时](figures/round6-application-server-large.png)

首次使用包含实际校准和应用的两次准备过程，因此准备成本需要通过后续请求摊销。保留选择并持续使用索引，可以把更多时间用于实际检索。本轮还按照准备时间差与单批节省估计回收点，并在预设预算内实际补测；估计与实测结果分别保存。

## 6. 正确性、自动化与形式化验证

全部 312 项正式结果通过独立穷举 float64 答案核对。SIFT 整数路径检查精确距离及约定的邻居排序；浮点路径按规定误差核对真实距离与排名。接口回归还覆盖尾部长度、并列距离、非法输入、损坏缓存、机器能力变化及输入释放。

形式化部分沿用原有 Top-K 与整数算术检查，并加入紧凑分派和 AVX-512 分派的 Z3 规约。删除保护条件的变异模型能够产生反例。实际 C++ 实现另保留边界回归和同源程序的 ASan/UBSan 记录。

校准、完整同轮对照、端到端实验、成本回收补测、原始记录审计、图表与报告均有执行脚本。AI 辅助参与方案讨论、代码与验证工具编写、结果核对和文档整理；复现不需要在线 AI 服务。

## 7. 复现材料与交付安排

源码、环境、配置、原始计时、候选选择、中间记录和结果图表按轮次归档。INTEGRATION.md 说明新机器怎样准备与复用选择，ROUND5_METHOD.md 给出完整 78 项对照命令，ROUND6_METHOD.md 给出端到端与回收点实验命令。运行 summarize_round6.py 可直接核对本轮记录并重建结果，无需重新跑性能实验。

根目录新增 reproduce_v3.sh：默认执行环境检查、构建、功能与形式化验证、26 配置校准和默认库下的 78 项 Faiss 对照；加 --both-blas 可增加独立 Haswell 对照，加 --quick 执行短流程功能验收。输出包含逐步日志、内核选择、当前机器的报告和 SUCCESS.json，性能结果单独记录。运行说明见 REPRODUCE_V3.md。

本机在独立源码副本中实际完成新入口的快速模式，耗时 21.12 秒，SIFTsmall 通过 114 项检查，并成功生成 PDF 和结果压缩包。三份原生库重新构建后与第五轮本机性能实验使用的库逐字节相同。快速验收使用空选择检查回退，完整性能数字来自第五轮实测记录。

本稿用于 v3 成果整理。接下来制作包含全部负载的新提交包，独立解压验收后再发布。原 reproduce.sh 继续运行 v2；旧提交目录、标签和发布附件保持原样。交付项目清单见 COURSE_DELIVERY.md。

## 参考材料

1. 本项目 v3 第一至第六轮方法、结果与 evidence 原始记录；共同修订的 PLAN.md。
2. Faiss 官方实现说明：[Implementation notes](https://github.com/facebookresearch/faiss/wiki/Implementation-notes)。
3. Faiss ScalarQuantizer 定义及 ANN-Benchmarks 数据说明；数据来源、转换与再分发说明继续沿用项目 DATA_SOURCES.md 和数据清单。
4. Pennington, J., Socher, R., & Manning, C. (2014). GloVe: Global Vectors for Word Representation. [EMNLP 2014](https://aclanthology.org/D14-1162/)。
5. 课程资料《L8 系统优化的两个案例》与课程项目要求。
6. Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents. [arXiv:2609.00065](https://doi.org/10.48550/arXiv.2609.00065)。用于记录绘图流程的辅助工具来源。

补充：本文结论对应所列机器、单线程、数据与配置。紧凑模式适用于明确的整数域，通用浮点路径另行保留；首次使用实验不清空操作系统页缓存，空参考答案缓存仅在 SIFT Q1/K10 单独测量。PMU 硬件事件在 WSL 不可用、服务器权限受限，瓶颈比例来自软件采样。Z3 验证针对写明的抽象规约，原生正确性与内存行为由实际测试检查。端到端图展示实测点及三次进程范围，不外推未测批数；依赖安装、编译和事后核对属于课程复现流程开销，在交付验收中另行记录。
'''
    replacements={'MEM_LOCAL':table_after(first,'### 本机内存与构建结果'),
                  'MEM_SERVER':table_after(first,'### 服务器内存与构建结果'),
                  'SEARCH':table_after(fifth,'## 1. 完整性能结果'),
                  'E2E':table_after(sixth,'## 2. 完成 100 批请求时的结果')}
    reading=[]
    for host, name in [('local','本机'),('server','服务器')]:
        rows=[r for r in audit['hosts'][host]['application']['comparisons'] if r['requests']==100]
        counts={state:sum(r['own_seconds']<=r['best_default_seconds'] for r in rows if r['state']==state)
                for state in ['warm_answers','reuse']}
        reading.append(f"{name}在完成 100 批请求时，首次校准组有 {counts['warm_answers']}/4 个配置总耗时低于默认 Faiss，复用选择组为 {counts['reuse']}/4。")
        for r in rows:
            if r['state']=='reuse' and r['own_seconds']>r['best_default_seconds']:
                label=r['label'].replace('sift1m_','SIFT ').replace('glove25_','GloVe ').replace('_','/').upper().replace('GLOVE','GloVe')
                reading.append(f"{label} 的复用总时间为 {r['own_seconds']:.3f} 秒，对照为 {r['best_default_seconds']:.3f} 秒；该项即使保留内核选择，当前请求规模下的应用总时间仍更长。")
    replacements['E2E_READING']=''.join(reading)
    for key,value in replacements.items():text=text.replace('{{'+key+'}}',value)
    assert '{{' not in text
    (HERE/'V3_RESEARCH_REPORT.md').write_text(text,encoding='utf-8')
    print(HERE/'V3_RESEARCH_REPORT.md')


if __name__=='__main__':main()
