# 面向 CPU 精确向量检索的跨层优化、紧凑索引与低开销跨机器自动校准（v3）

赵信喆（`51295903131`）｜《软件系统优化》课程项目｜版本：`v3.0-course`（2026年12月6日）

本项目研究常驻内存向量库上的批量精确平方 L2 最近邻检索（Exact kNN Search），在 **SIFT1M**、**GloVe25** 与 **SIFTsmall** 三个真实负载上，完成了从初始瓶颈剖析（v1）、零 `vpsubw` AVX2 整数内积（v2）到**紧凑整数索引、低开销跨机器自动校准与护栏化 AVX-512 内核**（v3）的三轮完整迭代闭环。正式搜索全部执行自研 C++ 内核，Faiss 用于同轮强对照。

## 下载完整复现包与一键运行

请在 [v3.0-course Release](https://github.com/KINGJIJI0115/cpu-exact-vector-search/releases/tag/v3.0-course) 下载 **`cpu-exact-vector-search-v3.0-course-full.zip`**。完整包内已附带 SIFTsmall、SIFT1M、GloVe25 三份原始负载，无需另行下载数据集。GitHub 自动生成的 Source code ZIP 仅含源码快照，不含原始负载。

在支持 AVX2/FMA 的 x86-64 Linux 或 Ubuntu/WSL 中进入完整包解压目录：

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
```

根目录默认运行 **v3 自动校准版**（`reproduce_v2.sh` 保留 v2 入口）。`--quick` 完成原生库构建、接口与缓存回归、6 组 64 项 Z3 形式化验证、SIFTsmall 114 项检查与本机 PDF 生成；默认完整模式离线准备全部负载，在当前机器校准或复用 26 配置并执行 78 项同轮 Faiss 比较（加 `--both-blas` 可增跑独立 Haswell 对照）。

首次安装缺失依赖需要联网与相应权限，数据准备仅读取包内文件；完整运行建议预留数小时、8 GiB 可用内存和 10 GiB 磁盘空间。结果输出至 `results/v3_<timestamp>/`（含日志、选择文件、逐次计时、PDF 报告与 `SUCCESS.json`）。

## 核心实验结果与三代演进

每组覆 26 配置 × 3 批独立查询（78 项），每项 7 次随机交错计时，对比全部适用 Faiss 路径（默认 Flat、强制 direct、强制 BLAS 与 SIFT 精确 SQ8 direct）中最快者：

| 机器与版本 | BLAS 对照环境 | 正确性 | 领先或持平 | 最小加速比 | 几何平均加速比 |
|---|---|---:|---:|---:|---:|
| Core Ultra 9 275HX / WSL（v1 → v2） | 固定 Haswell | 78/78 | 78/78 | 1.115× | 2.086× → 2.488× |
| **Core Ultra 9 275HX / WSL（v3）** | **默认 Prescott** | **78/78** | **78/78** | **1.128×** | **3.329×** |
| **Core Ultra 9 275HX / WSL（v3）** | **固定 Haswell** | **78/78** | **77/78** | **0.948×** | **2.312×** |
| Xeon Gold 6133 / Linux（v1 固定 → v1 校准 → v2） | 固定 Haswell | 78/78 | 57 → 67 → 78/78 | 1.085× | 1.307 → 1.393 → 1.512× |
| **Xeon Gold 6133 / Linux（v3，含 AVX-512）** | **默认 SkylakeX** | **78/78** | **78/78** | **1.061×** | **1.638×** |
| **Xeon Gold 6133 / Linux（v3，含 AVX-512）** | **固定 Haswell** | **78/78** | **78/78** | **1.143×** | **1.712×** |

v3 四组共 **312 项**全部通过正确性检验，**311/312 项**更快或持平（唯一微落后项 `glove25_q1_k10_b1` 0.948× 另作三次独立进程 18/18 复查全部领先 1.143–1.218×，原始与复查记录均完整保留）：

- **索引存储与构建**：SIFT1M 紧凑索引载荷由 614.17 MiB 降至 **125.89 MiB（-79.5%）**，稳态常驻 RSS 由 1,147 MiB 降至 **170.8–172.8 MiB（-85%）**，`uint8` 入口构建仅 **0.164 s / 峰值 292.7 MiB**。
- **校准与复用成本**：独立策略消融使 26 配置校准时间在双机分别缩短 **59.9% 与 54.6%**（最新版 153.31 s / 707.10 s），全部 26 项选择复用仅 **1.74 s / 2.68 s**。
- **真实端到端应用**：168 个独立进程与 36 项回收点补测验证首次使用与选择复用成本；复用选择后完成 100 批请求，本机 **4/4**、服务器 **3/4** 配置端到端总耗时低于默认 Faiss。
- **形式化验证与内存安全**：6 组共 **64 项 Z3 形式化证明**与 4 项变异反例全部通过，原生代码通过 **1,760 + 432 项 ASan/UBSan** 动态内存安全检查。

![v3 双机全部 26 配置双 BLAS 同轮加速比全景](report/figures/v3_all_configs.png)

![本机大批量端到端总耗时](report/figures/round6-application-local-large.png)

## 四个软硬件跨层优化层次

| 优化层次 | 核心方法（v1 → v2 → v3） | 验证方式 |
|---|---|---|
| **L1 算法与数据结构** | 完整排序 O(N log N) → 流式定长最大堆 O(N log K) + 单次下沉 + 字典序全序 | SIFTsmall 9.43× 消融、Z3 有界 Top-K 36 项证明 |
| **L2 数据布局与内存缓存** | 8 路 AoSoA + 无损 `uint8` + 预存整数范数 → v3 **紧凑整数索引（125.89 MiB）** | 净载荷、构建峰值与稳态 RSS 三口径、同内核对照 |
| **L3 指令集与微架构** | AVX2 零 `vpsubw` 整数内积（指令 3,010 → 2,604）→ v3 护栏化 **AVX-512（`mode 300-303`）+ 32B 循环对齐** | 距离循环采样、静态反汇编、双机 312 项 Faiss 对照 |
| **L4 编译与运行时自适应** | 按需校准 + 两阶段粗筛 + 同 Q 跨 K 先验 + 原子选择缓存与多指令集护栏分派 | 独立策略消融、A/B/C/D 组合、Z3 分派规约、端到端成本回收 |

## 核心文档导航

1. [完整课程研究报告（12 页 PDF）](report/51295903131_赵信喆_系统优化课程报告.pdf) 与 [Markdown 源文档](report/51295903131_赵信喆_系统优化课程报告.md)：完整涵盖 v1 → v2 → v3 研究意义、方法、实验结果、相关工作与端到端分析。
2. [快速阅读指引](START_HERE.md) 与 [课程要求对照](COURSE_CHECKLIST.md)。
3. [复现指南](REPRODUCE.md)、[环境与配置](ENVIRONMENT.md) 与 [基准数据来源说明](DATA_SOURCES.md)。
4. [第五轮完整搜索结果](experiments/v3/ROUND5_RESULTS.md) 与 [第六轮端到端结果](experiments/v3/ROUND6_RESULTS.pdf)。
5. [AI 辅助说明](AI_ASSISTANCE_FINAL.md)、[历史版本导航](history/VERSIONS.md) 与 [证据索引](docs/V3_EVIDENCE_INDEX.md)。

源码仓库用户可执行 `python3 tools/import_release_data.py /path/to/cpu-exact-vector-search-v3.0-course-full.zip` 导入完整包中的已校验负载，再运行相同入口。数据来源、文件哈希及学术引用见 `DATA_SOURCES.md`，上述性能结果对应所列机器、单线程及既定配置。
