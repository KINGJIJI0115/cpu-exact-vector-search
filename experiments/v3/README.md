# v3 开发：紧凑索引与低开销校准

开发分支：`dev/v3-compact-calibration-20261205`。基础版本：`v2.0-course`。

共同修订的完整方案见 [PLAN.md](PLAN.md)。本目录先完成前置测量，所有运行都在独立 Linux 目录进行；不修改已发布 v2 标签、Release 或提交包。

第一轮结果见 [RESULTS.md](RESULTS.md)，运行环境、原始记录对应关系与 AI 辅助说明见 [EVIDENCE.md](EVIDENCE.md)。当前为 v3 开发版本，根目录复现入口继续运行已发布 v2。

第二轮已完成组合接口，见 [使用说明](INTEGRATION.md) 与 [四组对照结果](ROUND2_RESULTS.md)。新增的 `calibrate_integrated.py` 支持完整 26 配置或按需校准，`integrated.SearchIndex` 负责复用选择并执行搜索；`run_round2.py` 自动运行本轮六配置消融与校准重复实验。

第三轮已补齐服务器完整 26 配置，并完成双机 168 个应用流程与 30 个成本回收补测进程。见 [第三轮结果](ROUND3_RESULTS.md)、[端到端运行说明](APPLICATION_EXPERIMENT.md) 和 [工具与 AI 辅助记录](ROUND3_TOOLING.md)。`continue_application.py` 执行代表配置的启动与查询测量，`confirm_crossover.py` 补测成本回收点，`summarize_round3.py` 核对归档记录并生成报告。

第四轮结果见 [少候选校准与 AVX-512 原型](ROUND4_RESULTS.md)，方法与命令见 [ROUND4_METHOD.md](ROUND4_METHOD.md)。少候选配置改为直接精测；新 AVX-512 内核复用紧凑索引，并在当轮独立实验入口完成验证。历史审计应在对应源码版本 `d309b4d` 中运行 `python3 experiments/v3/audit_round4.py`。

第五轮已将四种 AVX-512 候选接入统一校准和公开 `SearchIndex`。新机器先检查指令集能力，再测量可用候选并保存选择；查询时直接执行保存的内核。方法、候选编号和正式对照命令见 [ROUND5_METHOD.md](ROUND5_METHOD.md)。`confirm_integrated78.py` 使用公开接口与全部适用的 Faiss 路径比较，`audit_round5.py` 从归档的原始计时重新核对结果。

第五轮双机四组对照已完成，312 项正确性全部通过、311 项领先。唯一一项 GloVe 落后记录保留原值，三次独立进程的补充复查为 18/18 项领先。完整统计、校准开销和内核选择见 [ROUND5_RESULTS.md](ROUND5_RESULTS.md)。运行 `python3 experiments/v3/audit_round5.py` 可重新核对归档记录并生成该文档。

当前课程成果整合为 [v3 研究报告](V3_RESEARCH_REPORT.pdf)，交付清单见 [COURSE_DELIVERY.md](COURSE_DELIVERY.md)。最新版的首次使用、连续请求和回收点结果见 [ROUND6_RESULTS.md](ROUND6_RESULTS.md)，方法见 [ROUND6_METHOD.md](ROUND6_METHOD.md)。

新增独立入口 `bash reproduce_v3.sh`，默认完成构建、验证、26 配置准备和默认库下的 78 项 Faiss 对照。`--quick` 进行短流程功能验收，`--both-blas` 增加 Haswell 完整对照。说明见 [REPRODUCE_V3.md](REPRODUCE_V3.md)。本机独立源码副本已实际跑通快速入口；包含全部负载的新 v3 提交包与最终 ZIP 解压验收留在交付阶段完成。

## 第一阶段工具

- `blas_gate.py`：固定 Haswell 与默认 BLAS 分别用新进程运行，保存实际 threadpool 库与架构名称。重放对应机器的 v2 选择，检查数据库键和生成内核源码哈希。三个 SIFT 大批量配置，加可选 SIFT 小批量与 GloVe 控制项；每项做独立 float64 答案校验和三轮随机交错计时。属于前置摸底，不替代正式 78 项确认。
- `calibration_costs.py`：调用保留的 v2 校准实现，加入互不重叠的编译、数据/索引加载、参考答案与正确性校验、候选训练、独立验证计时，另列剩余开销。允许明确指定配置子集，默认完整 26 项。耗时占比来自当次运行，不用于重写历史 769.9/1668.5 秒记录。
- `profile_v2.py`：在 v2 新内积核及字节核上采样距离循环和选择阶段；对照无插桩实现，使用两档采样密度，逐项验证输出一致。统计阶段包含范围见输出说明。

`blas_gate.py` 同时通过 `perf_event_open` 直接探测进程级事件权限，保存 PMU 可用性。此步骤不修改系统权限；权限探测成功也不等同于已经完成硬件事件性能采样。

## 运行约定

先在独立目录编译 `python3 autotune_v2/build_kernels.py`，安装与 v2 一致的依赖。数据来自完整 Release 或已有经验证负载；参考答案缓存复制到独立目录后使用。学校服务器仅使用先前指定的 CPU 19，低优先级执行；同一台机器上的性能测试依次运行。

