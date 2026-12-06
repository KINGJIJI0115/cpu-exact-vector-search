# v4 报告图表数据来源说明

所有 v4 中文高清图表（300 DPI）均由 `packaging/generate_v4_figures.py` 直接读取已归档的实测汇总文件 `experiments/v4/summary/results.json`（及历史已归档的 v3 校准参考值）生成，不修改任何原始实验数据。

| 图表文件 | 对应正文内容 | 数据来源 |
|---|---|---|
| `v4_architecture.png` | v1 → v4 五层软硬件跨层优化演进与 v4 持久化/2D 并行执行流 | 项目实际代码结构、`experiments/v4/IMPLEMENTATION.md` 与 `history/` 归档摘要 |
| `v4_calibration.png` | 双机 1/4/8 线程 26 配置预算校准阶段拆解与相对 v3 降幅 | `experiments/v4/summary/results.json` (`calibration`) 与 v3 第五轮校准记录 |
| `v4_scaling.png` | 双机 SIFT1M 与 GloVe25 在 1/4/8 线程下的扩展曲线与效率 | `experiments/v4/summary/results.json` (`configurations`) |
| `v4_application.png` | 双机 4 线程完成 100 批请求的端到端应用耗时对照 | `experiments/v4/summary/results.json` (`applications`) |
| `v4_preparation.png` | 双机 SIFT Q1/K10 4 线程准备时间四阶段拆分 | `experiments/v4/summary/results.json` (`applications`) |
| `v4_bandwidth.png` | 双机 Q1/K10 逻辑扫描率与 Triad 流式带宽参考曲线 | `experiments/v4/summary/results.json` (`bandwidth`, `configurations`) |
| `v4_bandwidth_roofline.png` | 双机带宽侧简化 Roofline 模型（SIFT1M 与 GloVe25） | `experiments/v4/summary/results.json` (`bandwidth`, `configurations`) |
