# 环境与配置清单（v3）

| 项目 | 配置 |
|---|---|
| 平台 | x86-64 Linux 或 Ubuntu/WSL；Python 3.10+；CPU 支持 AVX2/FMA |
| 可选指令 | AVX-512F/BW：检测到能力后才开放四种新增候选 |
| 数值依赖 | `baseline/requirements.txt`：Faiss CPU 1.15.1、NumPy 2.2.6、packaging 26.3、threadpoolctl 3.8.0、h5py 3.12.1 |
| 编译与工具 | GCC、binutils；实测 GCC 11.4.0，C++17，具体开关和输入/输出哈希写入构建 JSON |
| 形式化与排版 | 实测 Z3 4.8.12、ReportLab 3.6.8、Matplotlib 3.5.1、Poppler 与中文字体；脚本使用本机已安装工具并记录实际版本 |
| 单线程 | `OPENBLAS_NUM_THREADS=1`、`OMP_NUM_THREADS=1`、`MKL_NUM_THREADS=1`；自研和 Faiss 绑定同一逻辑 CPU |
| BLAS | 默认由当前机器的库选择；`--both-blas` 增加独立 `OPENBLAS_CORETYPE=Haswell` 进程组，实际架构单独记录 |
| 校准 | 两批训练、两批独立验证；训练每批五次，两批均达到 3% 门槛；候选筛选后精测，确认查询不参与选择 |
| 正式比较 | 26 配置 × 3 批查询 = 78 项；每项七次随机交错计时；SIFTsmall 另作回归 |
| 资源 | 建议 8 GiB 可用内存、10 GiB 空闲磁盘，完整流程预留数小时 |

两台实测机器为 Core Ultra 9 275HX（WSL，逻辑 CPU 0）与 Xeon Gold 6133（Linux，逻辑 CPU 19）。第五轮各组 `manifest.json` 保存硬件、内核、线程池、Faiss/BLAS、源码和库身份；第六轮逐进程记录保留实际环境与阶段用时。

软件依赖由脚本按需安装到系统工具和包内独立 `.deps`；首次软件安装需要网络和安装权限。三个负载从随包归档准备。AI 仅参与研发，复现不依赖 AI 服务、密钥或模型。

如果目标机器允许的 CPU 集合不含 0，可使用 `--cpu` 指定其他编号。并行运行其他高负载任务会影响计时，性能实验应顺序执行。已保存选择绑定机器能力、CPU 绑定、代码、原生库、布局与数据；身份变化会重新校准。
