# 课程要求与 v4 提交材料对照

赵信喆　51295903131

研究题目：面向多核 CPU 的精确向量检索并行化与索引加载优化。

| 课程要求 | 本项目的对应内容 | 材料位置 |
|---|---|---|
| 研究意义 | 缩短重启后的索引准备时间，使已有单线程检索实现利用多个核心 | 课程报告的研究问题与瓶颈分析 |
| 研究方法 | 先拆分准备成本，再实现持久化、mmap、原生线程池、2D 分片与预算校准 | experiments/v4/METHOD.md、PLAN.md |
| 实验结果 | 查询耗时、吞吐、线程扩展、内存、校准时间及完成 1/10/100 批请求的总时间 | report/、experiments/v4/summary/ |
| 相关工作对比 | 同轮 v3；同资源 Faiss 默认、direct 阈值、BLAS 阈值和 SIFT 精确 SQ8；双方均有文件加载组 | 各 final-*、app-* 原始记录 |
| 真实应用负载 | SIFT 图像描述子与 GloVe 词向量的全库 Top-K 检索；明确批延迟与每秒查询数 | DATA_SOURCES.md、DATA_MANIFEST.json |
| 测量、分析、优化、验证 | E0 准备瓶颈，E1 索引复用，E2/E3 多核与分片，E4 校准，E5/E6 消融与应用，E7 双机确认，E8 独立解压 | 实验方法和证据索引 |
| 不同层次一：存储与内存 | 可校验的对齐索引、普通加载、只读映射、减少转换与复制 | index_io.py、parallel_index.py、E1/E5/E6 |
| 不同层次二：CPU 并行与调度 | 可复用原生线程池、查询/数据库/2D 切分、对齐工作区、K 路合并和 CPU 绑定 | src/runtime.cpp、src/buffer.hpp、E2/E3 |
| 运行时策略层 | 时间预算、单线程子批先验、独立验证、身份检查与原子选择文件 | calibrate_v4.py、selection.py、E4 |
| 既有算法和指令层 | 流式 Top-K、AoSoA、无损整数表示、AVX2/AVX-512 内核继续作为基础 | baseline/、autotune_v2/、experiments/v2/、experiments/v3/ |
| 源代码 | 自研核心、构建、验证、实验、统计、图表及报告脚本 | experiments/v4/ 与根目录入口 |
| 环境与配置 | 编译开关、固定数值依赖、CPU 集合、线程、实际库信息 | ENVIRONMENT.md、baseline/requirements.txt、各组 manifest/build JSON |
| 原始/中间/结果数据 | 三份原始负载；派生索引可重建；训练/验证记录、查询编号、逐次计时、返回结果、统计 CSV/JSON | 完整包 baseline/data/、各 evidence/ 与 summary/ |
| 一键或分步复现 | 一条入口完成环境准备、构建、检查、数据准备、校准、Faiss 对照、统计和本机 PDF | reproduce.sh、reproduce_v4.py、REPRODUCE_V4.md |
| 加分：全自动化执行 | 快速、完整和扩展模式；阶段失败退出并保留日志；成功生成 SUCCESS.json | 一键入口和独立解压验收记录 |
| 加分：AI 辅助 | 保留修订方案、实现与问题修正过程，测量结果由原始数据核对 | AI_ASSISTANCE_FINAL.md、PLAN.md、METHOD.md |
| 加分：形式化验证 | 累计 9 组共 73 项 Z3 证明与 7 项变异反例（原六组 64 项继续执行；v4 新增文件头边界、2D 分片覆盖、局部 Top-K 合并三组 9 项及 3 项反例） | FORMAL.md、formal.py、各 formal-* 结果 |
| 原生实现检查 | API 边界、持久化往返、实际负载、缓存失效、ASan/UBSan、TSan 与库依赖审计 | test_*.py、sanitizers.py、audit_native.py |
| 最终完整性 | 文件清单、数据 SHA256、最终 ZIP 独立解压、全新依赖和选择验证 | MANIFEST.json、Release 验收记录与 SHA256SUMS.txt |

阅读 START_HERE.md、课程报告和 REPRODUCE_V4.md。表中新实现位于 experiments/v4/，实测路径见 docs/V4_EVIDENCE_INDEX.md；v3 材料继续保留。

原始负载 baseline/data/ 与早期入口 baseline/reproduce.sh 随完整 Release ZIP 提供；源码仓库默认使用根目录 reproduce.sh，也可从完整包导入数据。

补充：形式化范围见 FORMAL.md，性能按机器、线程和配置报告；逻辑访问率与硬件计数器分开表述。运行前置条件见复现指南。
