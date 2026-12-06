# v3 本地打包与验收

课程默认入口为根目录 `reproduce.sh`。源码、报告和实验记录在 Git 仓库中，完整 Release ZIP 另外保留三个原始负载，以及早期完整包中的历史材料。两个入口使用相同的 v3 搜索实现。

## 重建完整包

发布维护者在干净的发布提交上执行以下步骤。普通复现者直接下载完整 ZIP，按 `REPRODUCE.md` 操作即可。

1. 核对 `git status` 和 `python3 verify_bundle.py`，确认工作文件与清单一致。
2. 使用保存的 v2 完整提交包作为数据与历史材料来源。构建脚本先验证原清单，再覆盖当前 Git 跟踪文件，最后生成新清单。

```bash
python3 packaging/build_v3_release.py \
  --base-zip /path/to/v2-full.zip \
  --stage /path/to/new-staging-directory \
  --output /path/to/cpu-exact-vector-search-v3.0-course-full.zip
```

`PACKAGE_BUILD.json` 保存输入 ZIP 哈希、源码提交、源码清单哈希和默认入口。构建不修改原 ZIP，也不运行性能实验。

## 独立解压验收

```bash
python3 packaging/accept_v3_release.py \
  --archive /path/to/cpu-exact-vector-search-v3.0-course-full.zip \
  --workdir /path/to/new-extraction-directory \
  --out /path/to/new-validation-directory \
  --cpu 0
```

工作目录和输出目录必须是新路径。`--cpu` 指定当前允许使用的逻辑 CPU；可选 `--wheel-cache /path/to/wheels` 使用数值依赖的软件包缓存，仍安装到新解压目录内独立的 `.deps`。

验收依次检查包内文件、原始负载、导入工具，运行默认快速入口与环境检查；禁用联网后准备三个负载，核对八个生成文件；再用完整数据库实际校准两个配置、复用两项选择，运行自研和 Faiss 的四个短应用进程，最后复查原始文件清单。成功时写出 `SUBMISSION_VERIFIED.json`，记录所验 ZIP 的 SHA256，并保留每步日志。

验收材料单独作为 `v3-validation.zip` 附件，避免为了加入验收记录而再次改动已验收的 ZIP。`SHA256SUMS.txt` 列出所有 Release 附件的哈希。独立报告 PDF 与完整包中的报告保持相同字节。

补充：这组检查验证发布包的安装、数据、入口和结果正确性。正式性能结果来自已归档的双机完整实验；验收中的短运行耗时不替代正式比较数据。完整入口的 78 项比较由老师按默认命令在其机器执行。
