# v4 实验与材料索引

赵信喆　51295903131

本版从 `v3.0-course` 的自研实现继续开发。下列路径相对于项目根目录；`<host>` 为 `local` 或 `server`。主要结果由 `experiments/v4/summarize.py` 核对原始记录后生成，报告与图表由 `experiments/v4/report_v4.py` 生成。

| 要回答的问题 | 已保存的材料 | 如何核对 |
|---|---|---|
| 开发依据和实施范围 | `experiments/v4/PLAN.md`、`METHOD.md`、`IMPLEMENTATION.md` | 用户修订的方案原文、实际协议与阶段状态分开保存 |
| 原版准备成本在哪里 | `experiments/v4/evidence/<host>/e0-<host>/` | 读取、构建、保存和加载的阶段计时；初始搜索线程控制问题另有说明 |
| 哪种并行方式适合配置 | `pilot-fixed-<host>-t1/t2/t4/t8/` | 九个开发配置、所有适用方案的三次原值；只用于开发分析 |
| 对照双方是否使用相同资源 | `thread-audit-*`、正式 `manifest.json` 和逐项记录 | CPU 集合、OpenMP/BLAS 配置、独立线程活动核验 |
| 首次选择花多少时间 | `cal-<host>-t1/t4/t8/`、`calibration-comparison-<host>/` | 完整 26 配置校准，以及四个代表配置与 v3 的三个新进程对照 |
| 新版搜索有多快 | `final-<host>-t1/t4/t8/` | 每组 26 配置 × 3 批，七次交错计时；冻结的源文件/选择与正确性记录 |
| 单线程个别变化如何复查 | `single-thread-recheck-server.json` | Q8/K1、K10 与 K100 对照；开发查询、九次交错调用，比较 v3、新版内存构建与映射；不修改冻结选择 |
| 并行开销在哪里 | `decompose-<host>-t4.json`、`decompose-<host>-t8.json` | 局部扫描与 Top-K、最终合并、调用余量；并行扫描时间不相加 |
| 准备优化能否改善完整应用 | `app-<host>-t1/t4/` | 三个新进程、八/七个状态、四种工作量、1/10/100 批累计时间与 RSS |
| 线程扩展与访存有什么关系 | `bandwidth-local/`、`bandwidth-final-server/`、报告带宽分析 | 1/2/4/8 线程及逐核心 triad，结合检索的逻辑扫描量分析；正式参考使用与搜索相同的 CPU 集合 |
| 结果是否正确 | `test-index-final-*`、`test-selection-final-*`、`test-siftsmall-*` | 接口边界、损坏文件、选择失效、并发调用与实际数据回归 |
| 形式化与原生安全 | `formal-final-*`、`asan-final-*`、`tsan-pinned-*` | 三组新增规约、变异反例及真实 C++ 的日志、命令和退出码 |
| 自研路径是否依赖 Faiss/BLAS | `native-audit-<host>.json` | 最终原生库的动态符号、依赖和哈希 |
| 报告数字来自哪里 | `experiments/v4/summary/results.json`、`search_all_468.csv`、`report/figures/v4_sources.json` | 从原始记录重新计算，保留所有较慢项 |
| 下载后能否运行 | Release 附件中的独立解压验收记录 | 最终 ZIP 哈希、全新目录与依赖、入口检查、真实负载校准及复用 |

表中未写出共同前缀的记录位于 `experiments/v4/evidence/<host>/`。原始日志中的运行目录保留当时路径，供追溯；复现命令以根目录 `REPRODUCE_V4.md` 为准。运行时重新构建本机库，在 `experiments/v4/runs/` 创建自己的活动选择、索引和参考缓存。归档选择与历史 frozen 库用于追溯原实验。

`PLAN.md` 保留用户修订方案的原始内容与 SHA256，其中旧工作区的资料路径按当时目录理解；对应 v3 阶段报告在当前仓库的 `experiments/v3/ROUND5_RESULTS.md`、`ROUND6_RESULTS.md` 和 `ROUND6_METHOD.md`。

初期 `pilot-*` 搜索存在 OpenMP/BLAS 线程设置联动问题，修正后的 `pilot-fixed-*` 和 `final-*` 才进入性能结论。TSan 地址布局诊断及修正过程归档在诊断目录；正式结果使用有明确成功退出记录的 `tsan-pinned-*`。这些分类在归档清单中标明。

补充：正式性能矩阵是 SIFT1M 与 GloVe25；SIFTsmall 是真实负载回归。v3 的 312 项历史结果保持原口径，v4 的 468 项是本轮双机 1/4/8 线程测试。应用累计时间包含新进程准备，操作系统文件缓存保持自然状态。
