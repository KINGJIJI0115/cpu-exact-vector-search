# 面向多核 CPU 的精确向量检索并行化与索引加载优化（v4）

赵信喆（51295903131）｜软件系统优化课程项目｜v4.0-course

在已有自研 AVX2/AVX-512 内核上增加可复用索引、原生多核调度和预算校准。真实负载为 SIFT1M、GloVe25 和 SIFTsmall，Faiss 用于同轮对照。

## 完整复现

从 [Release 下载页](https://github.com/KINGJIJI0115/cpu-exact-vector-search/releases) 下载附件 **cpu-exact-vector-search-v4.0-course-full.zip**，三份原始负载均在包内。GitHub 自动生成的 Source code ZIP 不含原始负载。

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --quick
bash reproduce.sh
```

需要 x86-64 Linux/Ubuntu WSL、AVX2/FMA。首次安装缺失软件需要联网，数据准备从包内读取。完整入口在当前机器上校准或复用 26 配置，按可用的 1/4/8 线程组各执行 78 项 Faiss 对照，并生成本机 PDF。用 --cpus 和 --threads 指定资源，--extended 增加应用实验。

## 主要结果

双机 1/4/8 线程共 468 项全部正确，468/468 项不慢于最快适用 Faiss；应用实验含 360 个独立进程。

本轮使用安装库的默认 BLAS 架构：本机 Prescott，服务器 SkylakeX；表中取各项适用 Faiss 路径的最快值。v3 的固定 Haswell 对照保留在历史结果中。

| 机器 | 线程 | 正确性 | 不慢于最快 Faiss | 最小加速比 | 几何平均加速比 |
|---|---:|---:|---:|---:|---:|
| 本机 WSL | 1 | 78/78 | 78/78 | 1.094× | 3.236× |
| 本机 WSL | 4 | 78/78 | 78/78 | 2.931× | 6.138× |
| 本机 WSL | 8 | 78/78 | 78/78 | 2.408× | 6.322× |
| 学校服务器 | 1 | 78/78 | 78/78 | 1.093× | 1.616× |
| 学校服务器 | 4 | 78/78 | 78/78 | 1.578× | 2.926× |
| 学校服务器 | 8 | 78/78 | 78/78 | 1.404× | 3.132× |

![线程扩展](report/figures/v4_scaling.png)

## 优化内容

1. 存储与内存：对齐索引文件、SHA256 校验、普通加载和只读 mmap，校准后直接复用同一个内存索引。
2. CPU 并行与调度：原生线程池、查询/数据库/2D 分片、局部 Top-K 和 K 路合并。
3. 运行时选择：候选软预算、单线程子批先验、独立验证和机器/资源绑定的选择缓存。

![整体结构](report/figures/v4_architecture.png)

## 阅读与复现材料

[课程报告 PDF](report/51295903131_赵信喆_系统优化课程报告.pdf) · [报告源码](report/51295903131_赵信喆_系统优化课程报告.md) · [课程要求对照](COURSE_CHECKLIST.md) · [复现指南](REPRODUCE_V4.md) · [实验方法](experiments/v4/METHOD.md) · [证据索引](docs/V4_EVIDENCE_INDEX.md) · [数据来源](DATA_SOURCES.md) · [AI 辅助](AI_ASSISTANCE_FINAL.md)

v3 代码、记录和执行入口继续保留。当前根目录 reproduce.sh 使用 v4；历史版本用 reproduce_v3.sh、reproduce_v2.sh。源码仓库可通过 tools/import_release_data.py 从完整 Release ZIP 导入同一份数据。

补充：结果按机器、线程和配置分别列出，完整逐项数据包含所有较慢项。新机器会重新选择方案并执行 Faiss 对照；查询时间、索引准备与应用总时间分开报告。
