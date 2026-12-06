# v3 复现指南

默认入口为根目录 `reproduce.sh`，它调用 `reproduce_v3.sh` 和 `reproduce_v3.py`。

## 1. 准备条件

- x86-64 Linux，CPU 暴露 AVX2/FMA；Windows 使用 Ubuntu/WSL。AVX-512F/BW 为可选能力。
- Python 3.10+、GCC、binutils、Z3、ReportLab 和中文字体。脚本按需安装，已有环境直接使用；数值依赖固定在 `baseline/requirements.txt`。
- 建议至少 8 GiB 可用内存和 10 GiB 可用磁盘。完整对照预留数小时，同机性能实验顺序运行。
- 完整包包含全部三份原始负载。首次安装缺失软件需要网络，准备负载不需要联网；复现无需 AI 服务、模型或密钥。

## 2. 一键执行

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
bash reproduce.sh --both-blas
```

`--check-env` 只检查环境，不安装依赖。`--quick` 从原生构建开始，运行接口/缓存/能力分派检查、六组形式化脚本、SIFTsmall 候选与回退检查，再生成 PDF 和记录包；空选择文件只用于检查回退，不训练内核或给出性能结论。

默认完整模式还会准备 SIFT1M、GloVe25，在当前机器校准或复用全部 26 项选择，冻结选择后与默认库下的全部适用 Faiss 路径做 78 项随机交错比较。`--both-blas` 再运行独立 Haswell 组，各组分别保存实际库架构和线程数。

```bash
bash reproduce.sh --cpu 0 --force-calibration --both-blas
bash reproduce.sh --out /absolute/path/to/new-run   --profile /absolute/path/to/selection.json --cache /absolute/path/to/answer-cache
```

CPU 编号应在当前进程允许集合内。默认选允许集合中的最小编号，并将自研、Faiss 和 BLAS 都限制为单线程。选择文件默认在 `experiments/v3/runs/reproduction-selection.json`，参考答案缓存默认在 `experiments/v3/runs/.oracle_cache/`。换机、代码或原生库变化时会重新校准；`--force-calibration` 可显式强制校准。

## 3. 输出和状态

每次运行输出到 `results/v3_<UTC时间>/`，或 `--out` 指定的新目录。

| 文件或目录 | 内容 |
|---|---|
| `environment.json`、`build.json` | 硬件、依赖和实际构建身份 |
| `steps.json`、各步骤日志 | 命令、退出码、用时和 BLAS 设置 |
| `full26/`、`profile.json` | 完整模式的校准记录和冻结选择 |
| `default78/`、可选 `Haswell78/` | 逐次计时、正确性、CSV 和分组统计 |
| `report/reproduction_report.pdf` | 当前机器的复现报告 |
| `SUCCESS.json`、`performance.json` | 流程状态与性能目标分别记录 |
| `reproduction_evidence.zip` | 本次运行报告和记录压缩包 |

退出码 0 表示流程和正确性检查完成。完整模式加 `--require-performance-target` 后，若有项目未达到性能目标，仍保留全部数据，最后返回 3；执行错误保存 `FAILED.json` 并返回 1。

## 4. 数据、分步运行和历史结果

原始输入及哈希见 `DATA_MANIFEST.json`。准备后的八个向量/邻居文件可用 `python3 tools/verify_workloads.py --prepared` 核对；该模式在数据准备后使用。独立参考答案缓存由程序从完整数据库计算，首次计算耗时记录在校准步骤中。

手动准备数据时，先完成依赖安装，然后依次执行：

```bash
PYTHONPATH=baseline/.deps python3 baseline/prepare_data.py
PYTHONPATH=baseline/.deps python3 baseline/prepare_sift1m.py
PYTHONPATH=baseline/.deps python3 baseline/prepare_glove.py
python3 tools/verify_workloads.py --prepared
```

单独构建/校准的命令见 `experiments/v3/INTEGRATION.md`，完整搜索比较见 `experiments/v3/ROUND5_METHOD.md`，应用总耗时和回收点实验见 `experiments/v3/ROUND6_METHOD.md`。阶段文档记录当时的开发状态；当前课程入口以本指南为准。

无需重新运行性能实验即可检查归档：

```bash
python3 experiments/v3/audit_round5.py
python3 experiments/v3/summarize_round6.py
python3 experiments/v3/audit_v3_entry.py
```

重建当前课程报告：`python3 packaging/render_report.py`。重建端到端图表需指定可用中文字体：`python3 experiments/v3/plot_round6.py --font /path/to/chinese-font.ttf`；正文使用的图与实验图来自相同数据。

## 5. 源码仓库和完整 Release

源码仓库不重复存放原始负载。可用 `python3 tools/import_release_data.py /path/to/cpu-exact-vector-search-v3.0-course-full.zip` 导入后运行。老师直接解压完整 Release ZIP，即可使用相同根目录命令。`baseline/reproduce.sh` 等早期固定版工具随完整包保留，当前历史 v2 入口为 `reproduce_v2.sh`。

补充：正式搜索时间对应已准备的索引；首次校准、加载、建索引和持续请求总时间由第六轮应用实验分别测量。快速验收不替代完整性能比较；新机器的结果以本次生成的报告为准。完整包的独立解压验收记录与 SHA256 随 Release 附件提供。
