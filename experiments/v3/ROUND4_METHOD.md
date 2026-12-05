# 第四轮实验方法

本轮从本地提交 `91703b9` 继续开发。少候选校准优化进入 v3 开发接口；AVX-512 保持独立实验入口，测试完成后再决定怎样纳入自动校准。已发布 v2 和课程提交包保持原样。

## 少候选校准

当候选数不超过精测预算（三个）时，直接精测全部候选。同 Q 跨 K 的先验也不删减这类小集合。候选更多时继续使用原有粗筛和跨 K 规则。精测的两批、每批五次、3% 入选门槛和独立验证均保持原样。策略版本改为 `halving_cross_k_v2`，旧选择文件通过身份检查自动失效。

双机分别在隔离目录运行改动前后的 `application_worker.py`。原生库、索引代码、搜索接口和应用驱动逐文件核对哈希一致；只有筛选规则及其计数记录不同。两项代表配置是 SIFT Q1/K10 与 GloVe Q8/K10，每个版本运行三个独立进程，顺序按种子 `2026120507` 打乱。每个进程从无选择文件、已有参考答案缓存开始，执行校准、加载、索引构建与 100 批真实查询。

另检查全部十项受影响课程配置：七项 GloVe 和三项 SIFT Q1/K。逐项核对完整候选进入精测、独立正确性检查、选择文件保存及再次运行复用。旧策略选择文件的实际拒绝、新策略选择文件的实际加载也单独验证。

```bash
python3 experiments/v3/test_screening.py
python3 experiments/v3/run_round4_policy.py \
  --old-root /path/to/preserved-91703b9-runtime \
  --data /path/to/data --cache /path/to/oracle-cache \
  --cpu 0 --out /path/to/new-round4-policy
```

旧运行目录需包含第三轮生成的两项配置的 `round3-application/*/queries.json` 与 `answers.npz`，并已完成编译。新旧运行目录使用同一组依赖。完整应用计时口径沿用 [APPLICATION_EXPERIMENT.md](APPLICATION_EXPERIMENT.md)。

## AVX-512 候选

前三轮的软件采样显示，服务器 SIFT Q128/K100 约 76% 的采样时间用于距离计算，因此本轮先扩宽整数内积。新函数把两个现有的八向量字节块拼成十六个通道，用 16 位乘加和 32 位累加计算整数距离。继续使用原 Top-K 堆、距离并列时的 ID 顺序和紧凑索引，不增加浮点数据库副本。

预先定义四种候选：查询组大小 8 或 16，数据库块大小 128 或 256。只在 Q128/K100 的两批校准训练查询上选择候选，每批随机交错计时三次，按几何平均耗时冻结一种组合。随后在 Q128/K1、Q128/K100、Q256/K100 的三批独立确认查询上测试，每批随机交错计时五次。默认 BLAS 与固定 Haswell 在不同进程中运行，记录实际库架构和线程数。

性能对照使用现有 AVX2 内核、新 AVX-512 候选和强制 BLAS 的 Faiss Flat。这里测量显式候选搜索接口，输入检查和结果分配均包含在计时中。新内核尚未加入课程默认复现入口。

```bash
python3 experiments/v3/build_avx512.py
g++ -std=c++17 -O1 -g -mavx2 -mfma -ffp-contract=off \
  -fsanitize=address,undefined -fno-omit-frame-pointer \
  experiments/v3/native_safety_avx512.cpp -o experiments/v3/build/avx512/native_safety
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 \
  UBSAN_OPTIONS=halt_on_error=1 experiments/v3/build/avx512/native_safety
python3 experiments/v3/formal_avx512.py --out /path/to/formal.json
```

构建前先运行 `integrated_build.py` 准备基础紧凑库。候选库整体按 AVX2 编译，仅指定函数启用 AVX-512F/BW；调用前检测 CPU 支持。不支持的机器继续保留 AVX2，独立候选入口返回明确状态。

训练和确认使用 `pilot_avx512.py --phase train` 与 `--phase confirm`。共同参数为 `--data`、`--cache`、`--profile`（同机历史 v2 选择）、`--selection`（本轮冻结文件）、`--cpu`、`--out`。训练输出目录和两组确认输出目录分别独立；默认 BLAS 进程启动前移除 `OPENBLAS_CORETYPE`，固定组设为 `Haswell`。

本轮先保留初步候选测量，再为极大 N/Q 增加循环整数溢出拒绝条件。复查发现入口变化带来函数地址偏移，16 查询候选明显变慢；反汇编显示函数大小和指令种类计数保持一致。随后给新内核指定 32 字节循环对齐，重新执行安全检查、训练与确认。正式汇总使用 `round4-aligned-*`；最初的 `round4-avx512-*` 和加入边界保护、尚未固定循环对齐的 `round4-final-*` 作为开发记录保留。反汇编证据位于本机记录的 `code-layout/`。

## 正确性与记录

原生检查覆盖数据库尾部、查询尾部、K=N、重复向量、全 0／255、距离并列和非法输入。Z3 检查十六通道到原字节布局的映射、掩码访问、整数界限与循环增量界限；实际搜索另与独立穷举 float64 答案核对。双机继续运行组合接口的搜索、缓存、输入拒绝与内存所有权回归。形式化验证使用 Z3 4.8.12，服务器通过上一轮独立的 `deps_z3` 目录加载它，检索计时进程的依赖保持原样。

旧测量的源文件身份仍对应各自提交。需要重跑前三轮证据审计时，在其对应版本中运行原审计脚本；本轮代码和原始数据用 `audit_round4.py` 核对，避免把历史源码哈希与新策略混用。

实现依据：[GCC 函数级指令集选项](https://gcc.gnu.org/onlinedocs/gcc/x86-Function-Attributes.html)、[GCC CPU 功能检测](https://gcc.gnu.org/onlinedocs/gcc/x86-Built-in-Functions.html)。实现与实验整理使用 AI 辅助，运行不需要在线 AI 服务。

补充：服务器实验固定 CPU 19、单线程并降低进程优先级，不改变其他程序或全机设置。本轮是开发验证，正式双机 78 项、自动分派集成和提交包更新随后进行。
