# v3.0-course：跨层优化、紧凑索引与低开销跨机器自动校准

赵信喆（51295903131）｜《软件系统优化》课程项目。

本版本面向 CPU 精确平方 L2 向量检索，在第一与第二阶段（流式定长最大堆、8 路 AoSoA 无损字节布局、零 `vpsubw` AVX2 整数内积与跨机器自动校准）基础上，进一步引入 **SIFT 紧凑整数索引**、**低开销按需与两阶段跨 K 校准**以及**护栏化自研 AVX-512 整数内积核**。根目录 `reproduce.sh` 默认运行 v3，`reproduce_v2.sh` 保留 v2 入口。

## 下载与运行

请下载 **`cpu-exact-vector-search-v3.0-course-full.zip`**。包内完整包含全部源码、12 页融合三代演进的课程报告、SIFTsmall / SIFT1M / GloVe25 原始负载、六轮实验记录和一键复现脚本，无需另行下载数据集。GitHub 自动生成的 Source code ZIP 仅含源码快照，不含原始负载。

在支持 AVX2/FMA 的 x86-64 Linux 或 Ubuntu/WSL 下解压后执行：

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
```

首次安装缺失依赖需要联网与相应权限，数据准备仅读取包内文件。完整模式在当前机器自动校准或复用 26 配置并完成 78 项同轮 Faiss 对照（加 `--both-blas` 增跑固定 Haswell 对照），自动生成本机 PDF 报告与原始记录。详细说明见 `REPRODUCE.md`。

## 已有核心实验结果

- **紧凑索引内存与构建**：SIFT1M 索引载荷从 614.17 MiB 降至 **125.89 MiB（-79.5%）**，稳态常驻 RSS 从 1,147 MiB 降至 **170.8–172.8 MiB（-85%）**，`uint8` 入口建库仅 0.164 s / 峰值 292.7 MiB。
- **低开销自动校准**：独立策略消融使 26 配置完整校准在本机与服务器分别缩短 **59.9% 与 54.6%**（最新版 153.31 s / 707.10 s），全部 26 项选择复用仅 **1.74 s / 2.68 s**。
- **双机双 BLAS 完整对照**：本机（默认 Prescott / 固定 Haswell）与学校服务器（默认 SkylakeX AVX-512 / 固定 Haswell）四组共 **312 项**全部通过正确性检查，**311/312 项**更快或持平（服务器默认 SkylakeX **78/78，1.638×**；服务器 Haswell **78/78，1.712×**；本机默认 Prescott **78/78，3.329×**；唯一微落后项独立复查 18/18 全部领先 1.143–1.218×）。
- **端到端应用实测**：168 个独立进程与 36 项回收点补测验证首次使用与选择复用成本；复用选择后完成 100 批请求，本机 4/4、服务器 3/4 项端到端总耗时低于默认 Faiss。
- **形式化验证与内存安全**：Z3 4.8.12 完成 6 组共 **64 项形式化证明**（`UNSAT`）与 4 项变异反例证伪（`SAT`），原生程序通过 1,760 + 432 项 ASan/UBSan 动态检查。

报告完整涵盖研究意义、瓶颈测量、四个软硬件优化层次、三代演进、实验设计、相关工作对比与端到端收益。全自动复现、AI 辅助闭环说明及历史版本材料均随包提供。

## 附件清单

| 文件 | 用途 |
|---|---|
| `cpu-exact-vector-search-v3.0-course-full.zip` | 含全部三份原始负载与证据的完整离线复现包 |
| `course-report-v3.pdf` | 12 页完整课程研究报告（融合 v1 → v2 → v3，含 7 张 300 DPI 中文图表） |
| `course-checklist-v3.pdf` | 课程要求与提交材料逐项对照表 |
| `round6-end-to-end-results.pdf` | 首次使用、持续请求与成本回收详细实测记录 |
| `v3-validation.zip` | 独立解压验收日志与输出归档 |
| `SUBMISSION_VERIFIED.json` | 完整包验收状态与 SHA256 记录 |
| `SHA256SUMS.txt` | 全部 Release 附件的 SHA256 校验值 |

以上性能数据对应报告记录的双机、单线程与既定配置，新机器运行将生成本机实测与对照结果。基准数据集来源、文件哈希及学术引用见仓库内 `DATA_SOURCES.md` 与 `DATA_MANIFEST.json`。
