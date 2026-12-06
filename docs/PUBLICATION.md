# 公开发布说明（v3.0-course）

本仓库及 `v3.0-course` Release 面向《软件系统优化》课程评测与可复现性验证整理发布：

- **源码与报告仓库**：包含完整的 v1、v2 与 v3 自研 C++/Python 源码、12 页融合三代演进的完整研究报告（MD/PDF）、7 张 300 DPI 中文配图与可追溯绘图/渲染脚本、六轮原始实验证据以及 6 组 64 项 Z3 形式化验证与 ASan/UBSan 材料；大体积原始数据集不直接纳入 Git 历史跟踪。
- **完整课程复现包（Release 附件）**：`cpu-exact-vector-search-v3.0-course-full.zip`（与本地提交包 `51295903131_赵信喆_系统优化完整提交包_v3.zip` 逐字节一致）随包附带全部三份标准原始负载与完整归档证据，支持解压后离线准备数据并一键复现。
- **完整性与环境记录**：源码仓库与完整包分别维护根目录 `MANIFEST.json`，通过 `verify_bundle.py` 与 `tools/verify_workloads.py` 逐文件校验 SHA256；姓名与学号按课程署名规范保留，不含任何凭据或私钥。
- **数据来源与引用**：各基准数据集来源、哈希与学术引用统一记录于 `DATA_SOURCES.md` 与 `DATA_MANIFEST.json`。
