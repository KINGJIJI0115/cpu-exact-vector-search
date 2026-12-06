# v3 组合版：校准、缓存与搜索

组合版将紧凑整数索引和快速校准接到同一个接口。源码位于 `experiments/v3/`，已发布 v2 的入口保持原样。

## 1. 程序现在怎样运行

1. **检查构建。** 比较生成器、原生源文件、编译器版本和编译产物的哈希；相同则直接复用动态库，有变化则重新编译。
2. **显式准备。** 加载需要的负载，建立相应索引，读取本机的校准选择文件。
3. **匹配缓存或执行校准。** 有效选择直接复用；缺少的配置进入候选筛选、精测与独立验证。候选数不超过三个时，直接精测全部候选，省去粗筛。一次只需要少数配置时，可通过 `--configs` 指定。
4. **完整写入。** 本次请求的配置都通过验证后，先写临时文件，再原子替换选择文件。准备过程失败时，之前保存的完整选择仍然保留。
5. **搜索。** 应用按配置读取已选内核，直接执行自研搜索。搜索过程中不启动校准。

第五轮加入四种 AVX-512 候选（300–303），使用相同的校准与搜索入口。程序检查 CPU 的 AVX-512F/BW 能力，仅在紧凑整数索引、D=128、Q≥8 和原生循环范围内测量这些候选。其他配置保留原 AVX2 候选。具体编号、测试范围和冻结规则见 [ROUND5_METHOD.md](ROUND5_METHOD.md)。

## 2. 数据怎样选择索引

`layout='compact'` 对 D=128 的输入使用紧凑整数索引，数据与查询必须是 0–255 范围内的整数，支持 uint8 或 float32 输入。SIFT1M 和 SIFTsmall 使用这一路径。其他维度继续使用通用索引，GloVe25 因此保留浮点计算。

D=128 的一般浮点数据应显式选择 `layout='legacy'`。紧凑入口遇到非整数、超出范围或非法数值时直接报错，不做有损转换。

紧凑搜索对象只保存字节布局与整数范数，不持有调用方的输入数组。校准计算独立参考答案时会暂时持有原始 float32 数据，校准结束后释放。这部分内存与应用长期保存的索引载荷分开记录。

## 3. 校准与复用命令

平台和依赖沿用 [README.md](README.md)。以下命令在项目根目录执行，`baseline/data` 对应完整负载目录；CPU 0 应替换为当前机器允许使用的核心。

```bash
python3 experiments/v3/calibrate_integrated.py \
  --data baseline/data \
  --profile experiments/v3/runs/local-selection.json \
  --oracle-cache experiments/v3/runs/oracle-cache \
  --out "experiments/v3/runs/prepare-$(date -u +%Y%m%dT%H%M%S)" \
  --layout compact --strategy halving --cpu 0
```

默认覆盖全部 26 个课程配置。再次执行相同命令，保留相同 `--profile`、`--oracle-cache` 和 CPU，就会复用有效选择。输出目录每次使用不同名称，原始日志得到保留。

按需准备可在命令末尾追加：

```bash
--configs sift1m:1:10,sift1m:8:10,glove25:8:10
```

不同的按需调用可以向同一份选择文件补充配置。缓存命中项会记录为 `reused`，新测项目记录为 `calibrated`。`--force` 表示重新校准此次请求；`--rebuild` 表示同时重新编译。

## 4. 应用搜索接口

先执行上面的显式准备步骤，再在同一机器与核心上运行：

```python
import os
import sys
import numpy as np

os.sched_setaffinity(0, {0})
sys.path.insert(0, 'experiments/v3')
from integrated import SearchIndex

# x、q 为应用已经读取的数据库和查询数组。
# D=128 紧凑输入要求 uint8 或满足 0–255 整数条件的 float32。
with SearchIndex(x, layout='compact', strategy='halving',
                 profile='experiments/v3/runs/local-selection.json') as index:
    del x
    distances, ids = index.search(q, 10)
    print(index.last_mode, index.profile_status)
```

