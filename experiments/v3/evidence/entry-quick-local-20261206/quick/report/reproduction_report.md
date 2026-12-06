# 本机 v3 自动校准版复现报告

逻辑 CPU：0。自研、Faiss 与 BLAS 均为单线程。

本次为快速功能验收：完成原生构建、接口与缓存回归、六组形式化脚本及 SIFTsmall 实际负载检查。
选择文件为空，仅用于检查数据库回退。未进行 26 配置校准和 78 项性能比较，性能状态为 not_evaluated。

## 流程耗时

| 步骤 | 秒数 |
|---|---:|
| environment | 0.113 |
| build | 11.663 |
| integrated_tests | 0.329 |
| dispatch_tests | 0.080 |
| formal_verify.py | 6.139 |
| formal_verify_byte.py | 0.392 |
| formal_dot | 0.307 |
| formal_compact | 0.246 |
| formal_avx512 | 0.264 |
| formal_registry | 0.283 |
| prepare_siftsmall | 0.116 |
| quick_empty_profile | 0.059 |
| siftsmall_tests | 0.732 |

全部命令和日志保存在上级目录。性能比较结果与执行成功状态分别记录。
补充：表中的搜索时间对应准备好的索引，数据准备与校准时间另列；快速模式不提供性能结论。端到端应用与成本回收实验使用 experiments/v3/ROUND6_METHOD.md 中的独立入口。
