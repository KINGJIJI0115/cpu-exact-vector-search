"""Prepare local release attachments and Chinese handoff after independent acceptance."""
import argparse,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as fp:
        for block in iter(lambda:fp.read(1048576),b''):h.update(block)
    return h.hexdigest()
def write(p,text):Path(p).write_text(text,encoding='utf-8')

def main():
    ap=argparse.ArgumentParser()
    for name in ['archive','acceptance','submission','publication','source-record']:ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();verification=json.loads((a.acceptance/'SUBMISSION_VERIFIED.json').read_text());assert verification['status']=='passed' and sha(a.archive)==verification['archive_sha256']
    s=json.loads((ROOT/'experiments/v4/summary/results.json').read_text());assert s['status']=='passed' and len(s['search'])==468
    source=json.loads(a.source_record.read_text(encoding='utf-8-sig'));assets=a.publication/'release-assets';assets.mkdir(parents=True,exist_ok=False);a.submission.mkdir(parents=True,exist_ok=False)
    report=ROOT/'report/51295903131_赵信喆_系统优化课程报告.pdf'
    for original,target in [(a.archive,assets/'cpu-exact-vector-search-v4.0-course-full.zip'),(report,assets/'51295903131_ZhaoXinzhe_Report_v4.pdf'),(ROOT/'COURSE_CHECKLIST.pdf',assets/'Course_Checklist_v4.pdf')]:shutil.copy2(original,target)
    shutil.copytree(a.acceptance,assets/'independent-acceptance')
    shutil.copy2(a.archive,a.submission/'51295903131_赵信喆_系统优化完整提交包_v4.zip');shutil.copy2(report,a.submission/'51295903131_赵信喆_系统优化课程报告_v4.pdf');shutil.copy2(ROOT/'COURSE_CHECKLIST.pdf',a.submission/'课程要求对照_v4.pdf');shutil.copytree(a.acceptance,a.submission/'独立解压验收')
    shutil.make_archive(str(assets/'v4-independent-acceptance'),'zip',root_dir=assets/'independent-acceptance')
    # Keep the readable acceptance folder and its ZIP; upload only the top-level files.
    asset_hashes={p.name:sha(p) for p in sorted(assets.iterdir()) if p.is_file()}
    write(assets/'SHA256SUMS.txt',''.join(f'{value}  {name}\n' for name,value in asset_hashes.items()))
    wins=sum(r['faster_or_equal'] for r in s['search']);table=['| 机器 | 线程 | 正确性 | 不慢于最快 Faiss | 几何平均加速比 |','|---|---:|---:|---:|---:|']
    names={'local':'本机 WSL','server':'学校服务器'}
    for r in s['groups']:table.append(f"| {names[r['host']]} | {r['threads']} | 78/78 | {r['faster_or_equal']}/78 | {r['gain_geomean']:.3f}× |")
    notes=['# v4.0-course：多核精确检索与索引加载优化','',f"源码提交：`{source['commit']}`。完整包中的 PACKAGE_BUILD.json 记录同一提交。",'',
           '在 v3 自研 AVX2/AVX-512 距离和 Top-K 基础上，增加对齐索引文件、普通加载与只读 mmap、原生线程池、查询/数据库/2D 分片、K 路合并和预算校准。','',
           f'双机 1/4/8 线程的 468 项比较全部正确，其中 {wins} 项不慢于该项最快适用 Faiss 路径；另有 {s["application_processes"]} 个独立应用进程记录启动后完成 1/10/100 批的时间。','',*table,'',
           '本轮使用默认 BLAS：本机 Prescott，服务器 SkylakeX。单线程同轮重新运行 v3，原有四组 312 项历史证据继续保留。','',
           '## 下载与运行','','下载 cpu-exact-vector-search-v4.0-course-full.zip，内含三份原始负载。GitHub 的自动 Source code ZIP 不含这些数据。','',
           '```bash','python3 verify_bundle.py','python3 tools/verify_workloads.py','bash reproduce.sh --quick','bash reproduce.sh','```','',
           '使用 x86-64 Linux/Ubuntu WSL、AVX2/FMA 和 Python 3.10+。首次安装缺失软件需要网络；数据准备读取包内负载。通过 --cpus、--threads 指定自己的 CPU 资源；--extended 补充完整应用实验。','',
           '## 验收与材料','','完整 ZIP 已独立解压，使用新依赖目录与新选择文件跑通快速入口；三份负载在禁用数据下载的条件下完成准备，另做两配置校准、复用和真实 Faiss 对照。PDF、源码、环境、原始计时、Z3 以及 ASan/UBSan/TSan 记录全部提供。验收附件记录对应 ZIP 的 SHA256。','',
           '补充：性能按机器、线程和已测配置分别报告。新机器重新校准并测量自己的 Faiss；搜索时间与应用总时间分开展示。旧 v3 提交目录、标签与 Release 保留。','']
    write(a.publication/'RELEASE_NOTES.md','\n'.join(notes));write(a.submission/'本版内容与提交指引.md','\n'.join(notes).replace('下载 cpu-exact-vector-search-v4.0-course-full.zip','使用本目录 51295903131_赵信喆_系统优化完整提交包_v4.zip'))
    instructions='''# GitHub 发布步骤（已准备，尚未上传）

`repository/` 是已提交的 v4 源码仓库；`release-assets/` 是完整 Release 附件。旧 v3 保持原样。此目录的整理过程没有执行网络推送或创建线上 Release。

## 1. 查看源码

在 `repository/` 中查看 README、课程报告、REPRODUCE_V4 和 COURSE_CHECKLIST。源码仓库的 MANIFEST 与完整 ZIP 的 MANIFEST 分别校验各自文件。

## 2. 推送代码

在 `repository/` 打开终端，先检查远端变化，再正常推送：

```bash
git status
git fetch origin
git log --oneline --left-right main...origin/main
git push origin main
```

如果远端已有这里没有的新提交，先合并并核对，保留双方内容；不要使用强制推送覆盖旧历史。

## 3. 创建新的公开 Release

使用新标签 `v4.0-course`，目标选择本次已推送的提交。将 `RELEASE_NOTES.md` 作为正文，将 `release-assets/` 顶层所有文件作为附件：完整负载 ZIP、课程报告 PDF、课程要求对照 PDF、独立验收 ZIP、SHA256SUMS.txt。子目录 `independent-acceptance/` 便于本地查阅，线上上传其 ZIP 即可。

## 4. 提交给老师

提供公开仓库与 v4 Release 链接，提醒老师下载完整负载 ZIP；包内有全部数据，解压后运行根目录 `bash reproduce.sh`。首次可先执行 `bash reproduce.sh --quick` 检查环境和输出链路。

附件哈希与独立解压验收对应当前完整 ZIP；发布时直接上传这些文件即可。
'''
    write(a.publication/'上传步骤.md',instructions)
    record=dict(status='ready_for_review',version='v4.0-course',source_commit=source['commit'],source_manifest_sha256=sha(ROOT/'MANIFEST.json'),archive_sha256=verification['archive_sha256'],assets=asset_hashes,performance_cases=468,application_processes=s['application_processes'],acceptance='passed',uploaded=False)
    write(a.publication/'PUBLICATION_READY.json',json.dumps(record,ensure_ascii=False,indent=2)+'\n');write(a.submission/'SUBMISSION_READY.json',json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(record,ensure_ascii=False))

if __name__=='__main__':main()
