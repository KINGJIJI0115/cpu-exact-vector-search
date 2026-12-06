# 本轮记录说明

本目录记录 2026 年 12 月 5 日的 v3 开发实验。基于已发布的 v2，本次工作树起点为 `469f8a896e1455d9b249a2d6705c86815e560ccc`，开发分支为 `dev/v3-compact-calibration-20261205`。

## 运行位置与资源

| 项目 | 本机 | 学校服务器 |
|---|---|---|
| 独立运行目录 | `/tmp/vector-v3-20261205-01` | `/home/ubuntu/hdd2/zxz/vector-search-v3-20261205-01` |
| CPU 绑定 | 0 | 19 |
| 线程 | 自研、Faiss、BLAS 均为单线程 | 自研、Faiss、BLAS 均为单线程 |
| 环境 | WSL，Core Ultra 9 275HX | 原生 Linux，Xeon Gold 6133 |

同一机器上的性能测量顺序执行。服务器使用低优先级任务；数据与旧版实验仅作读取，参考答案缓存使用新目录中的独立副本。未调整其他进程、CPU 调频策略或全机权限。各次实际硬件、依赖、库路径、查询编号和原始计时以 JSON 为准。

## 文件对应关系

以下路径均相对于 `evidence/local-20261205/` 或 `evidence/server-20261205/`。

| 文件或目录 | 内容 |
|---|---|
| `gate/` | Haswell 与默认 BLAS 的独立进程摸底、实际库选择、正确性及 PMU 权限探测 |
| `profile/` | 两档采样密度、无插桩对照、诊断源码及距离/选择开销 |
| `costs-full26.json`、`cost-profile-full26.json` | 本轮完整 26 配置校准的独占分项计时及冻结选择 |
| `costs-halving26.json`、`halving-profile-full26.json` | 快速校准耗时、筛选规则及冻结选择 |
| `calibration/` | 校准训练、独立验证、候选筛选的逐配置原始记录 |
| `halving-compare/` | 两套冻结选择在历史确认查询上的正确性和七次交错计时 |
| `compact-build.json` | 紧凑原生源码、动态库哈希与编译参数 |
| `compact-memory/` | 15 个独立子进程的构建、载荷、峰值及稳态 RSS |
| `compact-compare/` | 相同模式下原索引与紧凑索引的六项公开接口对照 |
| `compact-tests.json` | 两个输入入口、尾部、并列、极值、非法输入和缓存回退回归 |
| `compact-formal/` | 四项抽象分派不变量、SMT-LIB 公式和变异反例 |
| 本机 `formal_*`、`formal_byte_*`、`formal-dot/` | 原有 36+4+5 项形式化验证的重跑记录 |
| 本机 `sanitizer.json` | 1760 项原生检查的 AddressSanitizer/UndefinedBehaviorSanitizer 结果 |
| 本机 `cold-full*`、`cold-halving*` | 三配置、独立空答案缓存的冷启动实验 |

内存实验生成的 `sift_base_uint8.npy` 是可重建的中间输入，留在独立运行目录，不重复加入源码仓库。原始 SIFT/GloVe 负载继续随完整 Release 提供。

## 源码与记录的对应

双机编译器均为 GCC 11.4.0，发行版补丁版本不同；生成的紧凑 C++ 源码哈希相同，动态库分别记录。生成源码保存在本机记录的 `compact-native.cpp`，可由 `build_compact.py` 重建。

首次内存与查询实验后，Python 层补充了损坏配置的类型检查与析构释放。两个先前源码快照位于本机记录的 `compact-initial-source/` 和 `compact-pre-schema-source/`。最终版本已在双机重新执行全部正确性检查；距离计算、数据布局及原生搜索函数保持相同。性能结果仍标明来自原来那次实际运行。

完整校准最初使用的计时器快照为服务器记录的 `calibration_costs_full.py`；本机快速校准使用的快照为 `halving-timer-source.py`。后来增加了显式答案缓存参数，空缓存实验及服务器快速校准使用当前 `calibration_costs.py`。每次计时文件中的 `probe_sha256` 都指向实际执行版本。以上版本执行相同 v2 完整策略，快速策略另外调用 `halving_policy.py` 缩减训练候选。

