# 第五轮：AVX-512 自动校准集成与完整确认

本轮从 `d309b4d` 继续开发，将第四轮通过验证的原生内核接入统一的 `SearchIndex` 和显式校准入口。两台机器均在新的隔离运行目录中实验，保留第四轮运行目录、提交包与 GitHub 已发布版本。

## 1. 候选选择规则

新增候选编号如下，原有 AVX2 编号和默认回退路径继续保留。

| 编号 | 一组查询数 | 每块数据库向量数 |
|---|---:|---:|
| 300 | 8 | 128 |
| 301 | 8 | 256 |
| 302 | 16 | 128 |
| 303 | 16 | 256 |

只有紧凑索引、D=128、整数查询、Q≥8 且 CPU 支持 AVX-512F/BW 时，新候选才会进入测量集合。原生实现的 N/Q 上界也进入筛选规则。GloVe、原浮点布局和不支持 AVX-512 的机器继续使用原候选。

`candidate_registry.py` 统一定义校准、缓存校验和搜索分派使用的候选条件。选择文件同时记录 CPU 能力、候选集合版本、两个原生库的哈希及相关 Python 源文件哈希。缓存失效或遇到不适用的条目时，搜索回到已有默认路径。

本轮没有改动 C++ 距离或 Top-K 源码。集成构建得到的紧凑库和 AVX-512 库逐字节核对，与第四轮接受的性能构建相同。第四轮对同一份 C++ 源码的原生测试、ASan/UBSan 检查及整数布局证明继续保留；本轮新增实际自动分派、缓存和 CPU 能力回归，以及七项分派规约检查。

## 2. 校准与冻结

两台机器均重新校准完整 26 项配置，不使用第四轮手工冻结的内核选择。快速筛选规则、精测次数、3% 入选门槛及独立验证保持原样；本机自动排除 AVX-512，服务器同时测量可用的 AVX2 与 AVX-512 候选。

完成校准后，保存选择文件并执行一次完整复用，确认 26 项均命中，文件内容保持不变。随后冻结实现和选择文件，执行 SIFTsmall 实际数据回归与独立确认。

```bash
python3 experiments/v3/integrated_build.py
python3 experiments/v3/test_integrated.py --cpu 0 --out /path/to/api-checks.json
python3 experiments/v3/test_avx512_dispatch.py --cpu 0 --out /path/to/dispatch-checks.json
python3 experiments/v3/calibrate_integrated.py \
  --data /path/to/data --oracle-cache /path/to/oracle-cache \
  --profile /path/to/round5/profile.json --out /path/to/round5/full26 --cpu 0
```

服务器继续使用 CPU 19，单线程、低优先级运行。同一机器上的性能测量按顺序执行。

## 3. 双机两组完整对照

每台机器分别运行默认 BLAS 和固定 Haswell 两组，放在独立进程中。每组覆盖 **26 配置 × 3 批查询 = 78 项**，每项进行七次随机交错计时。共四组、312 项配置与查询批次组合。

每项均实测本项目的公开 `SearchIndex.search()`、Faiss 默认 Flat、强制直接计算和强制 BLAS；SIFT 另外测量精确字节模式的 SQ8 direct。最终加速比使用该项实测最快的适用 Faiss 路径，保留每种方法的原始耗时。索引与校准耗时单列，搜索计时包含输入检查和输出分配。

确认查询沿用课程既定的 768 条查询，与校准训练和校准验证查询分离。正确性检查使用独立的穷举 float64 参考答案；答案缓存只用于校验，所有方法每次都执行实际搜索。两组 BLAS 的实际库架构、Faiss 版本和线程数保存在结果清单中。

```bash
# 默认组：启动新进程前移除 OPENBLAS_CORETYPE
env -u OPENBLAS_CORETYPE python3 experiments/v3/confirm_integrated78.py \
  --data /path/to/data --profile /path/to/round5/profile.json \
  --cache /path/to/oracle-cache --out /path/to/default78 --cpu 0

# 固定组：同一份冻结选择文件，新进程运行
OPENBLAS_CORETYPE=Haswell python3 experiments/v3/confirm_integrated78.py \
  --data /path/to/data --profile /path/to/round5/profile.json \
  --cache /path/to/oracle-cache --out /path/to/Haswell78 --cpu 0
```

`run_round5_confirmation.py` 将选择复用、分派规约、SIFTsmall 回归和两组完整对照串起来。接口与缓存回归在启动它之前单独执行；脚本检查完整校准输出，并要求两份原生库与第四轮一致。`--baseline-cache` 和 `--cache` 的已有答案会链接或复制到独立缓存目录，原缓存不做修改。

## 4. 保存的材料

每组保存完整候选选择、校准训练和验证记录、正式查询编号、原始七次计时、逐方法正确性结果、环境、编译和源码哈希、CSV 汇总以及冻结源码副本。初次一项冒烟检查单独标记，不计入正式 78 项。性能不领先的项目也保留在原始记录与汇总中。

源码与运行脚本由 AI 辅助编写和检查，实验不需要在线 AI 服务。形式化验证使用 Z3 4.8.12，相关 Python 路径只加入证明进程。

## 5. GloVe Q1 补充复查

本机 Haswell 正式组开始后，Q1/K10 的第二批出现一次落后。另设 `recheck_round5_q1.py` 作为固定代码的复查：三个独立进程，每个进程覆盖 Q1、K=10/100 的全部三批原查询，每项做 21 次随机交错测量。复查在本机两组完整对照结束后执行，代码、选择、线程和 CPU 绑定保持不变。该记录独立保存，不参与重新选择内核，也不替换正式 78 项结果。

补充：本轮完整对照测量的是冻结索引后的搜索性能；首次准备与持续请求的端到端收益另行测量。课程根目录的发布入口暂时保留 v2，本轮 v3 使用本文的显式入口，报告与提交包在实验收尾后统一更新。
