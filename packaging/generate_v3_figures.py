#!/usr/bin/env python3
"""Generate unified 300 DPI Chinese academic overview figures for the v3 course report
directly from archived experimental records.

Usage:
  python3 packaging/generate_v3_figures.py
"""
from pathlib import Path
import csv
import json
import math
import statistics

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'report' / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

NAVY = '#1e3a5f'
BLUE = '#2563eb'
TEAL = '#0d9488'
AMBER = '#d97706'
RED = '#dc2626'
PURPLE = '#7c3aed'
SLATE = '#475569'
GRAY = '#94a3b8'


def configure_style():
    font_candidates = [
        '/mnt/c/Windows/Fonts/msyh.ttc',
        'C:/Windows/Fonts/msyh.ttc',
        '/mnt/c/Windows/Fonts/simhei.ttf',
        'C:/Windows/Fonts/simhei.ttf',
        '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
        '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    ]
    zh_font = 'DejaVu Sans'
    for fp in font_candidates:
        if Path(fp).exists():
            font_manager.fontManager.addfont(fp)
            zh_font = font_manager.FontProperties(fname=fp).get_name()
            break

    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': [zh_font, 'DejaVu Sans'],
        'axes.unicode_minus': False,
        'axes.edgecolor': '#334155',
        'axes.linewidth': 0.95,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'grid.color': '#cbd5e1',
        'grid.linestyle': '--',
        'grid.linewidth': 0.6,
        'figure.facecolor': 'white',
        'axes.facecolor': 'white',
        'savefig.dpi': 300,
        'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.12,
    })


def draw_box(ax, x, y, w, h, title, desc, bg, edge, title_color=None, fontsize_t=9.3, fontsize_d=7.85):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle='round,pad=0.06,rounding_size=0.18',
        facecolor=bg, edgecolor=edge, linewidth=1.4,
    )
    ax.add_patch(box)
    ax.text(x + 0.22, y + h - 0.30, title, ha='left', va='top',
            fontsize=fontsize_t, fontweight='bold', color=title_color or edge)
    ax.text(x + 0.22, y + h - 0.70, desc, ha='left', va='top',
            fontsize=fontsize_d, color='#1e293b', linespacing=1.34)