以下参数均为示例路径，按实际环境替换：

```bash
python3 experiments/v3/blas_gate.py --data /path/to/data \
  --profile /path/to/this-host-v2-profile.json --cache /path/to/private-cache \
  --cpu 0 --out /path/to/new-gate-directory --extended

python3 experiments/v3/calibration_costs.py --cost-out /path/to/costs.json \
  --data /path/to/data --profile /path/to/new-v3-cost-profile.json --cpu 0 --force

python3 experiments/v3/profile_v2.py --data /path/to/data \
  --profile /path/to/this-host-v2-profile.json --cpu 0 --out /path/to/new-profile-directory
```

校准计时指定子集时，在命令中加 `--configs sift1m:1:10,sift1m:128:100,glove25:128:10`。任何子集结果均标注配置数；完整校准效率对比将使用相同的全部 26 配置。

## 已实现的开发原型

- `build_compact.py` / `compact.py`：明确限定 D=128、0–255 整数坐标的紧凑索引，uint8 与 float32 构建入口，共用原有字节/整数内积核。原生入口检查查询和候选；失效缓存使用字节默认路径。
- `test_compact.py`：独立穷举答案、尾部、并列、极值、非法输入和缓存回退检查。
- `formal_compact.py`：四项抽象分派状态不变量及变异反例。
- `native_safety.cpp`：独立 C++ AddressSanitizer/UndefinedBehaviorSanitizer 检查。
- `memory_compact.py`：三次独立进程的构建、载荷、采样峰值和稳态 RSS 测量，包含 Faiss Flat/SQ8 对照。
- `compare_compact.py`：六项代表配置，在相同所选模式下进行 v2/紧凑索引的公开搜索接口对照。
- `halving_policy.py`：短测筛选与同数据库/Q 的跨 K 先验。第一轮通过 `calibration_costs.py --strategy halving` 独立测量原 v2 布局上的校准消融；第二轮复用同一策略接入组合版。
- `compare_profiles.py`：26 配置正确性检查；对于选择发生变化的配置，使用未参与校准的历史确认批次做七次交错计时。
- `summarize_progress.py`：从已归档 JSON 生成 [RESULTS.md](RESULTS.md)，不运行实验。
- `audit_round1.py`：核对双机记录的配置覆盖、计时分项、源码哈希、正确性、内存及校准选择比较，不重复执行性能测量。

在已编译 v2、安装依赖的独立 Linux 目录中：

```bash
python3 experiments/v3/build_compact.py
python3 experiments/v3/test_compact.py --cpu 0 --out /path/to/compact-tests.json
python3 experiments/v3/formal_compact.py --out /path/to/new-formal-directory

python3 experiments/v3/calibration_costs.py --strategy halving \
  --cost-out /path/to/fast-costs.json --data /path/to/data \
  --profile /path/to/new-fast-profile.json --cpu 0 --force
```

继续执行内存与选择质量对照的命令：

```bash
python3 experiments/v3/memory_compact.py --data /path/to/data \
  --cpu 0 --out /path/to/new-memory-directory

python3 experiments/v3/compare_compact.py --data /path/to/data \
  --profile /path/to/this-host-v2-profile.json --cache /path/to/private-cache \
  --cpu 0 --out /path/to/new-compact-comparison

python3 experiments/v3/compare_profiles.py --data /path/to/data \
  --full /path/to/new-v3-cost-profile.json --fast /path/to/new-fast-profile.json \
  --cache /path/to/private-cache --cpu 0 --out /path/to/new-selection-comparison

python3 experiments/v3/audit_round1.py
python3 experiments/v3/summarize_progress.py
```

原生检查可在隔离目录中先执行 `build_compact.py`，再运行：

```bash
g++ -std=c++17 -O1 -g -mavx2 -mfma -ffp-contract=off \
  -fsanitize=address,undefined -fno-omit-frame-pointer \
  experiments/v3/native_safety.cpp -o experiments/v3/build/native_safety
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 \
  UBSAN_OPTIONS=halt_on_error=1 experiments/v3/build/native_safety
```

所需平台为具备 AVX2/FMA 的 x86-64 Linux；WSL 可运行上述工具。依赖沿用 `autotune_v2/requirements.txt`，形式化验证另需 Z3，本轮使用 4.8.12。工具中的 CPU 编号需选择目标机器允许且适合使用的核心。

`--oracle-cache /path/to/new-cache` 可以显式隔离参考答案缓存。目录为空时现场计算答案；已有内容时验证后复用。将此路径与所选配置一起保存，区分冷启动、参考答案缓存和内核选择缓存。

完整校准与快速校准使用不同 profile 文件，紧凑索引具有独立的布局/构建身份。根目录的 `reproduce.sh` 继续运行 v2，`reproduce_v3.sh` 明确运行 v3。

## 后续实现约束

紧凑索引提供 uint8 与校验 float32 两个入口；浮点通用模式保留。快速校准保留每种布局实际可用的默认候选，跨 K 先验只用于筛选，候选仍在该 K 的独立查询上验证。模式、数据类型与布局检查将落实到代码和回归测试，新增状态模型验证不会替代原生实现测试。
