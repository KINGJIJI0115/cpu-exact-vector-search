# 面向多核 CPU 的精确向量检索跨层优化与并行加速（v4）

赵信喆（51295903131）｜《软件系统优化》课程项目｜**`v4.0-course`**（整合 v1–v4 四轮跨层演进）

本项目面向真实百万级向量库（SIFT1M、GloVe25 及 SIFTsmall）上的批量精确平方 L2 最近邻检索（Exact kNN），构建了覆盖**算法与有序合并、紧凑布局与对齐持久化、AVX2/AVX-512 微架构、原生多核 2D 调度、运行时预算自适应**的五层软硬件协同优化体系。全部正式检索与并行调度均由自研 C++/Python 代码完成，不调用 Faiss 或 BLAS；工业级 Faiss 1.15.1 仅用于同资源、同准备状态的严格横向对照。

## 核心成果速览

- **468/468 双机多核全面领先或持平**：双机（个人电脑 WSL Core Ultra 9 275HX / 学校原生 Linux 服务器 Xeon Gold 6133）× 1/4/8 线程共 **468 项**默认 BLAS 正式对照全部通过正确性检查，**468/468 项**不慢于本项最快适用 Faiss 路径（本机 8 核几何平均 **6.322×**；服务器默认 SkylakeX AVX-512 强基准下 8 核几何平均 **3.132×**；大批量 SIFT Q128/K100 8 核扩展效率 **83.7%–85.5%**）。
- **紧凑索引持久化 + 只读 `mmap` 压缩启动瓶颈**：SIFT1M 紧凑索引净载荷仅 **125.89 MiB**（较早期双布局 -79.5%），4096B/64B 对齐文件支持普通复制与零拷贝 `mmap` 并整合校准与服务同进程生命周期；360 个独立进程应用实测中，全部 16 组 100 批对照均领先 Faiss 预建索引加载（本机 4 核 **3.117×–7.354×**，服务器 4 核 **2.192×–3.890×**），服务器 SIFT Q1/K10 单线程总耗时较同轮 v3 缩短 **49.6%**（3.090 s → 1.557 s）。
- **软预算 + 单核 `Q_sub` 先验低开销校准**：完整 26 配置校准总耗时较 v3（153.31 s / 707.10 s）进一步降至 **58.11–25.63 s（本机）** 与 **223.01–169.03 s（服务器）**，同轮四配置对比缩短 **3.11× / 3.58×**。
- **全链路形式化与并发安全保障**：累计 **9 组共 73 项 Z3 形式化证明（`UNSAT`）+ 7 项变异反例（`SAT`）**（涵盖 Top-K、整数算术、紧凑分派、AVX-512 通道、文件头偏移、2D 切分覆盖与 K 路有序合并），双机通过 **ASan/UBSan + TSan** 与完整包独立解压验收。

## 完整复现（推荐下载 Release 完整包）