# ---------------------------------------------------------------------------
# Figure 1 (v3): Four-layer v1->v2->v3 architecture + v3 compact & AVX-512 flow
# ---------------------------------------------------------------------------
def make_v3_arch():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.6), gridspec_kw={'width_ratios': [1.05, 1.03]})
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis('off')

    ax1.text(5.0, 9.68, '(a) v1 → v2 → v3 四层软硬件跨层优化演进体系', ha='center', va='center',
             fontsize=11.6, fontweight='bold', color=NAVY)

    layers = [
        ('L4  编译与跨机器运行时自适应层（v1 → v2 → v3）', '#eff6ff', BLUE,
         '• v1/v2：确定性编译、SHA256 指纹复用与 21 模式按机校准\n'
         '• v3：按需单配置校准 + Successive Halving 粗筛 + 同 Q 跨 K 剪枝（降时 55%–60%）'),
        ('L3  指令集与微架构层（AVX2 零 vpsubw → 护栏化 AVX-512）', '#f0fdfa', TEAL,
         '• v1/v2：AVX2 8 通道整数内积（消除全部 512 条 vpsubw，总指令 3010 → 2604）\n'
         '• v3：支持 AVX-512F/BW 时启用 16 通道 8/16 查询核（300–303）+ 32B 循环对齐'),
        ('L2  数据布局与内存缓存层（双布局 614 MiB → 紧凑索引 125.9 MiB）', '#fffbeb', AMBER,
         '• v1/v2：8 路 AoSoA + 64B 对齐 + 预存整数范数 + 自适应分块 {128, 256, 512}\n'
         '• v3：移除 SIFT 浮点副本，支持 uint8/float32 双入口，净载荷降 79.5%，稳态 RSS 降 85%'),
        ('L1  算法与数据结构层', '#fef2f2', RED,
         '• 完整排序 O(N log N) → 流式定长最大堆 O(N log K) + 单次下沉\n'
         '• SIMD 阈值掩码剪枝消除 O(N) 距离写回，距离/ID 字典序确定唯一全序'),
    ]

    ys = [7.55, 5.20, 2.85, 0.45]
    h = 1.72
    for idx, ((title, bg, edge, desc), y) in enumerate(zip(layers, ys)):
        draw_box(ax1, 0.22, y, 9.56, h, title, desc, bg, edge, fontsize_t=9.15, fontsize_d=7.75)
        if idx < len(ys) - 1:
            arr = FancyArrowPatch((5.0, y - 0.04), (5.0, ys[idx + 1] + h + 0.05),
                                  arrowstyle='<|-|>', mutation_scale=11, color=SLATE, linewidth=1.1)
            ax1.add_patch(arr)

    ax2.text(5.0, 9.68, '(b) v3 紧凑整数索引、按需校准与 AVX2/AVX-512 执行流', ha='center', va='center',
             fontsize=11.6, fontweight='bold', color=NAVY)

    steps = [
        (7.92, 1.32, '① 紧凑索引构建（SIFT1M，125.89 MiB）', '#fffbeb', AMBER,
         'uint8 直入（0.164s / 峰值 293 MiB）或 float32 校验转换（0.569s），\n'
         '仅存 8 路 AoSoA 字节块 (122.1 MiB) + 整数范数 (3.81 MiB)，释放原始输入'),
        (6.04, 1.38, '② 按需低开销校准与原子选择缓存', '#eff6ff', BLUE,
         '候选 ≤ 3 直接精测；候选多时两阶段粗筛（>10% 淘汰）+ 同 Q 跨 K 先验复用；\n'
         '写入完成后原子替换选择文件，再次启动 1.74–2.68 s 复用全部 26 配置'),
        (4.02, 1.52, '③ CPUID 护栏分派：AVX2（200–203）与 AVX-512（300–303）', '#f0fdfa', TEAL,
         'Core Ultra 9 选 AVX2 整数内积；Xeon 6133 自动启用 AVX-512 16 通道 16 查询核\n'
         '精确整数恢复 ‖x-q‖² = ‖x‖² + ‖q‖² - 2(x·q) ≤ 8,323,200 < 2²⁴，零舍入误差'),
        (2.12, 1.38, '④ SIMD 阈值掩码 + 流式定长最大堆 + 安全回退', '#fef2f2', RED,
         '仅命中堆顶阈值的候选触发单次下沉；GloVe25 自动走通用浮点 AoSoA；\n'
         '缓存缺失、损坏、CPU 变更或非法输入自动回退有效字节路径或安全拒绝'),
        (0.45, 1.15, '⑤ 六组 Z3 形式化规约（64 项 UNSAT + 4 反例）与 ASan/UBSan', '#f5f3ff', PURPLE,
         '覆盖 Top-K(36)、字节(4)、内积(5)、紧凑分派(4)、AVX-512 映射(8)与注册表(7)，\n'
         '叠加 1,760+432 项 ASan/UBSan 原生内存安全与 312 项双机双 BLAS 验证'),
    ]
    for idx, (y, hh, title, bg, edge, desc) in enumerate(steps):
        draw_box(ax2, 0.22, y, 9.56, hh, title, desc, bg, edge, fontsize_t=8.95, fontsize_d=7.6)
        if idx < len(steps) - 1:
            ny, nh = steps[idx + 1][0], steps[idx + 1][1]
            arr = FancyArrowPatch((5.0, y - 0.04), (5.0, ny + nh + 0.04),
                                  arrowstyle='-|>', mutation_scale=12, color=NAVY, linewidth=1.2)
            ax2.add_patch(arr)

    fig.tight_layout()
    fig.savefig(OUT / 'v3_arch.png')
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 4 (v3): Memory/Build + Calibration Cost Breakdown + 3-Gen Evolution
# ---------------------------------------------------------------------------
def make_v3_memory_calibration():
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.3), gridspec_kw={'width_ratios': [1.18, 1.05, 1.05]})

    # Panel (a): SIFT1M Memory (Payload & Steady RSS) + Build time labels (Local & Server from Round 1/V3 Report)
    ax = axes[0]
    methods = ['v2 原索引', 'v3 紧凑\nfloat32', 'v3 紧凑\nuint8', 'Faiss\nFlat', 'Faiss\nSQ8']
    payload = [614.17, 125.89, 125.89, 488.28, 122.07]
    steady_rss = [1147.20, 172.58, 170.83, 532.67, 166.68]
    peak_rss = [1752.11, 660.68, 292.71, 1020.77, 654.77]
    build_loc = [1.351, 0.569, 0.164, 0.262, 0.122]

    x = np.arange(len(methods))
    w = 0.27
    b1 = ax.bar(x - w, payload, width=w, color=BLUE, label='索引净载荷 (MiB)')
    b2 = ax.bar(x, steady_rss, width=w, color=TEAL, label='稳态常驻 RSS (MiB)')
    b3 = ax.bar(x + w, peak_rss, width=w, color='#cbd5e1', edgecolor=SLATE, linewidth=0.6, label='构建峰值 RSS (MiB)')

    for i, (sr, bl) in enumerate(zip(steady_rss, build_loc)):
        ax.text(x[i], peak_rss[i] + 35, f'建库 {bl:.2f}s', ha='center', va='bottom',
                fontsize=7.3, fontweight='bold', color=NAVY)
    ax.annotate('载荷 -79.5%\n稳态 RSS -85%', xy=(1.5, 195), xytext=(1.5, 1180),
                ha='center', fontsize=7.8, fontweight='bold', color='#0f766e',
                arrowprops=dict(arrowstyle='->', color=TEAL, lw=1.1),
                bbox=dict(boxstyle='round,pad=0.25', facecolor='#f0fdfa', edgecolor=TEAL, lw=0.8))

    ax.set_ylim(0, 2050)
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=8.0)
    ax.set_ylabel('内存占用 (MiB，越低越好)', fontsize=9.0)
    ax.set_title('(a) SIFT1M 内存三口径与建库耗时（本机）', fontsize=9.9, fontweight='bold', color=NAVY, pad=8)
    ax.grid(axis='y', alpha=0.35)
    ax.legend(loc='upper right', fontsize=7.2, frameon=True, facecolor='white', framealpha=0.92)

    # Panel (b): 26-Config Calibration Cost Reduction (v2 full -> v3 policy -> v3 latest + reuse)
    ax = axes[1]
    hosts = ['本机\n275HX', '学校服务器\nXeon 6133']
    v2_cal = [390.37, 1683.59]
    v3_pol = [156.65, 764.24]
    v3_fin = [153.31, 707.10]

    x2 = np.arange(2)
    w2 = 0.25
    ax.bar(x2 - w2, v2_cal, width=w2, color=GRAY, label='v2 完整校准')
    ax.bar(x2, v3_pol, width=w2, color=BLUE, label='v3 快速策略消融')
    ax.bar(x2 + w2, v3_fin, width=w2, color=TEAL, label='v3 最终集成版')

    for i, (old, mid, fin) in enumerate(zip(v2_cal, v3_pol, v3_fin)):
        pct = (1.0 - fin / old) * 100.0
        ax.text(x2[i] - w2, old + 35, f'{old:.0f}s', ha='center', va='bottom', fontsize=7.5, color=SLATE)
        ax.text(x2[i] + w2, fin + 35, f'{fin:.0f}s\n(-{pct:.1f}%)', ha='center', va='bottom',
                fontsize=7.5, fontweight='bold', color='#0f766e')

    ax.text(0.28, 0.62, '选择缓存全部复用：\n本机 1.74s ｜ 服务器 2.68s\n（初测候选训练占 ~80%）',
            transform=ax.transAxes, ha='center', va='top', fontsize=7.4, color=NAVY,
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#eff6ff', edgecolor=BLUE, lw=0.8))

    ax.set_ylim(0, 1980)
    ax.set_xticks(x2)
    ax.set_xticklabels(hosts, fontsize=8.8)
    ax.set_ylabel('完整 26 配置校准耗时 (秒，越低越好)', fontsize=9.0)
    ax.set_title('(b) 26 配置自动校准耗时降幅', fontsize=9.9, fontweight='bold', color=NAVY, pad=8)
    ax.grid(axis='y', alpha=0.35)
    ax.legend(loc='upper left', fontsize=7.4, frameon=True, facecolor='white', framealpha=0.92)

    # Panel (c): 3-Generation Geomean Speedup Evolution (v1 -> v2 -> v3)
    ax = axes[2]
    stages = ['v1 固定\n(Haswell)', 'v1 校准\n(Haswell)', 'v2 AVX2\n(Haswell)', 'v3 最终\n(Haswell)', 'v3 最终\n(默认库)']
    # Local v1 autotune wasn't separately full-78 run, so plot bars cleanly for Server + Local where measured
    srv_vals = [1.307, 1.393, 1.512, 1.712, 1.638]
    loc_x = [0, 2, 3, 4]
    loc_vals = [2.086, 2.488, 2.312, 3.329]

    xs3 = np.arange(len(stages))
    ax.plot(xs3, srv_vals, marker='s', markersize=6.5, linewidth=2.2, color=AMBER, label='服务器 Xeon 6133（57→67→78/78）')
    ax.plot(loc_x, loc_vals, marker='o', markersize=6.5, linewidth=2.2, color=BLUE, label='本机 Core Ultra 9（78/78*）')
    ax.axhline(1.0, color=RED, linestyle='--', linewidth=1.0, alpha=0.8)

    for xi, yi in zip(xs3, srv_vals):
        ax.text(xi, yi - 0.13, f'{yi:.2f}×', ha='center', va='top', fontsize=7.6, fontweight='bold', color='#b45309')
    for xi, yi in zip(loc_x, loc_vals):
        ax.text(xi, yi + 0.14, f'{yi:.2f}×', ha='center', va='bottom', fontsize=7.6, fontweight='bold', color=NAVY)

    ax.set_ylim(0.7, 3.95)
    ax.set_xticks(xs3)
    ax.set_xticklabels(stages, fontsize=7.5)
    ax.set_ylabel('78 项几何平均加速比 (×)', fontsize=9.0)
    ax.set_title('(c) v1 → v2 → v3 三代性能演进', fontsize=9.9, fontweight='bold', color=NAVY, pad=8)
    ax.grid(alpha=0.35)
    ax.legend(loc='upper left', fontsize=7.2, frameon=True, facecolor='white', framealpha=0.92)

    fig.tight_layout()
    fig.savefig(OUT / 'v3_memory_and_calibration.png')
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 5 (v3): All 26 Configs Dual-Host Dual-BLAS (312 cases) from Round 5
# ---------------------------------------------------------------------------
def make_v3_all_configs():
    fig, axes = plt.subplots(2, 1, figsize=(12.8, 7.0), sharex=True)

    specs = [
        ('local', 'round5-local-20261205',
         '(a) 本机 Intel Core Ultra 9 275HX：默认 Prescott 78/78（均 3.329×）｜固定 Haswell 77/78（均 2.312×）',
         '默认 BLAS (Prescott)', '固定 BLAS (Haswell)', 8.2),
        ('server', 'round5-server-20261205',
         '(b) 学校服务器 Intel Xeon Gold 6133（启用 AVX-512）：默认 SkylakeX 78/78（均 1.638×）｜固定 Haswell 78/78（均 1.712×）',
         '默认 BLAS (SkylakeX AVX-512)', '固定 BLAS (Haswell)', 4.25),
    ]

    labels_ref = None
    for ax, (machine, folder, title, lbl_def, lbl_has, ymax) in zip(axes, specs):
        p_def = ROOT / f'experiments/v3/evidence/{folder}/round5/default78/summary.csv'
        p_has = ROOT / f'experiments/v3/evidence/{folder}/round5/Haswell78/summary.csv'
        rows_def = list(csv.DictReader(p_def.open(encoding='utf-8')))
        rows_has = list(csv.DictReader(p_has.open(encoding='utf-8')))

        labels = list(dict.fromkeys(r['label'].rsplit('_b', 1)[0] for r in rows_def))
        labels_ref = labels

        def agg(rows):
            vals = [[float(r['best_faiss_ms']) / float(r['custom_ms']) for r in rows if r['label'].rsplit('_b', 1)[0] == s] for s in labels]
            mid = np.median(vals, axis=1)
            lo = np.min(vals, axis=1)
            hi = np.max(vals, axis=1)
            return mid, lo, hi

        d_mid, d_lo, d_hi = agg(rows_def)
        h_mid, h_lo, h_hi = agg(rows_has)

        xs = np.arange(len(labels))
        w = 0.38
        ax.bar(xs - w / 2, d_mid, width=w, color=BLUE, alpha=0.92, label=lbl_def)
        ax.bar(xs + w / 2, h_mid, width=w, color=TEAL, alpha=0.88, label=lbl_has)
        ax.errorbar(xs - w / 2, d_mid, yerr=[d_mid - d_lo, d_hi - d_mid], fmt='none',
                    color='#0f172a', capsize=1.6, linewidth=0.75, zorder=4)
        ax.errorbar(xs + w / 2, h_mid, yerr=[h_mid - h_lo, h_hi - h_mid], fmt='none',
                    color='#0f172a', capsize=1.6, linewidth=0.75, zorder=4)
        ax.axhline(1.0, color=RED, linestyle='--', linewidth=1.1, zorder=3, label='与最快 Faiss 持平 (1.0×)')
        ax.axvline(6.5, color='#94a3b8', linestyle=':', linewidth=1.0)

        if machine == 'server':
            ax.axvspan(11.5, 25.5, color='#f0fdfa', alpha=0.55, zorder=0)
            ax.text(19.0, 3.65, 'SIFT1M Q ≥ 8 区间：自动启用自研 AVX-512 整数内积核（mode 300–303）\n默认 SkylakeX 全 78/78 领先（Q128/K100 1.06–1.20×，Q256/K100 1.09–1.11×）',
                    ha='center', va='top', fontsize=7.9, color='#0f766e',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=TEAL, linewidth=0.85))
            for i in (12, 13, 14):
                ax.text(xs[i] - w / 2, d_hi[i] + 0.08, f'{d_mid[i]:.2f}', ha='center', va='bottom', fontsize=6.8, color=NAVY, fontweight='bold')
            for i in (19, 23, 25):
                ax.text(xs[i] - w / 2, d_hi[i] + 0.14, f'{d_mid[i]:.2f}', ha='center', va='bottom', fontsize=6.8, color=NAVY, fontweight='bold')
        else:
            for i in (2, 12, 13, 14, 19, 23, 25):
                ax.text(xs[i] - w / 2, d_hi[i] + 0.14, f'{d_mid[i]:.2f}', ha='center', va='bottom', fontsize=6.8, color=NAVY, fontweight='bold')

        ax.set_ylim(0, ymax)
        ax.set_ylabel('相对最快 Faiss 加速比 (×)', fontsize=9.3)
        ax.set_title(title, loc='left', fontsize=10.2, fontweight='bold', color=NAVY, pad=6)
        ax.grid(axis='y', alpha=0.35)
        ax.legend(loc='upper right' if machine == 'local' else 'upper left',
                  ncol=3, fontsize=7.8, frameon=True, facecolor='white', framealpha=0.92)

    tick_labels = [
        s.replace('glove25_q', 'G:Q').replace('sift1m_q', 'S:Q').replace('_k', '/K')
        for s in labels_ref
    ]
    axes[-1].set_xticks(np.arange(len(labels_ref)))
    axes[-1].set_xticklabels(tick_labels, rotation=45, ha='right', fontsize=8.3)
    axes[-1].set_xlabel('负载与查询/近邻配置（G 表示 GloVe25，S 表示 SIFT1M；柱高为三批中位数，误差线为三批极值）', fontsize=9.2)

    fig.tight_layout()
    fig.savefig(OUT / 'v3_all_configs.png')
    plt.close(fig)


