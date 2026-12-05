# 第三轮工具与 AI 辅助记录

本轮用 AI 辅助编写应用计时、结果核对、成本回收补测和汇总绘图脚本。所有性能数字来自实际执行的搜索，正确性由独立 float64 参考答案核对。复现实验不需要在线 AI 服务或 API 密钥。

## 实验与绘图环境

- 检索实验沿用第二轮依赖、原生库和单线程设置。硬件、CPU 绑定、NumPy 版本、实际 BLAS 库及线程数保存在每轮计划和结果 JSON 中。
- 绘图单独使用系统 Python、NumPy 1.21.5、Matplotlib 3.5.1，未修改检索实验的依赖目录。具体 Python 版本、字体哈希与输入计划哈希见 `figures/plot-local.json` 和 `figures/plot-server.json`。
- 图中点表示三个独立进程的中位数，误差线表示最小值至最大值。未测的批数不生成数据点。
- 每幅图同时输出 PNG、SVG、PDF。字体由运行机器提供，本仓库保存生成的图表和字体哈希。

重新生成图表：

```bash
python3 experiments/v3/plot_round3.py --host local --font /path/to/chinese-font.ttf
python3 experiments/v3/plot_round3.py --host server --font /path/to/chinese-font.ttf
```

`plot_round3.py` 会先核对原始记录，再绘图。字体参数可以使用本机可用的中文 TrueType 字体；绘图环境应与检索依赖环境分开，避免混用不同 NumPy 主版本的二进制扩展。

## 绘图流程参考

图表排版参考本地 Matplotlib 技能中的对象式绘图、误差线与导出检查流程。技能库来源已核对当前 arXiv 记录：

Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. [arXiv:2609.00065](https://doi.org/10.48550/arXiv.2609.00065).

该引用用于记录 AI 辅助工具来源，检索算法与实验结论的依据为本项目源码和原始测量数据。
