# v4 复现指南

赵信喆　51295903131

## 1. 下载哪一个文件

使用 Release 附件 `cpu-exact-vector-search-v4.0-course-full.zip`。包内有源码、报告、三份原始负载及实验记录，数据准备脚本从包内读取 SIFTsmall、SIFT1M 和 GloVe25。GitHub 自动生成的 Source code ZIP 只有源码，原始负载随完整附件提供。

如果已克隆源码仓库，可执行：

```bash
python3 tools/import_release_data.py /path/to/cpu-exact-vector-search-v4.0-course-full.zip
```

## 2. 运行条件

- x86-64 Linux 或 Ubuntu/WSL，CPU 向操作系统提供 AVX2、FMA；AVX-512 是可选能力。
- Python 3.10+，已验证环境为 Ubuntu 22.04、Python 3.10 和 GCC 11.4。
- 建议至少 8 GiB 可用内存、10 GiB 空闲磁盘；选择多个线程档位和扩展应用实验时预留数小时。
- 第一次安装缺失软件需要网络和安装权限。数据已在包内，复现无需在线 AI、模型或密钥。

Windows 用户在 WSL 终端运行以下命令。建议将解压目录放在 WSL 的 Linux 文件系统中，减少跨文件系统访问的影响。

## 3. 快速检查与完整实验

在解压后的项目根目录运行：

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
```

`--quick` 会构建实际原生库，完成 API/持久化/选择文件检查、既有六组和新增三组 Z3 规约、ASan/UBSan、TSan，以及 SIFTsmall 检索与 Faiss 正确性检查，最后生成本机验收 PDF 和 `SUCCESS.json`。

默认完整模式准备两份大型负载，按可用资源运行 1、4、8 线程组。每组在当前机器上校准 26 个配置，再对 3 批独立查询进行 78 项 Faiss 对比，共最多 234 项；每项交错计时七次。程序保存每次计时和全部落后项，不以性能胜负代替执行状态。

明确指定自己的 CPU 范围：

```bash
bash reproduce.sh --cpus 0,1,2,3 --threads 1,4
bash reproduce.sh --cpus 2 --threads 1
```

编号来自 `lscpu -e=CPU,CORE,SOCKET,NODE` 和当前允许的 CPU 集合。默认选择同一可见 NUMA 节点/插槽中的不同物理核心，最多八个；WSL 使用其暴露的虚拟拓扑。程序只绑定自身线程。

扩展到应用启动与累计请求实验：

```bash
bash reproduce.sh --cpus 0,1,2,3 --threads 1,4 --extended
```

扩展模式增加双方索引构建/保存/加载、首次校准与选择复用，每状态用三个新进程记录完成 1、10、100 批请求的累计时间。Faiss 的应用路径先在开发查询上选定。搜索、应用和带宽实验顺序执行。

## 4. 新机器如何选择方案

1. 检查 CPU 能力和可用核心，编译本机原生库。
2. 检查包内数据并准备向量，构建或加载已有索引文件。
3. 检查选择文件的 CPU、线程集合、代码/原生库和协议身份。
4. 选择不存在或失效时，对当前机器的每个目标 Q/K 组合校准。先筛选查询/数据库并行方式，再比较适用内核；多线程组优先借用单线程相近子批量的测量结果。
5. 方案通过独立查询验证后原子保存。下一次使用相同配置时复用选择。
6. 冻结选择，在未参与校准的查询上真实执行自研与 Faiss，并生成结果报告。

自动校准从本机可运行的自研候选中测选方案。正式搜索只调用自研 C++ 库。Faiss 和 BLAS 是实验对照，不参与自研搜索。

索引文件与选择文件分开保存：索引数据可跨兼容机器使用，选择文件按机器和资源条件检查。公开 `SearchIndex.search` 只处理请求；准备和校准由显式入口完成，校准后的同一索引可以直接继续查询。

## 5. 输出在哪里

```text
results/v4_<时间>/
  environment.json       机器与软件
  resources.json         使用的 CPU 与线程组
  build.json             编译参数和源码/原生库哈希
  steps.json             全部命令、退出码和耗时
  index-tests.json       API 与索引文件检查
  selection-tests.json   校准和选择文件检查
  formal-v4/             新增规约、证明与变异反例
  asan-ubsan/、tsan/      原生检查日志
  cal-t1/、cal-t4/...     训练、验证与阶段计时
  confirm-t1/...          78 项逐次计时、检查、CSV 和冻结选择
  application-t*/        扩展模式的应用实验
  bandwidth/             流式访问参考测量
  report/                本机 Markdown/PDF 复现报告
  SUCCESS.json           执行成功与性能结果分别记录
