# v3 独立复现入口

项目根目录新增 `reproduce_v3.sh` 和 `reproduce_v3.py`。它们运行当前 v3 的紧凑索引、快速校准及按 CPU 能力启用的整数候选。原来的 `reproduce.sh` 继续运行 v2。

## 1. 运行前准备

平台为支持 AVX2/FMA 的 x86-64 Linux，Windows 使用 Ubuntu/WSL。支持 AVX-512F/BW 时会增加相应候选。依赖与中文字体安装流程沿用已有脚本，固定依赖见 `baseline/requirements.txt`。

数据位于 `baseline/data/`，包括 SIFTsmall、SIFT1M、GloVe25 原始归档及其准备结果。源码仓库不重复存放原始负载，开发时从保留的完整 Release 包复制该目录；后续 v3 完整提交包会直接包含全部负载。数据准备脚本读取随包原始归档，不另行下载数据集。

在项目根目录执行：

```bash
bash reproduce_v3.sh --check-env
bash reproduce_v3.sh --quick
```

`--check-env` 只检查环境。普通运行在缺少依赖时沿用原安装流程；已有依赖直接复用。

## 2. 快速模式检查什么

快速模式依次执行：环境检查；构建三份原生库；接口、缓存与能力分派回归；原有和新增六组形式化脚本；SIFTsmall 原始归档准备；真实数据库的候选与回退检查；生成当前机器的 Markdown/PDF 报告、原始记录压缩包与 `SUCCESS.json`。

快速模式使用明确标注的空选择文件，校准条目为零，用来检查数据库回退。它不执行完整 26 配置校准和 78 项性能比较，性能字段为 `not_evaluated`。

本机已在独立目录完成一次实际快速验收，内部流程耗时 21.12 秒，SIFTsmall 通过 114 项，退出码为 0。依赖已安装，原生库重新构建；三份生成库与第五轮本机性能库逐字节相同。记录见 `evidence/entry-quick-local-20261206/`。

执行 `python3 experiments/v3/audit_v3_entry.py` 可核对这次验收的 100 个归档文件、14 步执行结果、证明记录、报告产物和构建身份。该命令只检查已有记录，不重新测性能。

## 3. 完整模式

```bash
# 本机重新选择或复用已有选择，默认库下与全部适用 Faiss 路径比较
bash reproduce_v3.sh

# 再增加独立 Haswell 进程组，总计两组各 78 项
bash reproduce_v3.sh --both-blas

# 指定允许使用的一个逻辑 CPU，并强制重新校准
bash reproduce_v3.sh --cpu 0 --force-calibration --both-blas
```

完整模式同样执行功能与形式化检查，再准备两个主负载、校准或复用 26 项选择、冻结选择文件、执行 SIFTsmall 回退检查和完整同轮 Faiss 对照。默认结果使用机器自动选择的 BLAS；指定 `--both-blas` 时再启动单独的 Haswell 组。

复用选择文件默认位于 `experiments/v3/runs/reproduction-selection.json`，答案缓存位于 `experiments/v3/runs/.oracle_cache/`。换机、重新构建或相关身份变化时，旧选择失效，程序重新校准。也可以用 `--profile`、`--cache` 指定自己的绝对路径。

新入口的完整性能步骤复用第五轮实测的校准与对照脚本；本轮对新入口实际执行了快速模式，完整 78 项结果仍引用第五轮记录。新提交包生成后还要做独立解压验收。

## 4. 输出与返回值

默认输出到 `results/v3_<UTC时间>/`，可用 `--out /absolute/path/to/new-run` 指定新的目录。

| 产物 | 内容 |
|---|---|
| `environment.json`、`build.json` | 本机环境及实际构建身份 |
| `steps.json` 与逐步日志 | 命令、耗时、退出码及库设置 |
| `full26/`、`profile.json` | 完整模式的校准/复用记录与冻结选择 |
| `default78/`、可选 `Haswell78/` | 逐项原始计时、正确性、配置、源码哈希和 CSV |
| `report/reproduction_report.pdf` | 当前机器的复现报告 |
| `performance.json`、`SUCCESS.json` | 性能目标与流程状态分别保存 |
| `reproduction_evidence.zip` | 当前这次运行的报告和记录 |

退出码 0 表示流程和正确性检查完成。`--require-performance-target` 用于要求每个完整组均达到 78/78 性能目标：若有项目未达到，仍保存完整结果，最后返回 3。执行错误会保存 `FAILED.json` 并返回 1。

## 5. 应用总耗时与历史材料

本入口记录课程复现流程的各阶段用时。首次使用与持续请求的应用实验、回收点补测使用 [ROUND6_METHOD.md](ROUND6_METHOD.md) 的独立命令；正式完整搜索对照见 [ROUND5_METHOD.md](ROUND5_METHOD.md)。历史探索、消融与最终结果均继续保留。

补充：21.12 秒是本机已安装依赖条件下的一次快速验收，不含首次软件安装。首次准备会计算缺少的独立答案缓存，完整性能比较耗时按机器和配置变化。归档的快速验收是隔离源码副本测试，最终 ZIP 的独立解压验收将在打包后执行。
