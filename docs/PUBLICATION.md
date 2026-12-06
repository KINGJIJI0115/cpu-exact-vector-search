# 公开发布说明（v4.0-course）

本仓库及 `v4.0-course` Release 面向《软件系统优化》课程评测与可复现性验证整理发布，历史 `v1.0-course`、`v2.0-course`、`v3.0-course` 标签与 Release 均完整保留：

- **源码与报告仓库**：包含完整的 v1–v4 自研 C++/Python 源码、14 页融合四代演进的完整研究报告（MD/PDF）、9 张 300 DPI 中文配图与可追溯绘图/渲染脚本、双机 1/4/8 线程 468 项搜索对照与 360 独立进程应用证据，以及 9 组共 73 项 Z3 形式化证明（含 7 项变异反例）与 ASan/UBSan/TSan 动态检查材料；大体积原始数据集不直接纳入 Git 历史跟踪。
- **完整课程复现包（Release 附件）**：`cpu-exact-vector-search-v4.0-course-full.zip`（与本地提交包 `51295903131_赵信喆_系统优化完整提交包_v4.zip` 逐字节一致）随包附带 SIFTsmall、SIFT1M 与 GloVe25 三份完整原始负载与全部归档证据，支持解压后断网离线准备数据并一键复现。
- **完整性与独立验收**：源码仓库与完整包分别维护根目录 `MANIFEST.json`，通过 `verify_bundle.py` 与 `tools/verify_workloads.py` 逐文件校验 SHA256；完整 ZIP 已在全新独立解压目录和隔离依赖环境中通过全链路验收（见 `SUBMISSION_VERIFIED.json` 与 `v4-independent-acceptance.zip`）。
- **署名与数据引用**：姓名与学号按课程署名规范保留，不含任何在线凭据、密钥或隐私信息；基准数据集来源、哈希与学术引用统一记录于 `DATA_SOURCES.md` 与 `DATA_MANIFEST.json`。
