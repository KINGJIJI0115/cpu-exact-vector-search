# 课程评审快速指引（v3）

姓名：赵信喆　学号：51295903131　课程：软件系统优化

研究题目：面向精确向量检索的紧凑索引与低开销跨机器自动校准。

## 先阅读

1. [课程报告](report/51295903131_赵信喆_系统优化课程报告.pdf)：完整说明本轮研究。
2. [课程要求对照](COURSE_CHECKLIST.md)：查找源码、环境、原始数据和三个加分项。
3. [复现指南](REPRODUCE.md)：执行条件、完整/快速模式和输出位置。
4. [证据索引](docs/V3_EVIDENCE_INDEX.md)：按图表与结论定位原始记录。

## 下载和执行

请使用 Release 中的 `cpu-exact-vector-search-v3.0-course-full.zip`。包内包含全部三份负载，首次安装软件依赖后即可在本地完成数据准备与复现。

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
```

`reproduce.sh` 默认调用 v3；`reproduce_v2.sh` 保留旧版入口。`--quick` 检查功能及输出链路，默认完整模式测量当前机器的 78 项 Faiss 对照；加 `--both-blas` 再测 Haswell 组。新机器自行校准，归档的历史选择用于核查原实验。

结果在 `results/v3_<时间>/`。先看 `report/reproduction_report.pdf`，再按 `steps.json`、`profile.json`、`default78/summary.csv` 和 `default78/raw.csv` 核对。快速模式的性能状态为 `not_evaluated`；完整模式将执行成功与性能目标分别记录。

源码、报告和各轮证据随包提供。原有 v1/v2 代码与报告也保留，导航见 [history/VERSIONS.md](history/VERSIONS.md)。
