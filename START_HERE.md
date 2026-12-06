# 课程评审快速指引（v4）

姓名：赵信喆　学号：51295903131　课程：软件系统优化

研究题目：**面向多核 CPU 的精确向量检索并行化与索引加载优化**。

本版继续使用自研 AVX2/AVX-512 检索内核，新增索引文件复用、只读映射、原生多核调度和预算校准，研究启动成本与完整请求处理时间。

## 阅读顺序

1. [课程报告 PDF](report/51295903131_赵信喆_系统优化课程报告.pdf)：研究意义、方法、实验与相关工作对比。
2. [课程要求与材料对照](COURSE_CHECKLIST.md)：定位源码、环境、数据、自动化、AI 与形式化材料。
3. [v4 复现指南](REPRODUCE_V4.md)：运行条件、命令与输出解释。
4. [实验方法](experiments/v4/METHOD.md)和 [v4 证据索引](docs/V4_EVIDENCE_INDEX.md)：对应原始数据和各组结论。

## 下载和执行

请下载 Release 附件 `cpu-exact-vector-search-v4.0-course-full.zip`，其中包含三份完整原始负载。

```bash
python3 verify_bundle.py
python3 tools/verify_workloads.py
bash reproduce.sh --check-env
bash reproduce.sh --quick
bash reproduce.sh
```

根目录默认运行 v4。快速模式检查完整输出链路；完整模式在本机校准，再按实际可用的 1/4/8 线程组进行 Faiss 对照。选择其他核心或只跑部分线程组，可使用 `--cpus` 和 `--threads`；增加 `--extended` 可运行应用总时间实验。

运行结束先阅读 `results/v4_<时间>/report/reproduction_report.pdf`，再按 `steps.json`、各 `confirm-t*/summary.csv` 和逐项 JSON 核对。`SUCCESS.json` 分别记录执行状态、正确性和性能结果。

v1–v3 的源码和记录继续保留。v3 的原始主文档与报告在 `history/v3-course/`，实际历史执行入口为根目录 `reproduce_v3.sh`。