早期四配置烟测保存在本机 `calibration/calibration_20261205T094846041708Z/`。该次 `SUCCESS.json` 的 `full_scope` 字段误标为 `true`，`configs: 4` 为真实范围。此问题已在完整 26 配置实验前修正，四配置烟测未用于报告中的完整校准效率比较。保留原始文件，不覆盖当时记录。

服务器没有系统 pip 和 Z3 Python 包。本轮将本机已安装的 Linux Z3 4.8.12 Python 模块及动态库复制到新实验目录的 `deps_z3/`，仅为当前命令设置 `PYTHONPATH`。双机求解器版本与每项结果均写入形式化验证记录；复现时也可在自己的虚拟环境安装 `z3-solver==4.8.12.0`。

## 本轮 AI 辅助

作者与 Codex 共同确定方案。Codex 辅助编写计时工具、紧凑索引接口、候选筛选、回归检查与汇总文档，并执行本轮实验。报告中的数字来自归档的程序输出；复现这些工具不需要在线 AI 服务。

## 当前阶段

第一轮的开发测量与实现见 [RESULTS.md](RESULTS.md)。该轮将布局与校准策略分别测量，所有原始记录继续保留。

第二轮已接入组合版，记录位于 `evidence/round2-local-20261205/` 与 `evidence/round2-server-20261205/`，详见 [ROUND2_RESULTS.md](ROUND2_RESULTS.md)。`ablation/` 保存六配置四组实验、三次 D 组校准、选择缓存复用和独立空答案缓存；`comparison/` 与 `comparison-shared/` 分别保留独立索引测量及同布局索引复查。`lifecycle/` 保存真实按需校准、扩充配置、查询变化与缓存损坏恢复。为避免重复保存原始负载，生命周期检查中的临时查询副本和可重新生成的答案缓存未归档，脚本会在独立目录重建。

本机第二轮另外归档 `full26/`、`full26-reuse/` 与 `combined26/`，分别对应完整组合校准、全部缓存命中和原版 v2 对照。SIFT Q128/K100 初测触发 3% 复查线，三轮固定选择复查位于 `recheck/`，初测结果保留原值。第二轮没有修改原生距离计算与 Top-K 实现。

第三轮记录位于 `evidence/round3-local-20261205/` 与 `evidence/round3-server-20261205/`。服务器的 `round3-grid/` 保存完整 26 配置校准、全部选择复用和原版 v2 对照；双机 `application/` 各保存 84 个独立进程记录，`crossover/` 分别保存 18 个和 12 个成本回收补测进程。校准参考答案缓存可重建，未重复归档；应用确认使用的小型 `answers.npz` 和查询编号完整保存。

本机初版应用脚本完成 39 个进程后调整慢路径测量批数；原始 `plan.json`、`steps.json`、日志和中断说明继续保留。接续脚本另写 `continuation.json` 与 `continued-steps.json`，所有已完成的数字保持原值。服务器直接采用调整后的计划。第三轮没有修改检索、索引或校准策略的核心源码。

第三轮报告见 [ROUND3_RESULTS.md](ROUND3_RESULTS.md)。运行 `python3 experiments/v3/summarize_round3.py` 可重新核对原始记录并生成 `round3-audit.json` 和报告；图表的中位数与误差范围来自相同记录，绘图环境与技能来源见 [ROUND3_TOOLING.md](ROUND3_TOOLING.md)。

第四轮记录位于 `evidence/round4-local-20261205/` 与 `evidence/round4-server-20261205/`。双机 `round4-policy/` 各保存十二个随机交错的独立应用进程，`round4-small-grid/` 与 `round4-small-reuse/` 保存十项受影响配置。新旧筛选源码保存在 `policy-source-old/`、`policy-source-new/`；原生库和搜索接口哈希在计划中逐项记录。

服务器 `round4-avx512-*` 是初步候选结果，`round4-final-*` 是增加整数边界保护后的复查结果，`round4-aligned-*` 是指定循环对齐后的最终原型结果。正文性能表使用最后一组。原始数据分别保留，`native-build/` 保存最终原型的生成源码与构建记录；本机 `code-layout/` 保存代码位置变化的反汇编比较。导出清单 `export.json` 逐文件记录哈希，`audit_round4.py` 验证本轮来源、结果和统计。

