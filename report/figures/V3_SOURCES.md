# v3 报告新增配图数据来源与统计口径

以下 3 张 300 DPI 中文总览图由 `packaging/generate_v3_figures.py` 直接读取归档实验数据生成，并与 `fig2_bottleneck_ablation.png`、`v2_kernel_gain.png` 及第六轮端到端实测图 `round6-application-*.png` 共同构成 v3 完整研究报告配图体系：

1. `v3_arch.png`：v1 → v2 → v3 四层软硬件跨层优化演进架构与 v3 紧凑索引/按需校准/AVX-512 数据流；数据引自 `experiments/v3/RESULTS.md`、`ROUND5_RESULTS.md` 与 6 组 Z3 验证脚本。
2. `v3_memory_and_calibration.png`：
   - (a) SIFT1M 内存三口径（净载荷、稳态 RSS、构建峰值 RSS）与建库耗时：源自 `experiments/v3/RESULTS.md`（独立子进程三次中位数）。
   - (b) 双机 26 配置校准耗时降幅（v2 完整 → v3 策略消融 → v3 最终集成与选择复用）：源自 `experiments/v3/RESULTS.md` 与 `ROUND5_RESULTS.md`。
   - (c) v1 → v2 → v3 双机 78 项几何平均加速比演进：源自 v1/v2 归档报告与 `experiments/v3/ROUND5_RESULTS.md`。
3. `v3_all_configs.png`：双机 × 双 BLAS（默认 Prescott/SkylakeX 与固定 Haswell）全部 26 配置（312 项）相对最快适用 Faiss 的三批中位加速比与极值误差线；直接读取 `experiments/v3/evidence/round5-{local,server}-20261205/round5/{default78,Haswell78}/summary.csv`。