选择文件绑定机器、CPU 绑定、原生库与 Python 代码、布局、候选与校准策略版本。每个条目还绑定数据库内容、N/D/Q/K 和输入类型。查询文件的变化会在再次准备时触发相关配置重新校准。

缺失、损坏、未完成或身份不匹配的选择文件使用默认内核。数据库或 Q/K 没有匹配条目时，也使用该布局可用的默认路径。紧凑索引的回退始终是字节内核，不需要恢复浮点数据库副本。

## 5. 第二轮四组实验

| 组别 | 索引布局 | 校准策略 |
|---|---|---|
| A | v2 原布局 | 完整候选测量 |
| B | 紧凑整数布局，GloVe 保留浮点 | 完整候选测量 |
| C | v2 原布局 | 快速筛选 |
| D | 紧凑整数布局，GloVe 保留浮点 | 快速筛选 |

四组使用统一的 v3 驱动和搜索接口，A 保留 v2 的布局、候选和选择规则。历史 v2 成绩继续保留在第一轮报告中。本轮对照通过相同入口改变两个因素，分别观察布局与校准策略的贡献。

本轮固定六项配置：GloVe Q1/K10、Q128/K10；SIFT Q1/K10、Q8/K10、Q8/K100、Q128/K100。每个配置均使用完整数据库。训练与验证查询沿用已经划分的独立集合，搜索比较使用历史确认批次 0，进行七次随机交错测量。

组合版另做三次独立校准。四组各复用一次选择文件；全新答案缓存另外用 SIFT Q1/K10 与 GloVe Q8/K10 两项检查。SIFTsmall 则检查组合版在数据库变化后的回退和整数候选正确性。

```bash
python3 experiments/v3/run_round2.py \
  --data baseline/data --cache experiments/v3/runs/oracle-cache \
  --out experiments/v3/runs/round2 --cpu 0
```

脚本按顺序运行各组，保存配置、源文件哈希、构建记录、每次校准日志、选择文件、缓存复用和比较结果。这是第二轮六配置开发实验的入口；复核当轮历史数字应使用对应源码版本 `c7c0e98`。第五轮的完整对照入口为 `confirm_integrated78.py`，命令见 [ROUND5_METHOD.md](ROUND5_METHOD.md)。

本轮另增加了共享实际索引的复查，用来区分选择差异与独立内存分配产生的波动。完成前面的实验后可运行：

```bash
python3 experiments/v3/compare_shared.py \
  --data baseline/data --run experiments/v3/runs/round2 \
  --cache experiments/v3/runs/oracle-cache --cpu 0

python3 experiments/v3/check_selection_lifecycle.py \
  --data baseline/data --cache experiments/v3/runs/oracle-cache \
  --out experiments/v3/runs/cache-lifecycle --cpu 0
```

`compare_shared.py` 对每份选择文件先核对各自的机器、构建、布局和策略身份，再在相同实际布局的索引上重放选择。它只进行比较，不改变校准结果。`check_selection_lifecycle.py` 实际运行按需准备，检查已有项复用、增量补充、查询文件变化和损坏恢复；修改测试仅发生在独立的查询文件副本中。

双机完整 26 配置的组合版入口均已完成校准、完全复用和原版 v2 对照。本机结果见 [ROUND2_RESULTS.md](ROUND2_RESULTS.md)，服务器结果及双机应用端到端测量见 [ROUND3_RESULTS.md](ROUND3_RESULTS.md)。

新的一键流程为根目录 `bash reproduce_v3.sh`，完整模式包含当前机器的校准、冻结选择和 Faiss 对照，快速模式用于功能验收，详见 [REPRODUCE_V3.md](REPRODUCE_V3.md)。本文的显式命令用于单独执行某个步骤。

补充：四组实验复用已经检查的编译产物，构建准备时间单列；校准计时与整个子进程耗时分别记录。“全新答案缓存”指独立空的参考答案缓存目录，不代表清空操作系统文件缓存。原 `reproduce.sh` 仍运行已发布 v2。
