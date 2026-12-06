# v3 结论与证据索引

| 结论或内容 | 报告 | 原始证据 / 重建入口 |
|---|---|---|
| 初测瓶颈、紧凑内存与策略消融 | `experiments/v3/RESULTS.md` | 同目录 `evidence/local-20261205/`、`server-20261205/`，具体路径见 `EVIDENCE.md` |
| A/B/C/D 组合与多轮校准 | `ROUND2_RESULTS.md` | `evidence/round2-local-20261205/`、`round2-server-20261205/` |
| AVX2 组合版应用总时间 | `ROUND3_RESULTS.md` | `evidence/round3-*/`、`summarize_round3.py`（历史源码对应版本见 EVIDENCE） |
| 少候选规则与 AVX-512 原型 | `ROUND4_RESULTS.md` | `evidence/round4-*/` 与 `ROUND4_METHOD.md` |
| 集成版正式 312 项 | `ROUND5_RESULTS.md` | `evidence/round5-*/round5/default78/`、`Haswell78/` 的 raw.csv、summary.csv、manifest.json；`audit_round5.py` |
| 首次/复用及成本回收 | `ROUND6_RESULTS.pdf` | `evidence/round6-*/round6/`、`crossover/`；`summarize_round6.py`，`round6-audit.json` |
| 独立入口研发快速验收 | `REPRODUCE_V3.md` | `evidence/entry-quick-local-20261206/`；`audit_v3_entry.py` |
| 本次完整 ZIP 的独立解压验收 | Release 验收附件 | `v3-validation.zip`、`SUBMISSION_VERIFIED.json`；与研发快速验收分别记录 |

上表中的短文件名相对于 `experiments/v3/`。实验记录包括源码快照、机器与构建身份、数据/查询哈希、训练和确认划分、逐次计时、内核选择、独立答案及状态。参考答案缓存和生成的二进制可由脚本重建，原始输入负载完整随 Release ZIP 提供。

三种状态区分：已有参考答案但没有选择的首次校准、读取已有选择的新进程、独立空答案缓存。参考答案仅用于事后正确性核对，搜索过程每次都重新计算。

当前阶段的脚本可以核对第五、六轮归档。更早轮次的脚本对应当时源代码身份，必要时按 EVIDENCE.md 记录的 Git 提交检出历史版本；原始 CSV/JSON 不依赖检出即可阅读。
