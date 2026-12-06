# 本机 v4 自动校准复现报告

使用逻辑 CPU：[0, 1, 2, 3]。固定线程组：[1, 4]。

本次完成原生构建、接口与缓存检查、三组新增规约和六组既有规约、ASan/UBSan、TSan，以及包内 SIFTsmall 实际负载检查。快速模式未运行完整性能矩阵。

## 流程耗时

| 步骤 | 秒 |
|---|---:|
| verify_bundle | 0.30 |
| verify_workloads | 0.10 |
| environment | 0.11 |
| build | 15.55 |
| native_audit | 0.02 |
| index_tests | 0.55 |
| selection_tests | 0.12 |
| formal_v4 | 0.96 |
| asan_ubsan | 10.29 |
| tsan | 3.64 |
| formal_verify.py | 6.22 |
| formal_verify_byte.py | 0.44 |
| formal_dot | 0.37 |
| formal_compact | 0.30 |
| formal_avx512 | 0.31 |
| formal_registry | 0.34 |
| prepare_siftsmall | 0.11 |
| siftsmall | 1.11 |

补充：结果对应本次机器、CPU 集合和所测配置；数据准备、校准和查询分别计时。程序正确完成与是否快于 Faiss 分别记录。首次安装依赖需要网络，三份数据均从包内读取。
