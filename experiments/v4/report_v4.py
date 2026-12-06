"""Build the course narrative and figures from the verified v4 summary."""
import argparse,json,math,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HOST={'local':'本机 WSL','server':'学校服务器'}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--summary',type=Path,default=HERE/'summary/results.json');ap.add_argument('--report',type=Path,default=ROOT/'report');a=ap.parse_args();d=json.loads(a.summary.read_text());assert d['status']=='passed'
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.patches import FancyBboxPatch
    plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'figure.dpi':140,'savefig.dpi':180})
    figures=a.report/'figures';figures.mkdir(parents=True,exist_ok=True);a.report.mkdir(exist_ok=True)
    def save(fig,name):fig.savefig(figures/(name+'.png'),bbox_inches='tight',facecolor='white');plt.close(fig)
    def conf(host,t,dataset,nq,k):return next(r for r in d['configurations'] if (r['host'],r['threads'],r['dataset'],r['nq'],r['k'])==(host,t,dataset,nq,k))
    def app(host,t,dataset,nq,k,state):return next(r for r in d['applications'] if (r['host'],r['threads'],r['dataset'],r['nq'],r['k'],r['state'])==(host,t,dataset,nq,k,state))
    fig,ax=plt.subplots(figsize=(10.5,3.6));ax.set_axis_off();ax.set_xlim(0,10.5);ax.set_ylim(0,3.6)
    boxes=[(.1,2.1,2.1,1,'Bundled vectors\nSIFT / GloVe','#e2e8f0'),(2.7,2.1,2.1,1,'Aligned index\ncopy / mmap','#dbeafe'),(5.3,2.1,2.1,1,'Budget calibration\nCPU + Q/K + T','#fef3c7'),(7.9,2.1,2.4,1,'Saved selection\nvalidated identity','#fef3c7'),(2.7,.25,2.1,1,'Native thread pool\nT = Tq x Tn','#dcfce7'),(5.3,.25,2.1,1,'Own SIMD kernels\nlocal ordered Top-K','#dcfce7'),(7.9,.25,2.4,1,'K-way merge\nglobal Top-K','#e0e7ff')]
    for x,y,w,h,label,color in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.08',facecolor=color,edgecolor='#64748b'));ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=11)
    for start,end in [((2.3,2.6),(2.6,2.6)),((4.9,2.6),(5.2,2.6)),((7.5,2.6),(7.8,2.6)),((3.75,2),(3.75,1.35)),((4.9,.75),(5.2,.75)),((7.5,.75),(7.8,.75)),((9.1,2),(4.5,1.35))]:ax.annotate('',xy=end,xytext=start,arrowprops=dict(arrowstyle='->',lw=1.5,color='#334155'))
    save(fig,'v4_architecture')
    fig,axes=plt.subplots(2,2,figsize=(10.5,5.8),sharex=True)
    for i,host in enumerate(['local','server']):
        for j,dataset in enumerate(['sift1m','glove25']):
            ax=axes[i,j]
            for nq,k,color in [(1,10,'#2563eb'),(128,100 if dataset=='sift1m' else 10,'#ea580c')]:
                base=conf(host,1,dataset,nq,k)['seconds'];values=[base/conf(host,t,dataset,nq,k)['seconds'] for t in [1,4,8]]
                ax.plot([1,4,8],values,'o-',label=f'Q{nq}/K{k}',color=color)
            ax.plot([1,4,8],[1,4,8],':',color='#94a3b8',label='linear reference');ax.set_title(f'{host} / {dataset}');ax.set_ylabel('Speedup over own T=1');ax.set_xticks([1,4,8]);ax.legend(fontsize=10)
    for ax in axes[-1]:ax.set_xlabel('Worker threads')
    fig.tight_layout();save(fig,'v4_scaling')
    fig,axes=plt.subplots(1,2,figsize=(10.5,4.1));labels=['SIFT Q1','SIFT Q128','GloVe Q1','GloVe Q128'];configs=[('sift1m',1,10),('sift1m',128,100),('glove25',1,10),('glove25',128,10)];x=np.arange(4)
    for ax,host in zip(axes,['local','server']):
        for offset,state,label,color in [(-.27,'raw-fixed','v4 build+save','#94a3b8'),(0,'mmap-fixed','v4 mapped + choice','#2563eb'),(.27,'faiss-load','Faiss loaded','#f97316')]:
            values=[app(host,4,*c,state)['totals']['100'] for c in configs];ax.bar(x+offset,values,.25,label=label,color=color)
        ax.set_xticks(x,labels,rotation=25,ha='right');ax.set_ylabel('Total seconds for 100 batches');ax.set_title(f'{host} / T=4')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,fontsize=10)
    fig.tight_layout(rect=(0,.12,1,1));save(fig,'v4_application')
    fig,axes=plt.subplots(1,2,figsize=(10.5,4));colors=['#2563eb','#16a34a','#f59e0b']
    for ax,host in zip(axes,['local','server']):
        rows=[r for r in d['calibration'] if r['host']==host];bottom=np.zeros(3)
        for label,key,color in [('Candidate calls','candidate',colors[0]),('Reference + checks','checks',colors[1]),('Preparation + other','other',colors[2])]:
            values=[]
            for r in rows:
                checks=sum(r['stages'].get(k,0) for k in ['oracle','training_check','validation'])
                values.append(r['stages']['candidate'] if key=='candidate' else checks if key=='checks' else r['elapsed_seconds']-checks-r['stages']['candidate'])
            ax.bar([1,2,3],values,bottom=bottom,color=color,label=label);bottom+=values
        ax.set_xticks([1,2,3],['T=1','T=4','T=8']);ax.set_ylabel('Seconds / 26 configurations');ax.set_title(host)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,fontsize=10)
    fig.tight_layout(rect=(0,.12,1,1));save(fig,'v4_calibration')
    fig,axes=plt.subplots(1,2,figsize=(10.5,4))
    for ax,host in zip(axes,['local','server']):
        rows=[next(r for r in d['bandwidth'] if r['host']==host and r['threads']==t) for t in [1,2,4,8]]
        ax.plot([1,2,4,8],[r['logical_gbps'] for r in rows],'o-',label='Triad logical read+write',color='#64748b')
        for dataset,color in [('sift1m','#2563eb'),('glove25','#16a34a')]:
            n,dim,bytes_per=(1000000,128,132) if dataset=='sift1m' else (1183514,25,100)
            ax.plot([1,4,8],[n*bytes_per/conf(host,t,dataset,1,10)['seconds']/1e9 for t in [1,4,8]],'o--',label=f'{dataset} payload/time',color=color)
        ax.set_xlabel('Worker threads');ax.set_ylabel('Logical GB/s');ax.set_title(host);ax.set_xticks([1,2,4,8]);ax.legend(fontsize=10)
    fig.tight_layout();save(fig,'v4_bandwidth')
    group_lines=['| 机器 | 线程 | 正确性 | 不慢于最快 Faiss | 最小加速比 | 几何平均加速比 |','|---|---:|---:|---:|---:|---:|']
    for r in d['groups']:group_lines.append(f"| {HOST[r['host']]} | {r['threads']} | {r['correct_cases']}/78 | {r['faster_or_equal']}/78 | {r['gain_min']:.3f}× | {r['gain_geomean']:.3f}× |")
    wins=sum(r['faster_or_equal'] for r in d['search']);losers=d['losing_cases'];cal_lines=['| 机器 | 1 线程 | 4 线程 | 8 线程 |','|---|---:|---:|---:|']
    for host in ['local','server']:
        values=[next(r['elapsed_seconds'] for r in d['calibration'] if r['host']==host and r['threads']==t) for t in [1,4,8]];cal_lines.append(f"| {HOST[host]} | "+' | '.join(f'{x:.2f} s' for x in values)+' |')
    application_lines=['| 机器/线程 | 配置 | v4 构建并保存 | v4 映射并复用选择 | Faiss 加载 | Faiss / v4 映射 |','|---|---|---:|---:|---:|---:|']
    for host in ['local','server']:
        for t in [1,4]:
            for c in configs:
                own=app(host,t,*c,'mmap-fixed')['totals']['100'];faiss=app(host,t,*c,'faiss-load')['totals']['100'];raw=app(host,t,*c,'raw-fixed')['totals']['100'];application_lines.append(f"| {HOST[host]}/{t} | {c[0]} Q{c[1]}/K{c[2]} | {raw:.3f} s | {own:.3f} s | {faiss:.3f} s | {faiss/own:.3f}× |")
    scheme_lines=['| 机器 | 配置 | T1 原始构建 | T1 索引映射 | T4 原始构建 | T4 索引映射 |','|---|---|---:|---:|---:|---:|']
    for host in ['local','server']:
        for c in [configs[0],configs[1]]:
            values=[app(host,t,*c,state)['totals']['100'] for t,state in [(1,'raw-fixed'),(1,'mmap-fixed'),(4,'raw-fixed'),(4,'mmap-fixed')]]
            scheme_lines.append(f"| {HOST[host]} | Q{c[1]}/K{c[2]} | "+' | '.join(f'{v:.3f} s' for v in values)+' |')
    validation_lines=['| 机器 | 搜索/索引用例 | SIFTsmall 自研方案检查 | ASan/UBSan | TSan | 新增 Z3 |','|---|---:|---:|---|---|---|']
    for host in ['local','server']:
        entries={r['name']:r['result'] for r in d['validation'] if r['host']==host};it=entries['test-index-final'];sm=entries['test-siftsmall'];fo=entries['formal-final'];validation_lines.append(f"| {HOST[host]} | {it['search_cases']} 搜索 / {it['io_roundtrips']} 往返 | {sm['native_cases']} | 通过 | 通过 | {fo['proofs']} UNSAT + {fo['mutation_counterexamples']} SAT 反例 |")
    lines=['# 面向多核 CPU 的精确向量检索并行化与索引加载优化','','赵信喆　学号：51295903131　《软件系统优化》课程项目　v4','',
           '## 摘要','',f'本项目面向图像描述子和词向量的精确 Top-K 检索，在已有自研单线程实现上，研究索引重新加载和多核执行的成本。我们把紧凑索引保存为可校验的对齐文件，支持普通加载和只读内存映射；使用原生线程池，按查询、数据库或二维组合分配工作；在固定时间预算内测选内核与并行方式，并保存选择。双机 1、4、8 线程共完成 468 项同资源 Faiss 对比，全部通过正确性检查，其中 {wins} 项耗时不高于本项最快 Faiss 路径。应用实验另完成 {d["application_processes"]} 个独立进程，统计启动后完成 1、10、100 批请求的总时间。代码、三份原始负载、原始计时、形式化检查与一键复现脚本一并提交。','',
           '## 1. 研究问题与意义','',
           '向量检索给定一个向量库和一批查询，为每条查询返回距离最近的 K 个向量。在图像检索中，向量可描述图像局部特征；在词向量检索中，向量用于寻找相近词。本文使用完整 SIFT1M 图像描述子、GloVe25 词向量和 SIFTsmall 小型真实负载，评价全库平方 L2 检索。指标是批处理时间、每秒处理的查询数、索引和进程内存，以及应用启动后的累计完成时间。','',
           '已有 v3 完成流式 Top-K、AoSoA 布局、无损整数索引、AVX2/AVX-512 内核和跨机器校准。它为本版提供了速度较好的单线程基础。新的问题是：进程重启后仍要读取和转换数据库；校准与查询可能重复准备索引；单线程程序也没有使用其余核心。因此本版把工作重点放在准备流程和并行执行，让内核收益进一步体现在完整任务上。','',
           '我们先在两台机器上重新测量九个代表配置，拆分输入读取、索引构建、保存/加载和查询。随后依次实现持久化、多核调度和预算校准。开发查询用于决定方法，正式确认查询在选择冻结后使用。原有 v3 版本、报告和实验记录继续保留。','',
           '## 2. 基础实现与整体结构','',
           '正式检索继续执行自研 C++ 距离与 Top-K 内核。SIFT 的整数坐标按 uint8 保存，8 条向量形成 AoSoA 块，并保留整数范数；GloVe 使用 float32 的 8 路布局。局部结果用定长最大堆保留前 K 项。AVX2 是基础能力，支持 AVX-512 的机器额外开放相应候选。Faiss 仅作为对照程序。','',
           '![v4 结构](figures/v4_architecture.png)','',
           '图 1：索引数据、机器选择和请求执行分别管理。校准使用已准备好的索引，完成后直接进入查询阶段；下一次进程可以加载同一索引文件。','',
           '| 优化层次 | 本版具体改动 | 对应效果 |','|---|---|---|',
           '| 存储与内存 | 对齐索引文件、普通加载、只读 mmap、减少重复转换与复制 | 缩短准备时间，减少额外内存 |',
           '| CPU 并行与调度 | 原生线程池、按查询/数据库/2D 分片、对齐工作区和 K 路合并 | 利用多个核心处理完整检索 |',
           '| 运行时策略 | 候选预算、子批量先验、独立验证和选择缓存 | 控制首次测选成本并适应机器 |','',
           '## 3. 索引保存、加载与复用','',
           '索引文件包含格式版本、N/D、数据布局、数据身份、各段偏移与长度、校验值。数据段按 4096 字节对齐，也满足 SIMD 所需的 64 字节对齐。文件没有存放进程指针。SIFT1M 索引净载荷为 132,000,000 字节，即约 125.89 MiB；范数包含在其中。','',
           '普通加载把已排布好的数据复制到对齐缓冲区；mmap 将文件映射为只读数组，让内核直接访问。两条路径都校验文件头、范围、长度和数据 SHA256。保存时先写临时文件并落盘，再原子替换，已加载的对象持有映射和数据所有者，直到查询结束后释放。','',
           '索引文件与内核选择分别保存。前者描述向量库，后者记录当前 CPU、线程集合、代码和某个 Q/K 的执行方案。准备流程在同一进程里构建或加载索引，再校准并直接处理请求。对照实验也使用 Faiss 的索引保存和读取接口。','',
           '## 4. 原生多核与 2D 任务划分','',
           '线程池由 T−1 个工作线程和调用线程组成，创建放在准备阶段，连续请求复用它。单线程直接调用已有内核。每个工作线程拥有对齐的临时结果和统计区；数据库只读共享，线程间不争用同一个 Top-K 堆。','',
           '查询较多时，按查询划成连续子批，每个线程独立完成自己的查询。切分以 8 或 16 条查询为优先粒度，保留跨查询的向量复用。Q=1 时，改为按数据库分片，各线程扫描一段数据。一般情况使用 T=Tq×Tn：Tq 是查询组数，Tn 是数据库分片数；Tn=1 是纯查询并行，Tq=1 是纯数据库并行。','',
           '每个数据库分片取 min(K, 分片长度) 个局部结果，恢复全局编号后，按“距离、编号”的字典序进行 K 路合并。若全局前 K 的某个元素不在所属分片的局部前 K 中，则该分片至少已有 K 个元素排在它前面，与它属于全局前 K 矛盾。因此局部结果并集包含全部全局前 K，再有序归并即可得到最终结果。','',
           '## 5. 预算校准与选择文件','',
           '校准先测每种可用并行拓扑的代表内核，再扩展候选。多线程组优先借用本机单线程、相近有效子批量 Q_sub 的已验证选择，随后仍在多线程条件下测量。粗筛留下最多两个方案，在两批训练查询上精测；两批均达到 3% 改进门槛时替代粗筛优先方案。最后用另外两批查询核对结果。','',
           '每个配置默认给候选调用 6 秒软预算，已开始的调用和精测轮次完整执行。参考答案、输入读取和独立验证分别记录；因此校准总耗时可以高于候选预算。首次校准额外读取原始向量用于独立核对，选择复用时直接加载已存索引。选择通过验证后原子保存。换 CPU 资源或代码导致身份不匹配时，复现入口重新校准；公开搜索接口本身只负责处理请求。','',
           '![校准时间拆分](figures/v4_calibration.png)','',
           '图 2：26 配置校准的候选调用、参考与检查、准备及其他时间。各阶段来自本轮实际记录。','',*cal_lines,'',
           '## 6. 实验设计','',
           '| 负载 | 数据库规模 | 作用 |','|---|---|---|','| SIFT1M | 1,000,000×128，整数坐标 | 正式性能主负载，19 个 Q/K 配置 |','| GloVe25 | 1,183,514×25，归一化后 float32 | 正式性能主负载，7 个 Q/K 配置 |','| SIFTsmall | 10,000×128 | 实际负载回归、候选和尾部检查 |','',
           'Q 是一次调用中的查询条数，K 是每条查询返回的邻居个数。正式范围覆盖 Q=1/2/4/8/32/128/256 和 K=1/5/10/50/100/1000 的既定组合。每配置有三批独立确认查询，每批随机交错测量七次并取中位数。每机每线程组共 78 项。','',
           '本机为 Core Ultra 9 275HX / WSL，使用 CPU 0、0–3、0–7；服务器为 Xeon Gold 6133 / Linux，使用同一 NUMA 节点内 CPU 19、16–19、12–19。正式线程组为 1、4、8。自研与 Faiss 使用相同 CPU 集合和线程预算，关闭嵌套活动 OpenMP 团队。实际线程设置和独立线程活动核验随记录保存。','',
           'Faiss 对照包括当前库默认路径、direct 阈值路径、BLAS 阈值路径；SIFT 还包括精确 SQ8 direct。汇总以每项最快适用 Faiss 路径为比较对象。该轮默认 BLAS 在本机识别为 Prescott，在服务器为 SkylakeX。T=1 同轮重新运行 v3，使用原来身份匹配的已验证选择。','',
           '应用实验为四个代表配置，每种准备状态各启动三个新进程。父进程从启动子进程前计时，记录完成 1、10、100 批的累计时间，包含导入、读取、建库或加载、选择检查或校准，以及搜索。双方都测首次构建保存和已有索引加载。应用首次校准组在当前索引对象中安装选择并连续查询；选择文件的原子写入在独立校准入口中计时。','',
           '本轮校准和应用实验使用已准备的独立参考缓存；首次校准表示尚无该资源配置的内核选择。每次搜索仍真实扫描数据库。新目录复现会生成自己的验证参考，耗时保存在校准的 oracle 阶段，软件安装与编译也单独记录。','',
           '## 7. 搜索结果与线程扩展','',*group_lines,'',
           f'468 项均通过正确性检查，其中 {wins} 项不慢于最快 Faiss。加速比定义为 Faiss 耗时除以自研耗时，大于 1 表示自研更快。完整逐项表见 experiments/v4/summary/search_all_468.csv。','',
           '![线程扩展](figures/v4_scaling.png)','',
           '图 3：相对于本版单线程的加速比。大批次可以让多个线程独立处理不同查询组；小批次采用数据库分片，收益同时受到共享访存、调度和合并成本影响。选择器按 Q/K 和资源条件测量这些方案。','',
           '| 同轮单线程对照 | v3/v4 几何平均 | v3/v4 最小值 |','|---|---:|---:|',
           *[f"| {HOST[h]} | {d['v3_same_round'][h]['gain_geomean']:.3f}× | {d['v3_same_round'][h]['gain_min']:.3f}× |" for h in ['local','server']],'',
           '这组表把线程数固定为 1，单独检查新版加载布局和公开接口对原有基础的影响。多线程结果另按相同资源与 Faiss 对比。','',
           '## 8. 完整应用时间与组合消融','',
           '下表给出完成 100 批请求的父进程总时间，每个数值为三个新进程的中位数。原始构建组包含保存新索引的成本，映射组包含文件完整性检查和选择读取；Faiss 加载组也从磁盘读取预建索引。','',*application_lines,'',
           '![应用总时间](figures/v4_application.png)','',
           '图 4：4 线程下的累计应用时间，包含启动和全部准备。短任务更容易受到索引准备影响，持续请求则逐渐由搜索成本主导。','',
           '为了分别观察存储与并行两层的作用，在相同 SIFT 配置上组合 1/4 线程和原始构建/索引映射：','',*scheme_lines,'',
           '对应的首次校准、已有选择、普通复制加载、内存持续复用和 1/10 批请求数据保留在应用记录中。应用阶段按实际发生的准备过程计费，校准完成后直接复用该内存索引。','',
           '## 9. 访存与性能解释','',
           '紧凑整数索引减少每次扫描涉及的数据，查询分组则让多条查询复用一批向量。单查询按数据库分片时，多核共同扫描同一个总数据量；线程数增加后，核心共享的访存能力和固定开销会限制继续加速。大批次按查询划分还能利用独立计算，因此两类工作量的扩展曲线不同。','',
           '![逻辑访问率与流式参考](figures/v4_bandwidth.png)','',
           '图 6：Q1/K10 的索引载荷/请求时间，与三份 128 MiB 数组的流式 triad 参考测量。前者是检索的逻辑扫描率，后者按两读一写计算。两条曲线用于配合线程扩展判断访存与计算的相对影响。分片计时另保存局部扫描与 Top-K 合计、最终合并和调用剩余开销。','',
           '## 10. 与相关工作的关系','',
           'Faiss 是成熟的向量检索库，提供精确 Flat、量化索引和多线程执行。本文选择其精确路径作同轮对照，其中 SIFT 的 SQ8 direct 与我们的字节表示对应相同的整数坐标。双方的保存与加载也分别使用各自正常接口。','',
           '本文的基础是已有自研流式 Top-K 和 SIMD 扫描。v4 的新增工作在于把这套实现扩展为可保存、可加载、可多核调度和可预算校准的检索流程，并通过双机、固定资源、独立查询和完整应用时间检验效果。历史 v3 四组 312 项和本轮 468 项分别归档。','',
           '## 11. 正确性、形式化与复现','',*validation_lines,'',
           '新增三组规约分别检查文件头偏移和对齐边界、分片区间及尾块、局部 Top-K 包含全局 Top-K；故意修改偏移检查、尾部划分和并列规则时，Z3 给出反例。数学证明与实际程序检查结合：原生实现另做 ASan/UBSan 和 TSan，公开接口检查截断文件、损坏校验、加载往返、关闭对象、选择失效和并发调用。','',
           '完整提交包包含三份原始负载、源码、环境清单、原始/中间/结果数据和图表脚本。运行 bash reproduce.sh --quick 完成快速验收，运行 bash reproduce.sh 在新机器校准并执行完整 Faiss 对比，增加 --extended 运行应用实验。每次生成本机 PDF、逐步命令、退出码和 SUCCESS.json。','',
           'AI 辅助参与方案讨论、实现、实验组织、错误修正和排版；所有性能数字来自实际运行记录。程序复现使用本地软件，无需在线 AI、模型权重或密钥。课程要求与提交材料逐项列在 COURSE_CHECKLIST.md。','',
           '## 12. 结论','',
           '本版把已有的自研单线程精确检索扩展到多核，并把索引准备结果持久化。存储与内存层减少重启后的准备工作，CPU 并行与调度层降低请求处理时间，预算校准帮助不同机器为既定工作量选择方案。实验同时保留查询速度和完整应用时间，使每项优化的作用可以分别核对。','',
           '<!-- pagebreak -->','','## 参考资料','',
           '1. Faiss 官方：[Threads and asynchronous calls](https://github.com/facebookresearch/faiss/wiki/Threads-and-asynchronous-calls)；[Index IO, cloning and hyper parameter tuning](https://github.com/facebookresearch/faiss/wiki/Index-IO%2C-cloning-and-hyper-parameter-tuning)。','2. Faiss 1.15.1 源码：[faiss/utils/distances.cpp](https://github.com/facebookresearch/faiss/blob/v1.15.1/faiss/utils/distances.cpp)。','3. Jégou, Douze, Schmid. Product Quantization for Nearest Neighbor Search. IEEE TPAMI, 2011。SIFT/TEXMEX 基准来源与镜像说明见 DATA_SOURCES.md。','4. Pennington, Socher, Manning. [GloVe: Global Vectors for Word Representation](https://aclanthology.org/D14-1162/). EMNLP, 2014。GloVe25 使用 ANN-Benchmarks 的切分并按包内脚本归一化。','5. 本项目 v3 原始记录及用户修订的 v4 实施方案；详见 history/v3-course/、experiments/v3/evidence/ 和 experiments/v4/PLAN.md。','',
           '## 补充','',
           '性能对应两台实测机器、指定 CPU 集合和已测配置；换机后复现入口重新测选并与本机 Faiss 对照。自研 SIFT 距离和编号严格一致，Faiss 的等距候选可交换编号，但重算距离须逐名次一致；GloVe 沿用存储 float32 向量的距离与排名误差规则。形式化结论对应脚本中的模型，实际 C++ 另由参考结果和 sanitizer 检查。逻辑扫描率与 triad 参考不是 DRAM 硬件计数器，本文没有据此宣称完整硬件 Roofline 上界；PMU、服务队列/P99、跨 NUMA、VNNI 和浮点 FMA 新内核留作后续工作。操作系统页缓存保持自然状态。查询时间、首次部署、首次校准和选择复用分别计时，七次短批记录用于中位数和波动分析。','']
    if losers:
        at=lines.index('## 8. 完整应用时间与组合消融');block=['本轮较慢项如下，全部原始值保留：','','| 机器/线程 | 配置/批次 | Faiss / v4 |','|---|---|---:|']
        block += [f"| {HOST[r['host']]}/{r['threads']} | {r['dataset']} Q{r['nq']}/K{r['k']} B{r['batch']} | {r['gain']:.3f}× |" for r in losers]
        lines[at:at]=block+['']
    # Additional analyses use the same completed records, without selecting new kernels.
    def insert_before(heading,block):
        at=lines.index(heading);lines[at:at]=block+['']
    old_app=app('server',1,'sift1m',1,10,'v3-fixed');mapped_app=app('server',1,'sift1m',1,10,'mmap-fixed');faiss_app=app('server',1,'sift1m',1,10,'faiss-load');first_app=app('server',1,'sift1m',1,10,'load-calibrate')
    insert_before('![应用总时间](figures/v4_application.png)',[
        f"服务器 SIFT Q1/K10、单线程是本版重点观察的短任务。完成 100 批请求时，同轮 v3 为 {old_app['totals']['100']:.3f} 秒，新版映射并复用选择为 {mapped_app['totals']['100']:.3f} 秒，Faiss 加载为 {faiss_app['totals']['100']:.3f} 秒。新版相对 v3 的总时间减少 {(1-mapped_app['totals']['100']/old_app['totals']['100'])*100:.1f}%。",
        '',f"请求数也会改变比较结果：只完成 1 批时，新版映射为 {mapped_app['totals']['1']:.3f} 秒，Faiss 加载为 {faiss_app['totals']['1']:.3f} 秒；需要首次校准时，新版完成 100 批共 {first_app['totals']['100']:.3f} 秒。保存索引与选择适合重复使用，首次校准成本则需要后续请求逐步摊销。"])
    initial=['### 1.1 准备阶段的实测依据','','| 机器 | 负载 | 原始读取 | v3 索引构建 |','|---|---|---:|---:|']
    for r in d['e0']:initial.append(f"| {HOST[r['host']]} | {r['dataset']} | {r['read_seconds']:.3f} s | {r['build_seconds']:.3f} s |")
    initial+=['','这是开发开始时的阶段测量，索引构建包含自研布局与身份检查。它说明短任务除了搜索，还要支付读取和准备成本，因此先实现持久化与同进程复用，再扩展线程数。重复应用实验在第 8 节核对这些改动的实际收益。']
    insert_before('## 2. 基础实现与整体结构',initial)
    costs=['### 5.1 与原校准流程的同轮比较','','下表固定单线程，对 SIFT Q1/K10、Q128/K100 和 GloVe Q1/K10、Q128/K10 四个配置，交替启动三个新进程。原版使用已发布的 halving 策略；新版使用持久索引和预算策略。父进程总时间包含准备，内部阶段另存。每次选择冻结后，再用独立确认查询测五次公开调用。','','| 机器 | v3 四配置总时间 | v4 四配置总时间 | 总时间缩短倍数 | 确认查询 v3/v4 几何平均 |','|---|---:|---:|---:|---:|']
    for r in d['calibration_comparisons']:
        old=statistics.median(x['wall_seconds'] for x in r['rows'] if x['version']=='v3');new=statistics.median(x['wall_seconds'] for x in r['rows'] if x['version']=='v4');quality=math.exp(statistics.mean(math.log(x['gain']) for x in r['confirmation']['rows']))
        costs.append(f"| {HOST[r['host']]} | {old:.2f} s | {new:.2f} s | {old/new:.2f}× | {quality:.3f}× |")
    costs+=['','这组对照评价准备与选择流程的组合变化。candidate、oracle、validation 等独立计时和每次选择保存在 calibration-comparison 目录，便于区分候选测量与其他开销。']
    insert_before('## 6. 实验设计',costs)
    throughput=['### 7.1 代表配置的延迟和吞吐','','| 机器 | 配置 | 线程 | 毫秒/批 | 查询/秒 | 相对 T1 加速 | 扩展效率 |','|---|---|---:|---:|---:|---:|---:|']
    for host in ['local','server']:
        for dataset,nq,k in [('sift1m',1,10),('sift1m',128,100)]:
            for t in [1,4,8]:
                r=conf(host,t,dataset,nq,k);throughput.append(f"| {HOST[host]} | SIFT Q{nq}/K{k} | {t} | {r['seconds']*1000:.3f} | {r['queries_per_second']:.1f} | {r['speedup_from_t1']:.2f}× | {100*r['parallel_efficiency']:.1f}% |")
    throughput+=['','这里先取每批七次调用的中位数，再对三批确认查询取中位数。全部 468 项的七次最小/最大值随 summary/results.json 保存；几何平均加速比仍按逐项对应的两方中位数计算。']
    if d['single_thread_regressions']:
        throughput+=['','### 7.2 单线程变化的复查','','同轮比较中，下列配置按三批结果的中位比值计算，新版比 v3 多用 3% 以上时间。复查保持原内核与选择文件，另外使用开发查询交错测量 v3、新版内存构建和新版映射加载。正式结果保留原值。','','| 机器 | 配置 | v4 相对 v3 增加时间 |','|---|---|---:|']
        for r in d['single_thread_regressions']:throughput.append(f"| {HOST[r['host']]} | {r['dataset']} Q{r['nq']}/K{r['k']} | {r['slowdown_percent']:.2f}% |")
        throughput+=['','| 复查机器 | 配置 | v3/v4 内存构建 | v3/v4 映射加载 |','|---|---|---:|---:|']
        for recheck in d['single_thread_rechecks']:
            for k in sorted(set(r['k'] for r in recheck['rows'])):
                rows=[r for r in recheck['rows'] if r['k']==k]
                throughput.append(f"| {HOST[recheck['host']]} | SIFT Q8/K{k} | {statistics.median(r['gain_owned'] for r in rows):.3f}× | {statistics.median(r['gain_mapped'] for r in rows):.3f}× |")
        throughput+=['','本版继续保留原 v3 的单线程入口和记录。新增收益主要来自索引复用与多核执行，单线程逐项变化一并展示。']
    insert_before('## 8. 完整应用时间与组合消融',throughput)
    startup=['### 8.1 准备成本、内存与请求数','','| 机器 | SIFT Q1/K10，T4 状态 | 父进程准备 | 稳态 RSS | 1 批总时间 | 10 批 | 100 批 |','|---|---|---:|---:|---:|---:|---:|']
    labels={'raw-fixed':'构建并保存+已有选择','copy-fixed':'复制加载+已有选择','mmap-fixed':'映射+已有选择','load-calibrate':'映射+首次校准','faiss-load':'Faiss 加载'}
    for host in ['local','server']:
        for state in labels:
            r=app(host,4,'sift1m',1,10,state);startup.append(f"| {HOST[host]} | {labels[state]} | {r['parent_preparation_seconds']:.3f} s | {r['steady_rss_kib']/1024:.1f} MiB | "+' | '.join(f"{r['totals'][str(b)]:.3f} s" for b in [1,10,100])+' |')
    fig,axes=plt.subplots(1,2,figsize=(10.5,4.1))
    for ax,host in zip(axes,['local','server']):
        states=['raw-fixed','copy-fixed','mmap-fixed','faiss-load'];bottom=np.zeros(4)
        for name,keys,color in [('Read vectors',['queries_read','database_read'],'#94a3b8'),('Build / load',['index_build','index_load'],'#2563eb'),('Save',['index_save'],'#16a34a'),('Import / checks / other',None,'#f59e0b')]:
            values=[]
            for state in states:
                r=app(host,4,'sift1m',1,10,state)
                included=sum(r['stages'].get(k,0) for k in ['queries_read','database_read','index_build','index_load','index_save'])
                values.append(sum(r['stages'].get(k,0) for k in keys) if keys else r['parent_preparation_seconds']-included)
            ax.bar(range(4),values,bottom=bottom,label=name,color=color);bottom+=values
        ax.set_xticks(range(4),['build+save','copy load','mmap load','Faiss load'],rotation=20,ha='right');ax.set_ylabel('Preparation seconds');ax.set_title(f'{host} / SIFT Q1 T4');ax.legend(fontsize=10)
    fig.tight_layout();save(fig,'v4_preparation')
    startup+=['','父进程准备时间用首批完成时间减去首批搜索时间，包含解释器和导入。RSS 在准备完成后读取；文件映射、库和线程工作区也计入进程观测。三次新进程的范围与全部阶段值另存，未清理操作系统文件缓存。','','![准备时间拆分](figures/v4_preparation.png)','','图 5：SIFT Q1/K10、4 线程的准备时间。已有选择的各状态分别统计读取、构建或加载、保存和其他时间。','',
              '### 8.2 准备成本何时收回','','对首次校准状态，以“相对 Faiss 多付出的准备时间 ÷ 每批节省时间”估算收回成本所需的批数；再列出本轮 1、10、100 批检查点的实际胜负。分母不为正时直接记为未形成持续查询优势。','','| 机器/T4 | 配置 | 估计批数 | 已测检查点中首次不慢于 Faiss |','|---|---|---:|---|']
    for host in ['local','server']:
        for c in configs:
            own=app(host,4,*c,'load-calibrate');ref=app(host,4,*c,'faiss-load');saving=ref['steady_batch_seconds']-own['steady_batch_seconds'];extra=own['parent_preparation_seconds']-ref['parent_preparation_seconds'];estimate=str(math.ceil(max(0,extra)/saving)) if saving>0 else '未形成';measured=next((str(b)+' 批' for b in [1,10,100] if own['totals'][str(b)]<=ref['totals'][str(b)]),'100 批内尚未收回')
            startup.append(f"| {HOST[host]} | {c[0]} Q{c[1]}/K{c[2]} | {estimate} | {measured} |")
    insert_before('## 9. 访存与性能解释',startup)
    fig,axes=plt.subplots(1,2,figsize=(10.5,4.2));intensities=np.linspace(.1,3.2,100)
    for ax,host in zip(axes,['local','server']):
        for t,color in [(1,'#94a3b8'),(4,'#2563eb'),(8,'#ea580c')]:
            bw=next(r['logical_gbps'] for r in d['bandwidth'] if r['host']==host and r['threads']==t);ax.plot(intensities,bw*intensities,color=color,label=f'T{t} triad reference')
            for dataset,n,dim,bpv,marker in [('sift1m',1000000,128,132,'o'),('glove25',1183514,25,100,'s')]:
                ax.scatter([3*dim/bpv],[3*n*dim/conf(host,t,dataset,1,10)['seconds']/1e9],color=color,marker=marker,s=45)
        ax.set_title(host);ax.set_xlabel('Distance-equivalent operations /\npayload byte');ax.set_ylabel('Distance-equivalent Gop/s');ax.legend(fontsize=10)
    fig.tight_layout();save(fig,'v4_bandwidth_roofline')
    memory=['### 9.1 带宽侧的简化 Roofline 模型','','为了把访存体积和处理速度放到同一张图，取 Q1 的等效平方差工作量 O=3ND，逻辑输入字节 B=SIFT 的 132N 或 GloVe 的 100N。计算强度 I=O/B；按 triad 逻辑带宽 W 作参考线 P=W×I，检索实测点为 P=O/t。这里的等效运算数是统一的工作量刻度，实际整数内积与浮点指令数不同。','',
            '![带宽侧简化模型](figures/v4_bandwidth_roofline.png)','',
            '图 7：圆点为 SIFT Q1/K10，方点为 GloVe Q1/K10，颜色对应线程数。图中绘制同资源流式测试的带宽参考线。检索只读、triad 两读一写，缓存和写分配也不同，因此点在线上方时表示两类访问模型不同。模型用于解释扩展趋势，补充说明中列出其适用范围。','',
            '### 9.2 并行开销拆分','','下表在开发查询上固定已经选定的内核，记录七次调用的阶段中位数。局部扫描包括距离计算、Top-K 和编号还原；余量包括检查、分配、派发和同步，多个线程的扫描计时彼此重叠。','','| 机器/线程 | SIFT 配置 | Tq×Tn | 总计 ms | 最慢扫描 ms | 合并 ms | 余量 ms |','|---|---|---|---:|---:|---:|---:|']
    for r in d['decomposition']:
        if not r['selected'] or r['dataset']!='sift1m' or (r['nq'],r['k']) not in [(1,10),(128,100)]:continue
        vals=[statistics.median(v[key] for v in r['raw'])*1000 for key in ['wall_seconds','scan_max','merge','remainder_seconds']]
        memory.append(f"| {HOST[r['host']]}/{r['threads']} | Q{r['nq']}/K{r['k']} | {r['plan'][1]}×{r['plan'][2]} | "+' | '.join(f'{v:.3f}' for v in vals)+' |')
    insert_before('## 10. 与相关工作的关系',memory)
    stem='51295903131_赵信喆_系统优化课程报告';(a.report/(stem+'.md')).write_text('\n'.join(lines).replace('−','-').replace('–','-'),encoding='utf-8')
    headline=f'双机 1/4/8 线程共 468 项全部正确，{wins}/468 项不慢于最快适用 Faiss；应用实验含 {d["application_processes"]} 个独立进程。'
    readme=['# 面向多核 CPU 的精确向量检索并行化与索引加载优化（v4）','','赵信喆（51295903131）｜软件系统优化课程项目｜v4.0-course','',
            '在已有自研 AVX2/AVX-512 内核上增加可复用索引、原生多核调度和预算校准。真实负载为 SIFT1M、GloVe25 和 SIFTsmall，Faiss 用于同轮对照。','',
            '## 完整复现','', '从 [Release 下载页](https://github.com/KINGJIJI0115/cpu-exact-vector-search/releases) 下载附件 **cpu-exact-vector-search-v4.0-course-full.zip**，三份原始负载均在包内。GitHub 自动生成的 Source code ZIP 不含原始负载。','',
            '```bash','python3 verify_bundle.py','python3 tools/verify_workloads.py','bash reproduce.sh --quick','bash reproduce.sh','```','',
            '需要 x86-64 Linux/Ubuntu WSL、AVX2/FMA。首次安装缺失软件需要联网，数据准备从包内读取。完整入口在当前机器上校准或复用 26 配置，按可用的 1/4/8 线程组各执行 78 项 Faiss 对照，并生成本机 PDF。用 --cpus 和 --threads 指定资源，--extended 增加应用实验。','',
            '## 主要结果','',headline,'','本轮使用安装库的默认 BLAS 架构：本机 Prescott，服务器 SkylakeX；表中取各项适用 Faiss 路径的最快值。v3 的固定 Haswell 对照保留在历史结果中。','',*group_lines,'','![线程扩展](report/figures/v4_scaling.png)','',
            '## 优化内容','', '1. 存储与内存：对齐索引文件、SHA256 校验、普通加载和只读 mmap，校准后直接复用同一个内存索引。','2. CPU 并行与调度：原生线程池、查询/数据库/2D 分片、局部 Top-K 和 K 路合并。','3. 运行时选择：候选软预算、单线程子批先验、独立验证和机器/资源绑定的选择缓存。','',
            '![整体结构](report/figures/v4_architecture.png)','',
            '## 阅读与复现材料','', '[课程报告 PDF](report/51295903131_赵信喆_系统优化课程报告.pdf) · [报告源码](report/51295903131_赵信喆_系统优化课程报告.md) · [课程要求对照](COURSE_CHECKLIST.md) · [复现指南](REPRODUCE_V4.md) · [实验方法](experiments/v4/METHOD.md) · [证据索引](docs/V4_EVIDENCE_INDEX.md) · [数据来源](DATA_SOURCES.md) · [AI 辅助](AI_ASSISTANCE_FINAL.md)','',
            'v3 代码、记录和执行入口继续保留。当前根目录 reproduce.sh 使用 v4；历史版本用 reproduce_v3.sh、reproduce_v2.sh。源码仓库可通过 tools/import_release_data.py 从完整 Release ZIP 导入同一份数据。','',
            '补充：结果按机器、线程和配置分别列出，完整逐项数据包含所有较慢项。新机器会重新选择方案并执行 Faiss 对照；查询时间、索引准备与应用总时间分开报告。','']
    (ROOT/'README.md').write_text('\n'.join(readme),encoding='utf-8')
    sources=dict(summary=str(a.summary.relative_to(ROOT)) if a.summary.is_relative_to(ROOT) else str(a.summary),figures=['v4_architecture','v4_scaling','v4_application','v4_calibration','v4_bandwidth','v4_bandwidth_roofline','v4_preparation'],search_cases=468,application_processes=d['application_processes'])
    (figures/'v4_sources.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='passed',report=str(a.report/(stem+'.md')),figures=7),ensure_ascii=False))
if __name__=='__main__':main()
