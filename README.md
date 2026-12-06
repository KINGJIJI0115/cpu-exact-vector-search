# 面向精确向量检索的紧凑索引与低开销跨机器自动校准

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