```

可复用的派生索引和选择在 `experiments/v4/runs/` 下，参考答案缓存也在那里。派生文件可以从包内原始负载重建；完整提交包保留原始、中间和最终测量记录，不要求复用我们机器的选择。

## 6. 单独运行主要阶段

先用一键入口安装依赖并构建。以下示例使用四个可用核心，并从干净的自定义输出目录开始：

```bash
export PYTHONPATH="$PWD/baseline/.deps"
python3 experiments/v4/calibrate_v4.py \
  --data baseline/data --cache experiments/v4/runs/.oracle_cache \
  --indexes experiments/v4/runs/manual-indexes \
  --profile experiments/v4/runs/manual-profile.json \
  --cpus 0,1,2,3 --out experiments/v4/runs/manual-calibration

python3 experiments/v4/benchmark.py \
  --data baseline/data --cache experiments/v4/runs/.oracle_cache \
  --indexes experiments/v4/runs/manual-indexes \
  --profile experiments/v4/runs/manual-profile.json \
  --cpus 0,1,2,3 --out experiments/v4/runs/manual-confirmation
```

重新使用同一选择文件时，校准入口会核验身份并复用已完成的条目。为重复实验指定新的输出目录；更换 CPU 集合或代码时会重新测选。完整实验定义与消融命令见 `experiments/v4/METHOD.md` 和各脚本 `--help`。

## 7. 在应用里复用索引

完成上面的手动校准后，可以在同一进程内连续调用搜索。下面示例仍使用刚才校准过的四个 CPU；按实际校准资源修改编号。

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path('experiments/v4').resolve()))
from common import load_vectors
from parallel_index import SearchIndex

queries = load_vectors(Path('baseline/data/sift1m/sift_query.fvecs'))
with SearchIndex.load('experiments/v4/runs/manual-indexes/sift1m.v4idx') as index:
    index.configure([0, 1, 2, 3])
    status = index.load_profile('experiments/v4/runs/manual-profile.json')
    assert status == 'matched', status
    distances, ids = index.search(queries[:1], 10)
    # 后续请求复用同一个索引与线程池。
    distances2, ids2 = index.search(queries[1:2], 10)
```

运行示例时仍设置 `PYTHONPATH="$PWD/baseline/.deps"`。`load(..., mapped=False)` 可选择复制加载；`index.save(path)` 保存已经准备好的索引。活动选择文件记录具体 Q/K 的方案，`search` 不触发隐式校准。需要重新比较全部候选时，给一键入口指定新的 `--profile-dir`，原选择文件会保留。单独校准命令的 `--budget` 作用于新校准的配置，已验证选择继续复用；比较不同预算时使用不同的 `--profile` 路径。

## 8. 复现报告中的 v3 对照

默认完整模式比较 v4 与 Faiss；`--extended` 增加 v4/Faiss 的七种应用状态。本文的单线程应用组另外包含同轮 v3，对应每机 96 个单线程和 84 个四线程进程。要增加这项历史实现对照，可先在当前机器生成 v3 选择，再将路径传给 v4 的测量脚本：

```bash
export PYTHONPATH="$PWD/baseline/.deps"
python3 experiments/v3/calibrate_integrated.py \
  --data baseline/data --oracle-cache experiments/v4/runs/.oracle_cache \
  --profile experiments/v4/runs/v3-current.json \
  --out results/v3-current-calibration --cpu 0 --strategy halving
```

在第 6 节的 v4 `benchmark.py` 命令中使用同一个单线程 CPU 集合 `--cpus 0` 和对应的 v4 单线程选择，并追加 `--v3-profile experiments/v4/runs/v3-current.json`，即可得到同轮 v3/v4/Faiss 比较。`application.py` 接受相同的 `--v3-profile` 参数，在单线程组增加 v3 应用状态。Faiss 的应用索引和开发查询选路可先用 `prepare_app_controls.py --data baseline/data --cpus 0 --out results/v4-app-controls` 准备，随后将该目录传给应用脚本的 `--faiss-indexes`，其中的 SUCCESS.json 传给 `--pilot`。

四配置、三个新进程的校准流程对照由以下命令完成；其中索引目录使用已准备的 v4 索引：

```bash
python3 experiments/v4/calibration_comparison.py \
  --data baseline/data --cache experiments/v4/runs/.oracle_cache \
  --indexes experiments/v4/runs/manual-indexes \
  --out results/v4-calibration-comparison --cpu 0
```

脚本分别记录校准总时间，再冻结每次选择，用独立确认查询检查搜索质量。正式双机原始执行命令也保存在各 evidence 目录。

旧版完整入口仍保留：`bash reproduce_v3.sh`、`bash reproduce_v2.sh`。历史 v3 选择和 312 项搜索结果在各自证据目录中，v4 使用独立目录。

补充：性能结论按机器、线程数和已测配置报告；换机后校准和 Faiss 对照都重新运行。TSan 优先使用只影响测试子进程的 `setarch -R` 处理地址布局问题；日志会保留实际命令。固定资源对照的线程预算相同，库在某些小批量上的实际并行度由其实现决定。首次安装软件、首次生成参考答案与后续复用的开销分别保存。