从 [Release 下载页](https://github.com/KINGJIJI0115/cpu-exact-vector-search/releases/tag/v4.0-course) 下载附件 **`cpu-exact-vector-search-v4.0-course-full.zip`**，包内已附带 SIFTsmall、SIFT1M 与 GloVe25 三份完整原始负载及 SHA256 清单，无需另行下载数据集。GitHub 自动生成的 Source code ZIP 不含原始负载。

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --quick
bash reproduce.sh
```

运行环境要求：x86-64 Linux 或 Ubuntu WSL2、AVX2/FMA、Python 3.10+。首次安装缺失软件需要联网，数据准备直接读取包内归档。完整入口在当前机器校准或复用 26 配置，按可用 1/4/8 线程档位各执行 78 项同资源 Faiss 对照并生成本机 PDF；可用 `--cpus`、`--threads` 指定核心与线程，用 `--extended` 增跑应用总时间实验。

## v4 双机 1/4/8 线程 468 项正式对照

本轮使用安装库的默认 BLAS 架构：本机 `Prescott`，学校服务器 `SkylakeX`（AVX-512）；每项均以该配置下耗时最短的适用 Faiss 路径（默认 / direct / BLAS / SIFT 精确 SQ8 direct）为对照。v3 固定 Haswell 四组 312 项历史证据继续保留于归档中。

| 机器 | 线程 | 正确性 | 不慢于最快 Faiss | 最小加速比 | 几何平均加速比 |
|---|---:|---:|---:|---:|---:|
| 本机 WSL | 1 | 78/78 | 78/78 | 1.094× | 3.236× |
| 本机 WSL | 4 | 78/78 | 78/78 | 2.931× | 6.138× |
| 本机 WSL | 8 | 78/78 | 78/78 | 2.408× | 6.322× |
| 学校服务器 | 1 | 78/78 | 78/78 | 1.093× | 1.616× |
| 学校服务器 | 4 | 78/78 | 78/78 | 1.578× | 2.926× |
| 学校服务器 | 8 | 78/78 | 78/78 | 1.404× | 3.132× |

![v4 双机 SIFT1M 与 GloVe25 线程扩展曲线](report/figures/v4_scaling.png)

## v1 → v2 → v3 → v4 五层软硬件跨层优化演进

| 迭代版本 | 核心优化层次与关键突破 | 代表实测结果 |
|---|---|---|
| **v1** | 瓶颈转移剖析 + 流式定长最大堆 + 8 路 AoSoA 无损字节 + 跨机校准 | SIFTsmall 消融 **9.43×**；本机 Haswell 78/78（2.086×），服务器 67/78（1.393×） |
| **v2** | 预存整数范数 + AVX2 零 `vpsubw` 整数内积（512 → 0）+ L1D 分块自适应 | 固定 Haswell 双机 **78/78** 全胜（本机 **2.488×**，服务器 **1.512×**） |
| **v3** | SIFT 紧凑索引（-79.5% 载荷 / -85% RSS）+ 两阶段跨 K 校准 + 32B 对齐 AVX-512 | 双机双 BLAS **311/312** 领先或持平（服务器默认 SkylakeX 78/78，**1.638×**） |
| **v4（本版）** | 4096B/64B 对齐持久化与只读 `mmap` + 原生线程池 2D 划分 + 6 s 软预算校准 | 双机 1/4/8 核 **468/468** 全胜（8 核 **6.322× / 3.132×**）；服务器短任务 100 批总时 **-49.6%** |

![v1 至 v4 五层软硬件跨层优化演进体系与 v4 执行流](report/figures/v4_architecture.png)

## 阅读与复现导航

- **核心报告与清单**：[14 页完整课程报告 PDF（整合 v1–v4）](report/51295903131_赵信喆_系统优化课程报告.pdf) · [报告 Markdown 源码](report/51295903131_赵信喆_系统优化课程报告.md) · [课程评审快速指引](START_HERE.md) · [课程要求逐项对照](COURSE_CHECKLIST.md)
- **复现与技术文档**：[v4 复现指南](REPRODUCE_V4.md) · [实验方法](experiments/v4/METHOD.md) · [实现说明](experiments/v4/IMPLEMENTATION.md) · [形式化验证说明](experiments/v4/FORMAL.md) · [v4 证据索引](docs/V4_EVIDENCE_INDEX.md)
- **环境、数据与透明声明**：[环境清单](ENVIRONMENT.md) · [基准数据来源](DATA_SOURCES.md) · [AI 辅助闭环说明](AI_ASSISTANCE_FINAL.md) · [版本历史说明](history/VERSIONS.md)

当前根目录 `reproduce.sh` 默认调用 v4；历史版本 `reproduce_v3.sh`、`reproduce_v2.sh` 以及 `history/` 归档完整保留。源码仓库亦可通过 `tools/import_release_data.py` 从完整 Release ZIP 导入原始负载。

补充：所有性能结果均按机器、线程与配置分别列出，逐项原始记录完整存档于 `experiments/v4/summary/search_all_468.csv` 与 `results.json`。新机器运行将自动重新测选方案并执行同轮 Faiss 对照；搜索延迟、索引准备与应用总时间分开报告。
