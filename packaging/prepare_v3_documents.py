"""Prepare v3 reader-facing documents while preserving the v2 reader package."""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = '51295903131_赵信喆_系统优化课程报告'


def write(name, text):
    p = ROOT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + '\n', encoding='utf-8')


def main():
    history = ROOT / 'history/v2-course'
    if not history.exists():
        history.mkdir(parents=True)
        for name in ['README.md', 'START_HERE.md', 'REPRODUCE.md', 'COURSE_CHECKLIST.md',
                     'ENVIRONMENT.md', 'AI_ASSISTANCE_FINAL.md', 'DATA_SOURCES.md']:
            shutil.copy2(ROOT / name, history / name)
        shutil.copytree(ROOT / 'report', history / 'report')
        shutil.copy2(ROOT / 'reproduce.sh', ROOT / 'reproduce_v2.sh')
    write('reproduce.sh', '''#!/usr/bin/env bash
set -euo pipefail
exec bash "$(dirname "$0")/reproduce_v3.sh" "$@"
''')
    write('README.md', '''# 面向精确向量检索的紧凑索引与低开销跨机器自动校准

赵信喆（51295903131）｜软件系统优化课程项目｜v3.0-course

本项目优化 CPU 上的精确平方 L2 向量检索：输入一批查询，从完整向量库中返回每条查询最近的 K 个结果。我们使用 SIFT 图像描述子和 GloVe 词向量，先测量瓶颈，再改进自研搜索实现，并在两台机器上验证。

v3 在原有流式 Top-K、AVX2 和自动校准基础上，减少整数索引的重复存储、缩短候选训练时间，并增加按机器能力启用的自研 AVX-512 候选。正式搜索执行本项目的内核；Faiss 用于同轮对照。

## 老师下载与复现

请在 [v3.0-course Release](https://github.com/KINGJIJI0115/cpu-exact-vector-search/releases/tag/v3.0-course) 下载 **`cpu-exact-vector-search-v3.0-course-full.zip`**。完整包内已包含 SIFTsmall、SIFT1M、GloVe25 三份原始负载，不需要另外寻找数据集。GitHub 自动生成的 Source code ZIP 是源码快照，不含负载。

在支持 AVX2/FMA 的 x86-64 Linux 或 Ubuntu/WSL 中进入完整包解压目录：

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
```

根目录默认运行 **v3 自动校准版**。快速模式完成构建、接口与缓存回归、六组形式化脚本、SIFTsmall 检查和 PDF 生成；完整模式继续准备全部负载，在当前机器校准或复用 26 个配置，再与 Faiss 做 78 项同轮比较。`--both-blas` 可增加独立 Haswell 对照。

首次安装缺失软件需要联网和相应安装权限，数据准备只读取包内文件。完整运行建议预留数小时、8 GiB 可用内存和 10 GiB 磁盘空间。每次输出保存在 `results/v3_<时间>/`，包括日志、内核选择、逐次计时、报告和 `SUCCESS.json`。

## 主要结果

| 机器 | BLAS 对照环境 | 正确性 | 自研更快或相同 | 最小加速比 | 几何平均加速比 |
|---|---|---:|---:|---:|---:|
| Core Ultra 9 275HX / WSL | 默认 Prescott | 78/78 | 78/78 | 1.128× | 3.329× |
| Core Ultra 9 275HX / WSL | Haswell | 78/78 | 77/78 | 0.948× | 2.312× |
| Xeon Gold 6133 / Linux | 默认 SkylakeX | 78/78 | 78/78 | 1.061× | 1.638× |
| Xeon Gold 6133 / Linux | Haswell | 78/78 | 78/78 | 1.143× | 1.712× |

每组为 26 个 Q/K 配置、每配置三批独立查询，每项七次随机交错计时。加速比为最快适用 Faiss 耗时除以自研耗时。四组共 312 项全部正确、311 项更快；单项落后的原始结果与后续独立复查分别保留。

- **索引载荷**：SIFT1M 从 614.17 MiB 降到 125.89 MiB，减少 79.5%。
- **校准成本**：独立策略消融中，两台机器完整校准耗时分别减少 59.9% 和 54.6%。
- **应用总时间**：新增双机 168 个应用进程和 36 个回收点补测。复用选择后，完成 100 批请求时，本机 4/4 项、服务器 3/4 项比默认 Faiss 更快；首次校准及准备成本单独展示。

![本机大批量端到端耗时](report/figures/round6-application-local-large.png)

## 三个优化层次

| 层次 | 做法 | 验证方式 |
|---|---|---|
| 数据布局与内存 | SIFT 紧凑字节索引，移除浮点数据库副本，预存整数范数 | 索引载荷、构建时间、进程内存及同内核对照 |
| 指令与计算 | 自研 AVX2 整数内积，支持的机器增加四种 AVX-512 分块候选 | 距离循环采样、指令分析、双机完整 Faiss 比较 |
| 运行时策略 | 按需校准、候选筛选、同 Q 跨 K 先验、保存和复用选择 | 独立消融、A/B/C/D 组合、多次校准、应用成本回收 |

## 阅读材料

1. [课程研究报告](report/51295903131_赵信喆_系统优化课程报告.pdf)：研究意义、瓶颈、方法、结果、相关工作与复现。
2. [快速阅读指引](START_HERE.md) 与 [课程要求对照](COURSE_CHECKLIST.md)。
3. [复现指南](REPRODUCE.md)、[环境与配置](ENVIRONMENT.md)、[数据来源与许可记录](DATA_SOURCES.md)。
4. [完整搜索结果](experiments/v3/ROUND5_RESULTS.md) 与 [端到端结果](experiments/v3/ROUND6_RESULTS.pdf)。
5. [AI 辅助说明](AI_ASSISTANCE_FINAL.md)、[历史版本导航](history/VERSIONS.md) 与 [证据索引](docs/V3_EVIDENCE_INDEX.md)。

源码仓库用户可执行 `python3 tools/import_release_data.py /path/to/cpu-exact-vector-search-v3.0-course-full.zip` 导入完整包中的负载，再运行相同入口。原始负载仅放在完整 Release 附件中；数据来源、文件哈希及上游许可状态随包保留。

补充：上述数字对应所列机器、单线程及已测配置。SIFT1M 与 GloVe25 是正式性能主负载，SIFTsmall 用于剖析和换库回归。默认库与 Haswell 分组记录；新机器会保存自己的选择与同轮 Faiss 结果。完整实验方法、首次校准状态及形式化模型范围见报告末尾与证据文件。
''')
    write('START_HERE.md', '''# 课程评审快速指引（v3）

姓名：赵信喆　学号：51295903131　课程：软件系统优化

研究题目：面向精确向量检索的紧凑索引与低开销跨机器自动校准。

## 先阅读

1. [课程报告](report/51295903131_赵信喆_系统优化课程报告.pdf)：完整说明本轮研究。
2. [课程要求对照](COURSE_CHECKLIST.md)：查找源码、环境、原始数据和三个加分项。
3. [复现指南](REPRODUCE.md)：执行条件、完整/快速模式和输出位置。
4. [证据索引](docs/V3_EVIDENCE_INDEX.md)：按图表与结论定位原始记录。

## 下载和执行

请使用 Release 中的 `cpu-exact-vector-search-v3.0-course-full.zip`。包内包含全部三份负载，首次安装软件依赖后即可在本地完成数据准备与复现。

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
```

`reproduce.sh` 默认调用 v3；`reproduce_v2.sh` 保留旧版入口。`--quick` 检查功能及输出链路，默认完整模式测量当前机器的 78 项 Faiss 对照；加 `--both-blas` 再测 Haswell 组。新机器自行校准，归档的历史选择用于核查原实验。

结果在 `results/v3_<时间>/`。先看 `report/reproduction_report.pdf`，再按 `steps.json`、`profile.json`、`default78/summary.csv` 和 `default78/raw.csv` 核对。快速模式的性能状态为 `not_evaluated`；完整模式将执行成功与性能目标分别记录。

源码、报告和各轮证据随包提供。原有 v1/v2 代码与报告也保留，导航见 [history/VERSIONS.md](history/VERSIONS.md)。
''')
    write('REPRODUCE.md', '''# v3 复现指南

默认入口为根目录 `reproduce.sh`，它调用 `reproduce_v3.sh` 和 `reproduce_v3.py`。

## 1. 准备条件

- x86-64 Linux，CPU 暴露 AVX2/FMA；Windows 使用 Ubuntu/WSL。AVX-512F/BW 为可选能力。
- Python 3.10+、GCC、binutils、Z3、ReportLab 和中文字体。脚本按需安装，已有环境直接使用；数值依赖固定在 `baseline/requirements.txt`。
- 建议至少 8 GiB 可用内存和 10 GiB 可用磁盘。完整对照预留数小时，同机性能实验顺序运行。
- 完整包包含全部三份原始负载。首次安装缺失软件需要网络，准备负载不需要联网；复现无需 AI 服务、模型或密钥。

## 2. 一键执行

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
bash reproduce.sh --both-blas
```

`--check-env` 只检查环境，不安装依赖。`--quick` 从原生构建开始，运行接口/缓存/能力分派检查、六组形式化脚本、SIFTsmall 候选与回退检查，再生成 PDF 和记录包；空选择文件只用于检查回退，不训练内核或给出性能结论。

默认完整模式还会准备 SIFT1M、GloVe25，在当前机器校准或复用全部 26 项选择，冻结选择后与默认库下的全部适用 Faiss 路径做 78 项随机交错比较。`--both-blas` 再运行独立 Haswell 组，各组分别保存实际库架构和线程数。

```bash
bash reproduce.sh --cpu 0 --force-calibration --both-blas
bash reproduce.sh --out /absolute/path/to/new-run \
  --profile /absolute/path/to/selection.json --cache /absolute/path/to/answer-cache
```

CPU 编号应在当前进程允许集合内。默认选允许集合中的最小编号，并将自研、Faiss 和 BLAS 都限制为单线程。选择文件默认在 `experiments/v3/runs/reproduction-selection.json`，参考答案缓存默认在 `experiments/v3/runs/.oracle_cache/`。换机、代码或原生库变化时会重新校准；`--force-calibration` 可显式强制校准。

## 3. 输出和状态

每次运行输出到 `results/v3_<UTC时间>/`，或 `--out` 指定的新目录。

| 文件或目录 | 内容 |
|---|---|
| `environment.json`、`build.json` | 硬件、依赖和实际构建身份 |
| `steps.json`、各步骤日志 | 命令、退出码、用时和 BLAS 设置 |
| `full26/`、`profile.json` | 完整模式的校准记录和冻结选择 |
| `default78/`、可选 `Haswell78/` | 逐次计时、正确性、CSV 和分组统计 |
| `report/reproduction_report.pdf` | 当前机器的复现报告 |
| `SUCCESS.json`、`performance.json` | 流程状态与性能目标分别记录 |
| `reproduction_evidence.zip` | 本次运行报告和记录压缩包 |

退出码 0 表示流程和正确性检查完成。完整模式加 `--require-performance-target` 后，若有项目未达到性能目标，仍保留全部数据，最后返回 3；执行错误保存 `FAILED.json` 并返回 1。

## 4. 数据、分步运行和历史结果

原始输入及哈希见 `DATA_MANIFEST.json`。准备后的八个向量/邻居文件可用 `python3 tools/verify_workloads.py --prepared` 核对；该模式在数据准备后使用。独立参考答案缓存由程序从完整数据库计算，首次计算耗时记录在校准步骤中。

手动准备数据时，先完成依赖安装，然后依次执行：

```bash
PYTHONPATH=baseline/.deps python3 baseline/prepare_data.py
PYTHONPATH=baseline/.deps python3 baseline/prepare_sift1m.py
PYTHONPATH=baseline/.deps python3 baseline/prepare_glove.py
python3 tools/verify_workloads.py --prepared
```

单独构建/校准的命令见 `experiments/v3/INTEGRATION.md`，完整搜索比较见 `experiments/v3/ROUND5_METHOD.md`，应用总耗时和回收点实验见 `experiments/v3/ROUND6_METHOD.md`。阶段文档记录当时的开发状态；当前课程入口以本指南为准。

无需重新运行性能实验即可检查归档：

```bash
python3 experiments/v3/audit_round5.py
python3 experiments/v3/summarize_round6.py
python3 experiments/v3/audit_v3_entry.py
```

重建当前课程报告：`python3 packaging/render_report.py`。重建端到端图表需指定可用中文字体：`python3 experiments/v3/plot_round6.py --font /path/to/chinese-font.ttf`；正文使用的图与实验图来自相同数据。

## 5. 源码仓库和完整 Release

源码仓库不重复存放原始负载。可用 `python3 tools/import_release_data.py /path/to/cpu-exact-vector-search-v3.0-course-full.zip` 导入后运行。老师直接解压完整 Release ZIP，即可使用相同根目录命令。`baseline/reproduce.sh` 等早期固定版工具随完整包保留，当前历史 v2 入口为 `reproduce_v2.sh`。

补充：正式搜索时间对应已准备的索引；首次校准、加载、建索引和持续请求总时间由第六轮应用实验分别测量。快速验收不替代完整性能比较；新机器的结果以本次生成的报告为准。完整包的独立解压验收记录与 SHA256 随 Release 附件提供。
''')
    write('COURSE_CHECKLIST.md', '''# 课程要求与 v3 提交材料对照

赵信喆　51295903131

| 课程要求 | 提交内容 |
|---|---|
| 研究意义、方法、实验结果、相关工作对比 | `report/` 目录下的课程研究报告（PDF 及 Markdown）；第五轮搜索与第六轮端到端报告 |
| 真实应用负载、明确指标 | SIFT 图像描述子和 GloVe 词向量的精确 Top-K 检索；批延迟、吞吐、索引/进程内存、准备时间和应用总耗时 |
| 先测瓶颈再优化 | 第一轮距离循环采样与校准成本拆分，第四轮服务器默认 BLAS 差距分析 |
| 至少两个软硬件不同层次 | 紧凑数据布局与内存、自研 AVX2/AVX-512 指令计算、运行时按需校准与选择缓存，三层都有测量 |
| 测量、分析、优化、验证闭环 | 六轮实验：布局/策略消融、A/B/C/D 组合、多轮选择、双机完整对照、首次使用与成本回收 |
| 源代码 | `experiments/v3/`、`autotune_v2/`、`autotune/src/`、`baseline/src/` 及构建/回归/实验脚本 |
| 环境与配置清单 | `ENVIRONMENT.md`、`baseline/requirements.txt`、`autotune_v2/goal_scope.json`，逐轮机器与构建记录 |
| 原始、中间和结果数据 | 完整包 `baseline/data/` 原始负载；各轮 `evidence/` 的训练/验证、查询编号、原始计时、CSV/JSON、答案与图表；可重建答案缓存说明见复现指南 |
| 一键或分步复现 | `reproduce.sh` 默认 v3，支持快速/完整/双 BLAS；`REPRODUCE.md` 提供前置条件、步骤与输出 |
| 加分项：全自动化执行 | 依次完成构建、回归、Z3、负载准备、校准、Faiss 同轮比较、报告和记录压缩包 |
| 加分项：AI 辅助 | `AI_ASSISTANCE_FINAL.md` 和逐轮工具记录，运行不需要在线 AI |
| 加分项：形式化验证 | 六组 Z3 脚本：有界 Top-K、字节平方差、整数内积、紧凑分派、AVX-512 算术/布局、能力与缓存分派；保留变异反例和原生回归 |
| 文件完整性和独立验收 | 包内 `MANIFEST.json`、`verify_bundle.py`、数据哈希；Release 的 `SHA256SUMS.txt`、验收记录和验证附件 |

三个完整负载随 Release ZIP 提供；源码仓库通过导入工具使用同一份数据。SIFT1M 和 GloVe25 为正式性能主负载，SIFTsmall 用于换库与正确性回归。

阅读入口是根目录 `START_HERE.md` 与课程报告。`history/` 和各轮文档保留历史过程，当前默认入口为 v3。

补充：形式化结论针对脚本写明的模型与整数范围，编译后的原生实现另以边界回归和同源安全检查验证。正式性能、后续复查和应用总耗时分别保存。
''')
    write('ENVIRONMENT.md', '''# 环境与配置清单（v3）

| 项目 | 配置 |
|---|---|
| 平台 | x86-64 Linux 或 Ubuntu/WSL；Python 3.10+；CPU 支持 AVX2/FMA |
| 可选指令 | AVX-512F/BW：检测到能力后才开放四种新增候选 |
| 数值依赖 | `baseline/requirements.txt`：Faiss CPU 1.15.1、NumPy 2.2.6、packaging 26.3、threadpoolctl 3.8.0、h5py 3.12.1 |
| 编译与工具 | GCC、binutils；实测 GCC 11.4.0，C++17，具体开关和输入/输出哈希写入构建 JSON |
| 形式化与排版 | 实测 Z3 4.8.12、ReportLab 3.6.8、Matplotlib 3.5.1、Poppler 与中文字体；脚本使用本机已安装工具并记录实际版本 |
| 单线程 | `OPENBLAS_NUM_THREADS=1`、`OMP_NUM_THREADS=1`、`MKL_NUM_THREADS=1`；自研和 Faiss 绑定同一逻辑 CPU |
| BLAS | 默认由当前机器的库选择；`--both-blas` 增加独立 `OPENBLAS_CORETYPE=Haswell` 进程组，实际架构单独记录 |
| 校准 | 两批训练、两批独立验证；训练每批五次，两批均达到 3% 门槛；候选筛选后精测，确认查询不参与选择 |
| 正式比较 | 26 配置 × 3 批查询 = 78 项；每项七次随机交错计时；SIFTsmall 另作回归 |
| 资源 | 建议 8 GiB 可用内存、10 GiB 空闲磁盘，完整流程预留数小时 |

两台实测机器为 Core Ultra 9 275HX（WSL，逻辑 CPU 0）与 Xeon Gold 6133（Linux，逻辑 CPU 19）。第五轮各组 `manifest.json` 保存硬件、内核、线程池、Faiss/BLAS、源码和库身份；第六轮逐进程记录保留实际环境与阶段用时。

软件依赖由脚本按需安装到系统工具和包内独立 `.deps`；首次软件安装需要网络和安装权限。三个负载从随包归档准备。AI 仅参与研发，复现不依赖 AI 服务、密钥或模型。

如果目标机器允许的 CPU 集合不含 0，可使用 `--cpu` 指定其他编号。并行运行其他高负载任务会影响计时，性能实验应顺序执行。已保存选择绑定机器能力、CPU 绑定、代码、原生库、布局与数据；身份变化会重新校准。
''')
    write('AI_ASSISTANCE_FINAL.md', '''# AI 辅助说明

作者：赵信喆　学号：51295903131

作者与 Codex 共同讨论选题、瓶颈和实施顺序。AI 辅助编写自研候选、校准策略、实验与验证脚本，协助执行测量、排查问题、核对原始记录和整理报告。项目保留从普通实现、流式 Top-K、AVX2，到紧凑布局、快速校准与 AVX-512 候选的演进记录。

性能数字来自实际运行的 CSV、JSON 和日志。校准训练、独立验证和正式确认查询分别划分，确认前冻结选择；原有落后项和后续复查分别保留。AI 辅助说明及工具版本详见 `experiments/v3/EVIDENCE.md`、`ROUND3_TOOLING.md` 和 `ROUND6_TOOLING.md`。

复现使用包内代码、完整负载及环境清单中的本地软件，不调用在线 AI 服务，不需要模型权重或 API 密钥。Z3 验证脚本、SMT2/结果与环境说明均随包提供，运行会记录当前求解器版本。
''')
    text = (history / 'DATA_SOURCES.md').read_text(encoding='utf-8').replace('本v2完整课程包', '本 v3 完整课程包')
    text = text.replace('10,000 × 128 图像局部描述子；用于阶段剖析与分层消融', '10,000 × 128 图像局部描述子；用于早期剖析、换库与候选正确性回归')
    write('DATA_SOURCES.md', text)
    write('history/VERSIONS.md', '''# 版本与历史材料

| 版本 | 阅读材料 | 运行入口 |
|---|---|---|
| 当前 v3 | 根目录 README、REPRODUCE 与 `report/` 课程报告；`experiments/v3/` 六轮证据 | 根目录 `bash reproduce.sh`，或显式 `bash reproduce_v3.sh` |
| v2 整数内积与跨机校准 | `history/v2-course/report/` 保存 v2 课程报告与配图；`autotune_v2/` 和 `experiments/v2/` 保留代码与实测 | `bash reproduce_v2.sh` |
| v1 分层优化与早期自动校准 | 既有 `history/`、`autotune/`、`baseline/` 与原结果 | 完整包中 `baseline/reproduce.sh` 等历史工具 |

`history/v2-course/` 的说明文件是上一版本原文，目录与命令按当时项目根目录理解。各轮原始记录保持原值，当前使用方式以根目录文档为准。旧的 Git 标签、Release 和提交目录不受本次准备影响。
''')
    write('docs/V3_EVIDENCE_INDEX.md', '''# v3 结论与证据索引

| 结论或内容 | 报告 | 原始证据 / 重建入口 |
|---|---|---|
| 初测瓶颈、紧凑内存与策略消融 | `experiments/v3/RESULTS.md` | 同目录 `evidence/local-20261205/`、`server-20261205/`，具体路径见 `EVIDENCE.md` |
| A/B/C/D 组合与多轮校准 | `ROUND2_RESULTS.md` | `evidence/round2-local-20261205/`、`round2-server-20261205/` |
| AVX2 组合版应用总时间 | `ROUND3_RESULTS.md` | `evidence/round3-*/`、`summarize_round3.py`（历史源码对应版本见 EVIDENCE） |
| 少候选规则与 AVX-512 原型 | `ROUND4_RESULTS.md` | `evidence/round4-*/` 与 `ROUND4_METHOD.md` |
| 集成版正式 312 项 | `ROUND5_RESULTS.md` | `evidence/round5-*/round5/default78/`、`Haswell78/` 的 raw.csv、summary.csv、manifest.json；`audit_round5.py` |
| 首次/复用及成本回收 | `ROUND6_RESULTS.pdf` | `evidence/round6-*/round6/`、`crossover/`；`summarize_round6.py`，`round6-audit.json` |
| 独立入口研发快速验收 | `REPRODUCE_V3.md` | `evidence/entry-quick-local-20261206/`；`audit_v3_entry.py` |
| 本次完整 ZIP 的独立解压验收 | Release 验收附件 | `v3-validation.zip`、`SUBMISSION_VERIFIED.json`；与研发快速验收分别记录 |

上表中的短文件名相对于 `experiments/v3/`。实验记录包括源码快照、机器与构建身份、数据/查询哈希、训练和确认划分、逐次计时、内核选择、独立答案及状态。参考答案缓存和生成的二进制可由脚本重建，原始输入负载完整随 Release ZIP 提供。

三种状态区分：已有参考答案但没有选择的首次校准、读取已有选择的新进程、独立空答案缓存。参考答案仅用于事后正确性核对，搜索过程每次都重新计算。

当前阶段的脚本可以核对第五、六轮归档。更早轮次的脚本对应当时源代码身份，必要时按 EVIDENCE.md 记录的 Git 提交检出历史版本；原始 CSV/JSON 不依赖检出即可阅读。
''')
    # Final course report uses the reviewed scientific text, with current delivery instructions.
    report = (ROOT / 'experiments/v3/V3_RESEARCH_REPORT.md').read_text(encoding='utf-8')
    report = report.replace('版本：v3 研究报告整理稿', '版本：v3.0-course 课程报告')
    a = report.index('## 7. 复现材料与交付安排')
    b = report.index('## 参考材料', a)
    report = report[:a] + '''## 7. 复现材料

完整提交包包含源码、三个原始负载、环境与配置、各轮原始计时、中间记录、最终图表及复现脚本。根目录 START_HERE.md 提供阅读顺序，COURSE_CHECKLIST.md 对照课程要求，REPRODUCE.md 说明运行步骤，docs/V3_EVIDENCE_INDEX.md 将结论对应到原始记录。

在完整包根目录运行 bash reproduce.sh，程序会检查环境、构建原生库、执行功能与形式化检查，准备负载并在当前机器校准 26 个配置，保存选择后与默认库下的 Faiss 进行 78 项同轮比较。加 --both-blas 可增加独立 Haswell 对照，加 --quick 只执行短流程功能验收。每次运行生成当前机器的 PDF、逐步日志、选择文件、原始计时和 SUCCESS.json，性能目标单独记录。

研发阶段已经在独立源码副本中实际跑通 v3 快速入口，SIFTsmall 通过 114 项检查，重新编译的三份库与第五轮本机性能库逐字节相同。完整 Release ZIP 另有独立解压验收记录和 SHA256 清单，随发布附件提供。老师下载完整 ZIP 后直接使用包内负载；首次安装缺失软件依赖需要网络，数据准备不需要另行下载。

当前默认入口运行 v3，reproduce_v2.sh 保留 v2。旧版报告及配图保存在 history/v2-course/report/，各轮实验原始结果继续保留。报告中的数字来自归档记录；文档排版和打包不改动搜索与校准实现。

''' + report[b:]
    write('report/' + REPORT + '.md', report)
    for name in ['local-small','local-large','server-small','server-large']:
        shutil.copy2(ROOT / f'experiments/v3/figures/round6-application-{name}.png', ROOT / f'report/figures/round6-application-{name}.png')
    print('Prepared v3 reader documents, final report source, and preserved v2 reader package')


if __name__ == '__main__':
    main()