def main():
    configure_style()
    make_v3_arch()
    make_v3_memory_calibration()
    make_v3_all_configs()

    sources_md = """# v3 报告新增配图数据来源与统计口径

以下 3 张 300 DPI 中文总览图由 `packaging/generate_v3_figures.py` 直接读取归档实验数据生成，并与 `fig2_bottleneck_ablation.png`、`v2_kernel_gain.png` 及第六轮端到端实测图 `round6-application-*.png` 共同构成 v3 完整研究报告配图体系：

1. `v3_arch.png`：v1 → v2 → v3 四层软硬件跨层优化演进架构与 v3 紧凑索引/按需校准/AVX-512 数据流；数据引自 `experiments/v3/RESULTS.md`、`ROUND5_RESULTS.md` 与 6 组 Z3 验证脚本。
2. `v3_memory_and_calibration.png`：
   - (a) SIFT1M 内存三口径（净载荷、稳态 RSS、构建峰值 RSS）与建库耗时：源自 `experiments/v3/RESULTS.md`（独立子进程三次中位数）。
   - (b) 双机 26 配置校准耗时降幅（v2 完整 → v3 策略消融 → v3 最终集成与选择复用）：源自 `experiments/v3/RESULTS.md` 与 `ROUND5_RESULTS.md`。
   - (c) v1 → v2 → v3 双机 78 项几何平均加速比演进：源自 v1/v2 归档报告与 `experiments/v3/ROUND5_RESULTS.md`。
3. `v3_all_configs.png`：双机 × 双 BLAS（默认 Prescott/SkylakeX 与固定 Haswell）全部 26 配置（312 项）相对最快适用 Faiss 的三批中位加速比与极值误差线；直接读取 `experiments/v3/evidence/round5-{local,server}-20261205/round5/{default78,Haswell78}/summary.csv`。
"""
    (OUT / 'V3_SOURCES.md').write_text(sources_md, encoding='utf-8')
    print('Generated v3 Chinese 300 DPI overview figures successfully in:', OUT)


if __name__ == '__main__':
    main()
