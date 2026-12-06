# 环境与配置清单（v4）

| 项目 | 配置 |
|---|---|
| 平台 | x86-64 Linux 或 Ubuntu/WSL，Python 3.10+，AVX2/FMA |
| 可选指令 | AVX-512F/BW；检测可用后才加入相应候选 |
| 数值依赖 | baseline/requirements.txt：Faiss CPU 1.15.1、NumPy 2.2.6、packaging 26.3、threadpoolctl 3.8.0、h5py 3.12.1 |
| 编译 | GCC 11.4，C++17，-O3 -mavx2 -mfma -ffp-contract=off -fPIC -pthread -shared |
| 自研并行 | C++ std::thread 线程池，调用线程参与计算，固定 CPU 集合；T=1 直接调用原生内核 |
| Faiss/BLAS | OpenMP 和 BLAS 均设为 T，关闭嵌套活动团队与动态团队，等待策略 PASSIVE；逐项保存实际设置 |
| 索引 | 小端格式，4096 字节段对齐，64 字节缓冲区对齐，SHA256 检查，普通加载或只读 mmap |
| 校准 | 两批训练和两批独立验证；默认候选软预算 6 秒/配置，预算与全部准备时间分别记录 |
| 正式比较 | 每机每线程组 26 配置×3 批，七次交错计时；开发查询与确认查询分离 |
| 应用 | 四个代表配置，各状态三个独立进程，记录 1/10/100 批累计时间 |
| 形式化/排版 | Z3 4.8.12，ReportLab、Matplotlib、Poppler 和中文字体；运行保存实际环境 |
| 资源 | 建议 8 GiB 可用内存、10 GiB 空间；完整多线程矩阵预留数小时 |

两台实测机器为 Core Ultra 9 275HX / WSL 和 Xeon Gold 6133 / Linux。前者使用 CPU 0、0–3、0–7；后者使用同一 NUMA 节点内的 CPU 19、16–19、12–19。2 线程开发实验另行保留。

Faiss 所用默认 OpenBLAS 架构由本机库选择：本机既有环境识别为 Prescott，服务器为 SkylakeX。实际版本和线程池信息进入正式记录。v3 的固定 Haswell 对照保留在历史证据中，v4 的主矩阵使用默认库。

索引原始数据、查询划分和浮点规则沿用 v3。初次准备和软件安装分别记录，算法运行不调用在线 AI。学校服务器的 Z3 使用本次实验目录内的私有副本，未更改共享 Python 或全局系统设置。

补充：WSL 记录系统暴露的虚拟拓扑。TSan 可使用 setarch -R 固定测试子进程地址布局；不改变系统 ASLR 配置。硬件 PMU 当前不可用，本版报告软件计时、原生线程活动和逻辑访问量，流式带宽测试单独标注。