历史审计在对应源码版本中运行，第三轮结束版本为 `91703b9`，第四轮结束版本为 `d309b4d`。后续开发改变了校准与候选身份，历史源码哈希按当轮版本核对。第四轮结果见 [ROUND4_RESULTS.md](ROUND4_RESULTS.md)，完整方法见 [ROUND4_METHOD.md](ROUND4_METHOD.md)。

第五轮将新候选接入自动校准与公开接口，方法见 [ROUND5_METHOD.md](ROUND5_METHOD.md)。记录按机器分别放入 `evidence/round5-local-20261205/` 和 `evidence/round5-server-20261205/`：`full26/` 保存筛选、训练和独立验证，`reuse/` 保存全部选择复用，`default78/` 与 `Haswell78/` 保存逐项原始计时、环境、冻结源码和选择副本。

本机 `q1-followup/` 保存 GloVe Q1 的三次独立进程复查。正式 Haswell 组的一项落后记录仍保留原值；复查覆盖 Q1、K=10/100 的全部三批查询，每项 21 次随机交错计时，代码和选择文件未改变。该组与正式 78 项分别汇总。

每台机器的 `export.json` 记录逐文件哈希。`source/` 保存实验时使用的 Python 与 C++ 源码，`native-build/` 保存生成源码和构建清单。可重建的参考答案缓存与本机动态库不重复归档；每组记录引用对应的库哈希。第五轮性能使用的原生库与第四轮逐字节相同，同源 C++ 的原生测试、ASan/UBSan 和整数布局证明继续保留；新增接口、能力与缓存检查另有记录。`audit_round5.py` 核对文件、冻结状态、查询划分、候选选择、正确性及全部计时统计。

组合版运行说明见 [INTEGRATION.md](INTEGRATION.md)。各轮测量与课程交付继续按共同修订的 [PLAN.md](PLAN.md) 推进。

第五轮服务器的源文件快照还保留了第三轮遗留的 `recheck_grid3.py`，本轮没有调用它。审计保留并核对该辅助文件的归档哈希；本轮实际入口、搜索、校准、回归和形式化检查源码另与当前仓库逐项核对。

第六轮记录位于 `evidence/round6-local-20261206/` 和 `evidence/round6-server-20261206/`。`round6/` 各保存 84 个应用进程，`smoke/` 各保存六个调用链检查，`crossover/` 保存按主实验预设预算执行的实际回收点补测。`plan.json` 记录源码、构建、查询与预算；`frozen/` 保存实际执行的快照，`export.json` 核对整个导出。搜索、Top-K、索引和校准规则与第五轮相同。

成本回收补测在本机完成 24 个、服务器完成 12 个独立进程，共 36 个。服务器两个大批量配置超过预设的 120 秒参考查询预算，保留 625 批和 1778 批的估计，不将估计写成实测结果。

运行 `python3 experiments/v3/summarize_round6.py` 可重新检查双机数据并生成第六轮报告。每种方法的三次进程值、阶段总和、真实请求检查点、实际内核和 Faiss 库身份均核对。回收点估计与实际补测分开记录，超过预算的项目写明原因。重建图表不需要运行性能实验，方法与绘图环境见 [ROUND6_METHOD.md](ROUND6_METHOD.md) 和 [ROUND6_TOOLING.md](ROUND6_TOOLING.md)。

独立入口 `reproduce_v3.sh` 的本机快速验收记录位于 `evidence/entry-quick-local-20261206/`。测试从独立源码副本、已安装依赖和原始 SIFTsmall 归档开始，重新编译原生库，实际运行至 PDF、SUCCESS 和记录压缩包生成。首次准备测试副本时漏复制已跟踪的 `autotune_v2/src/benchmark.cpp`，该次构建失败记录保存在 `setup-failure/`；补齐副本后完整快速流程通过，未改动核心源码。

快速验收不训练内核，使用空选择检查回退，性能状态明确为 `not_evaluated`。`audit_v3_entry.py` 核对 100 个归档文件、14 步状态及与第五轮本机相同的三个原生库。新入口的完整模式调用已验证的校准和对照工具；本轮实际执行范围为快速模式。完整提交 ZIP 生成后的独立解压验收将在交付阶段完成。
