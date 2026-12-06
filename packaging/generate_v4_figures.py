#!/usr/bin/env python3
"""Generate unified 300 DPI Chinese academic figures for the v4 merged course report
directly from verified archived experimental records.

Usage:
  python3 packaging/generate_v4_figures.py
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SUMMARY_PATH = ROOT / 'experiments' / 'v4' / 'summary' / 'results.json'
OUT = ROOT / 'report' / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

NAVY = '#1e3a5f'
BLUE = '#2563eb'
TEAL = '#0d9488'
GREEN = '#16a34a'
AMBER = '#d97706'
ORANGE = '#ea580c'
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


def save(fig, name):
    out_path = OUT / f'{name}.png'
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out_path


def draw_box(ax, x, y, w, h, title, desc, bg, edge, title_color=None, fontsize_t=8.8, fontsize_d=7.4):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle='round,pad=0.05,rounding_size=0.16',
        facecolor=bg, edgecolor=edge, linewidth=1.35,
    )
    ax.add_patch(box)
    ax.text(
        x + 0.18, y + h - 0.19, title,
        ha='left', va='top', fontsize=fontsize_t, fontweight='bold', color=title_color or edge,
    )
    if desc:
        ax.text(
            x + 0.18, y + h - 0.56, desc,
            ha='left', va='top', fontsize=fontsize_d, color='#1e293b', linespacing=1.28,
        )


def arrow(ax, start, end, color=SLATE, lw=1.35, rad=0.0):
    ax.add_patch(FancyArrowPatch(
        start, end,
        arrowstyle='-|>', mutation_scale=11.5, linewidth=lw, color=color,
        connectionstyle=f'arc3,rad={rad}',
    ))


def make_v4_architecture():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.2), gridspec_kw={'width_ratios': [1.08, 1.02]})
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10.4)
        ax.axis('off')

    ax1.text(
        5.0, 10.08, '(a) v1 → v2 → v3 → v4 五层软硬件跨层优化演进体系',
        ha='center', va='center', fontsize=11.2, fontweight='bold', color=NAVY,
    )

    layers = [
        (
            'L5  运行时预算校准与先验选择层（v1 → v3 → v4）', '#eff6ff', BLUE,
            '• v1–v3：按机校准、两阶段筛选与同 Q 跨 K 先验（降时 55%–60%）\n'
            '• v4：单配置 6 s 软预算 + 单核 Q_sub 先验迁移，26 配置校准再降至 25.6 s / 169.0 s',
        ),
        (
            'L4  CPU 原生多核调度与 2D 混合并行层（v4 新增）', '#ecfeff', '#0284c7',
            '• C++ 原生常驻线程池（T=1 零开销直通，正式检索零 OpenMP 嵌套冲突）\n'
            '• 统一 T = Tq × Tn 网格：大批量按查询、单查询按库分片、中小批量保 8/16 组复用',
        ),
        (
            'L3  SIMD 指令集与微架构层（v1 → v2 → v3）', '#f0fdf4', TEAL,
            '• v2：预存整数范数 + AVX2 纯内积，热循环 512 条 vpsubw 清零（指令 -13.5%）\n'
            '• v3：CPUID 护栏化 AVX-512（16 通道）+ 32B 循环对齐消除 48B 偏移退化',
        ),
        (
            'L2  数据布局、紧凑内存与持久化加载层（v1 → v3 → v4）', '#fffbeb', AMBER,
            '• v1–v3：8 路 AoSoA + SIFT 紧凑 uint8 索引（614.2 → 125.9 MiB，RSS 降 85%）\n'
            '• v4：4096B/64B 对齐二进制文件 + SHA256 校验 + 只读 mmap + 同进程生命周期复用',
        ),
        (
            'L1  精确检索算法与有序合并层（v1 → v4）', '#f5f3ff', PURPLE,
            '• v1：全排序 → 流式定长最大堆 + 单次下沉 + 字典序全序（SIFTsmall 消融 9.43×）\n'
            '• v4：每分片局部 Top-K（64B 对齐隔离防伪共享）+ 全局 K 路有序归并',
        ),
    ]

    ys = [8.15, 6.22, 4.29, 2.36, 0.43]
    for y, (title, bg, edge, desc) in zip(ys, layers):
        draw_box(ax1, 0.20, y, 9.60, 1.56, title, desc, bg, edge, fontsize_t=8.7, fontsize_d=7.25)
    for y_top, y_bot in zip(ys[:-1], ys[1:]):
        arrow(ax1, (5.0, y_top - 0.02), (5.0, y_bot + 1.58), color='#64748b', lw=1.2)

    ax2.text(
        5.0, 10.08, '(b) v4 持久化加载、预算校准与 2D 并行执行流',
        ha='center', va='center', fontsize=11.2, fontweight='bold', color=NAVY,
    )

    draw_box(
        ax2, 0.25, 8.20, 4.30, 1.48,
        '① 原始负载或持久化索引',
        'SIFT1M / GloVe25 原始构建\n或 4096B 对齐索引文件（SHA256）',
        '#f8fafc', SLATE, fontsize_t=8.6, fontsize_d=7.25,
    )
    draw_box(
        ax2, 5.05, 8.20, 4.25, 1.48,
        '② 内存加载与同进程复用',
        '复制加载 / 只读 mmap 零拷贝映射\n校准后同一索引对象直接服务查询',
        '#eff6ff', BLUE, fontsize_t=8.6, fontsize_d=7.25,
    )
    draw_box(
        ax2, 0.25, 6.08, 4.30, 1.55,
        '③ 预算校准与先验筛选',
        '6 s 软预算 + 单核 Q_sub 先验迁移\n两批 3% 门槛 + 独立查询验证',
        '#fffbeb', AMBER, fontsize_t=8.6, fontsize_d=7.25,
    )
    draw_box(
        ax2, 5.05, 6.08, 4.25, 1.55,
        '④ 原子选择缓存与身份核验',
        '绑定机器、CPU 集合、线程与 Q/K\n命中即复用，失配自动回退或重测',
        '#fef3c7', '#b45309', fontsize_t=8.6, fontsize_d=7.25,
    )
    draw_box(
        ax2, 0.25, 3.88, 9.50, 1.62,
        '⑤ 原生线程池与 2D 任务划分（T = Tq × Tn，T=1 零开销直通）',
        '• 查询优先按 8/16 分组以保住 SIMD 跨查询复用；单查询/中小批量自动切分数据库区间\n'
        '• 每工作线程独占 64B 对齐局部堆与工作区（零伪共享），只读共享紧凑 AoSoA 索引',
        '#ecfdf5', TEAL, fontsize_t=8.6, fontsize_d=7.25,
    )
    draw_box(
        ax2, 0.25, 1.98, 4.45, 1.38,
        '⑥ 自研 SIMD 距离与局部 Top-K',
        'AVX2 零 vpsubw / AVX-512 32B 对齐\n流式定长最大堆按 (距离, ID) 维护',
        '#f0fdf4', GREEN, fontsize_t=8.5, fontsize_d=7.2,
    )
    draw_box(
        ax2, 5.20, 1.98, 4.55, 1.38,
        '⑦ K 路有序归并与精确输出',
        'Tn > 1 时恢复全局 ID 并执行 K 路归并\n输出严格精确平方 L2 距离与全序编号',
        '#eef2ff', PURPLE, fontsize_t=8.5, fontsize_d=7.2,
    )
    draw_box(
        ax2, 0.25, 0.43, 9.50, 1.08,
        '⑧ 贯穿全链路的正确性与安全保障',
        '9 组 73 项 Z3 证明（含文件头偏移、2D 切分、K 路合并）+ 7 项变异反例 + ASan/UBSan/TSan 双机通过',
        '#faf5ff', '#6d28d9', fontsize_t=8.4, fontsize_d=6.55,
    )

    arrow(ax2, (4.58, 8.94), (5.00, 8.94), color=SLATE)
    arrow(ax2, (6.50, 8.18), (2.45, 7.66), color=AMBER)
    arrow(ax2, (4.58, 6.85), (5.00, 6.85), color=AMBER)
    arrow(ax2, (7.18, 6.06), (5.60, 5.54), color=BLUE)
    # Route direct reuse path cleanly along right gutter outside box ④
    ax2.plot([9.35, 9.72, 9.72], [8.94, 8.94, 5.56], color=BLUE, lw=1.35)
    arrow(ax2, (9.72, 5.66), (9.72, 5.51), color=BLUE, lw=1.35)
    ax2.text(9.82, 7.25, '复用直通', rotation=90, ha='left', va='center', fontsize=7.0, color=BLUE)
    arrow(ax2, (3.20, 3.86), (2.48, 3.40), color=TEAL)
    arrow(ax2, (4.72, 2.67), (5.16, 2.67), color=PURPLE)
    arrow(ax2, (7.48, 1.96), (6.50, 1.54), color='#6d28d9')

    fig.subplots_adjust(wspace=0.05)
    save(fig, 'v4_architecture')


def make_v4_calibration(d):
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.35))
    host_titles = {
        'local': '(a) 本机 WSL（Core Ultra 9 275HX）',
        'server': '(b) 学校服务器（Xeon Gold 6133）',
    }
    v3_ref = {'local': 153.31, 'server': 707.10}
    series = [
        ('候选测量调用', 'candidate', BLUE),
        ('参考答案与独立核验', 'checks', GREEN),
        ('索引准备及其他', 'other', AMBER),
    ]

    for ax, host in zip(axes, ['local', 'server']):
        rows = [next(r for r in d['calibration'] if r['host'] == host and r['threads'] == t) for t in [1, 4, 8]]
        x = np.arange(3)
        bottom = np.zeros(3)
        for label, key, color in series:
            vals = []
            for r in rows:
                checks = sum(r['stages'].get(k, 0.0) for k in ['oracle', 'training_check', 'validation'])
                cand = r['stages']['candidate']
                vals.append(cand if key == 'candidate' else checks if key == 'checks' else max(0.0, r['elapsed_seconds'] - checks - cand))
            vals = np.array(vals)
            ax.bar(x, vals, width=0.52, bottom=bottom, color=color, label=label, edgecolor='white', linewidth=0.7)
            bottom += vals

        ymax = bottom.max() * 1.24
        ax.set_ylim(0, ymax)
        for xi, tot in zip(x, bottom):
            red = (1.0 - tot / v3_ref[host]) * 100.0
            ax.text(xi, tot + ymax * 0.025, f'{tot:.2f} s\n(-{red:.0f}% vs v3)', ha='center', va='bottom',
                    fontsize=8.3, fontweight='bold', color=NAVY, linespacing=1.18)

        ax.set_xticks(x, ['1 线程', '4 线程', '8 线程'], fontsize=9.5)
        ax.set_ylabel('完整 26 配置校准总耗时（秒）', fontsize=9.6)
        ax.set_title(host_titles[host], fontsize=10.6, fontweight='bold', color=NAVY, pad=8)
        ax.grid(axis='y', alpha=0.35)
        ax.set_axisbelow(True)
        ax.text(
            0.98, 0.94, f'v3 26 配置参考：{v3_ref[host]:.2f} s',
            transform=ax.transAxes, ha='right', va='top', fontsize=8.0, color=SLATE,
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#f8fafc', edgecolor='#cbd5e1'),
        )

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=False, fontsize=9.4, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, 'v4_calibration')


def make_v4_scaling(d):
    def conf(host, t, dataset, nq, k):
        return next(r for r in d['configurations'] if (r['host'], r['threads'], r['dataset'], r['nq'], r['k']) == (host, t, dataset, nq, k))

    fig, axes = plt.subplots(2, 2, figsize=(11.4, 6.35), sharex=True, sharey=True)
    titles = {
        ('local', 'sift1m'): '(a) 本机 WSL · SIFT1M（100 万 × 128 维）',
        ('local', 'glove25'): '(b) 本机 WSL · GloVe25（118 万 × 25 维）',
        ('server', 'sift1m'): '(c) 学校服务器 · SIFT1M（100 万 × 128 维）',
        ('server', 'glove25'): '(d) 学校服务器 · GloVe25（118 万 × 25 维）',
    }

    for i, host in enumerate(['local', 'server']):
        for j, dataset in enumerate(['sift1m', 'glove25']):
            ax = axes[i, j]
            ax.plot([1, 4, 8], [1, 4, 8], ':', color=GRAY, lw=1.4, label='理想线性扩展')

            k_large = 100 if dataset == 'sift1m' else 10
            specs = [
                (128, k_large, ORANGE, 'o-', f'大批量 Q128/K{k_large}（按查询并行）', (0, 8)),
                (1, 10, BLUE, 's-', '单查询 Q1/K10（按库分片 + K 路归并）', (0, -14)),
            ]
            for nq, k, color, fmt, lbl, offset in specs:
                base = conf(host, 1, dataset, nq, k)['seconds']
                vals = [base / conf(host, t, dataset, nq, k)['seconds'] for t in [1, 4, 8]]
                ax.plot([1, 4, 8], vals, fmt, color=color, lw=2.2, ms=6.2, label=lbl)
                for t, v in zip([4, 8], vals[1:]):
                    eff = 100.0 * v / t
                    if nq == 128:
                        if t == 4:
                            dx, dy, ha = -14, 15, 'center'
                        else:
                            dx, dy, ha = -2, -18, 'right'
                    else:
                        dx, dy, ha = (0, -15, 'center') if t == 4 else (-2, -15, 'right')
                    ax.annotate(
                        f'{v:.2f}× ({eff:.0f}%)',
                        xy=(t, v), xytext=(dx, dy), textcoords='offset points',
                        ha=ha, va='center', fontsize=8.0, fontweight='bold', color=color,
                        bbox=dict(boxstyle='round,pad=0.14', facecolor='white', edgecolor='none', alpha=0.86),
                    )

            ax.set_title(titles[(host, dataset)], fontsize=10.0, fontweight='bold', color=NAVY, pad=7)
            ax.set_xticks([1, 4, 8])
            ax.set_xticklabels(['1 核', '4 核', '8 核'], fontsize=9.2)
            ax.set_ylim(0.5, 8.7)
            ax.set_xlim(0.6, 8.5)
            ax.grid(alpha=0.32)
            if j == 0:
                ax.set_ylabel('相对本版单线程加速比', fontsize=9.5)
            if i == 1:
                ax.set_xlabel('工作线程数（同节点绑定核心）', fontsize=9.4)
            ax.legend(loc='upper left', fontsize=7.9, frameon=True, facecolor='white', framealpha=0.92, edgecolor='#e2e8f0')

    fig.tight_layout()
    save(fig, 'v4_scaling')


def make_v4_application(d):
    def app(host, t, dataset, nq, k, state):
        return next(r for r in d['applications'] if (r['host'], r['threads'], r['dataset'], r['nq'], r['k'], r['state']) == (host, t, dataset, nq, k, state))

    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.55))
    configs = [('sift1m', 1, 10), ('sift1m', 128, 100), ('glove25', 1, 10), ('glove25', 128, 10)]
    xlabels = ['SIFT\nQ1/K10', 'SIFT\nQ128/K100', 'GloVe\nQ1/K10', 'GloVe\nQ128/K10']
    x = np.arange(4)
    host_titles = {
        'local': '(a) 本机 WSL · 4 线程（完成 100 批请求总耗时）',
        'server': '(b) 学校服务器 · 4 线程（完成 100 批请求总耗时）',
    }

    for ax, host in zip(axes, ['local', 'server']):
        raw_vals = [app(host, 4, *c, 'raw-fixed')['totals']['100'] for c in configs]
        map_vals = [app(host, 4, *c, 'mmap-fixed')['totals']['100'] for c in configs]
        fai_vals = [app(host, 4, *c, 'faiss-load')['totals']['100'] for c in configs]

        w = 0.255
        b1 = ax.bar(x - w, raw_vals, w, label='v4 原始构建并保存', color=GRAY, edgecolor='white', linewidth=0.6)
        b2 = ax.bar(x, map_vals, w, label='v4 mmap 映射 + 复用选择', color=BLUE, edgecolor='white', linewidth=0.6)
        b3 = ax.bar(x + w, fai_vals, w, label='Faiss 预建索引加载', color=ORANGE, edgecolor='white', linewidth=0.6)

        ymax = max(fai_vals) * 1.24
        ax.set_ylim(0, ymax)
        for xi, mv, fv in zip(x, map_vals, fai_vals):
            ratio = fv / mv
            ax.text(xi, mv + ymax * 0.018, f'{mv:.2f}s', ha='center', va='bottom', fontsize=7.4, fontweight='bold', color=BLUE,
                    bbox=dict(boxstyle='round,pad=0.08', facecolor='white', edgecolor='none', alpha=0.82))
            ax.text(xi + w, fv + ymax * 0.018, f'{fv:.2f}s\n({ratio:.2f}×)', ha='center', va='bottom', fontsize=7.5, fontweight='bold', color='#c2410c', linespacing=1.12)

        ax.set_xticks(x, xlabels, fontsize=9.0)
        ax.set_ylabel('父进程完成 100 批累计耗时（秒）', fontsize=9.4)
        ax.set_title(host_titles[host], fontsize=10.3, fontweight='bold', color=NAVY, pad=8)
        ax.grid(axis='y', alpha=0.35)
        ax.set_axisbelow(True)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=False, fontsize=9.4, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, 'v4_application')


def make_v4_preparation(d):
    def app(host, t, dataset, nq, k, state):
        return next(r for r in d['applications'] if (r['host'], r['threads'], r['dataset'], r['nq'], r['k'], r['state']) == (host, t, dataset, nq, k, state))

    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.55))
    states = ['raw-fixed', 'copy-fixed', 'mmap-fixed', 'faiss-load']
    xlabels = ['v4 构建\n并保存', 'v4 复制\n加载', 'v4 mmap\n映射加载', 'Faiss\n索引加载']
    host_titles = {
        'local': '(a) 本机 WSL · SIFT Q1/K10（4 线程准备耗时拆分）',
        'server': '(b) 学校服务器 · SIFT Q1/K10（4 线程准备耗时拆分）',
    }
    stage_specs = [
        ('读取原始向量', ['queries_read', 'database_read'], GRAY),
        ('索引构建或加载', ['index_build', 'index_load'], BLUE),
        ('索引保存落盘', ['index_save'], GREEN),
        ('导入、校验及其他', None, AMBER),
    ]

    for ax, host in zip(axes, ['local', 'server']):
        x = np.arange(4)
        bottom = np.zeros(4)
        for lbl, keys, color in stage_specs:
            vals = []
            for st in states:
                r = app(host, 4, 'sift1m', 1, 10, st)
                included = sum(r['stages'].get(k, 0.0) for k in ['queries_read', 'database_read', 'index_build', 'index_load', 'index_save'])
                v = sum(r['stages'].get(k, 0.0) for k in keys) if keys else max(0.0, r['parent_preparation_seconds'] - included)
                vals.append(v)
            vals = np.array(vals)
            ax.bar(x, vals, width=0.52, bottom=bottom, label=lbl, color=color, edgecolor='white', linewidth=0.6)
            bottom += vals

        ymax = bottom.max() * 1.20
        ax.set_ylim(0, ymax)
        for xi, tot in zip(x, bottom):
            ax.text(xi, tot + ymax * 0.02, f'{tot:.3f} s', ha='center', va='bottom', fontsize=8.4, fontweight='bold', color=NAVY)

        ax.set_xticks(x, xlabels, fontsize=8.9)
        ax.set_ylabel('父进程准备耗时（秒）', fontsize=9.4)
        ax.set_title(host_titles[host], fontsize=10.2, fontweight='bold', color=NAVY, pad=8)
        ax.grid(axis='y', alpha=0.35)
        ax.set_axisbelow(True)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=4, frameon=False, fontsize=9.1, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, 'v4_preparation')


def make_v4_bandwidth(d):
    def conf(host, t, dataset, nq, k):
        return next(r for r in d['configurations'] if (r['host'], r['threads'], r['dataset'], r['nq'], r['k']) == (host, t, dataset, nq, k))

    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.35))
    host_titles = {
        'local': '(a) 本机 WSL（逻辑扫描率与 Triad 流式参考）',
        'server': '(b) 学校服务器（逻辑扫描率与 Triad 流式参考）',
    }

    for ax, host in zip(axes, ['local', 'server']):
        rows = [next(r for r in d['bandwidth'] if r['host'] == host and r['threads'] == t) for t in [1, 2, 4, 8]]
        triad = [r['logical_gbps'] for r in rows]
        ax.plot([1, 2, 4, 8], triad, 'o-', lw=2.0, ms=5.8, color=SLATE, label='Triad 流式参考（两读一写）')

        sift_vals = [1000000 * 132 / conf(host, t, 'sift1m', 1, 10)['seconds'] / 1e9 for t in [1, 4, 8]]
        glove_vals = [1183514 * 100 / conf(host, t, 'glove25', 1, 10)['seconds'] / 1e9 for t in [1, 4, 8]]
        ax.plot([1, 4, 8], sift_vals, 's--', lw=2.1, ms=6.0, color=BLUE, label='SIFT1M Q1 逻辑扫描率（载荷/耗时）')
        ax.plot([1, 4, 8], glove_vals, '^--', lw=2.1, ms=6.2, color=GREEN, label='GloVe25 Q1 逻辑扫描率（载荷/耗时）')

        ax.annotate(f'{triad[-1]:.1f}', (8, triad[-1]), xytext=(-5, -13), textcoords='offset points', ha='right', fontsize=8.0, fontweight='bold', color=SLATE)
        ax.annotate(f'{sift_vals[-1]:.1f}', (8, sift_vals[-1]), xytext=(-2, -16), textcoords='offset points', ha='right', fontsize=8.0, fontweight='bold', color=BLUE,
                    bbox=dict(boxstyle='round,pad=0.1', facecolor='white', edgecolor='none', alpha=0.85))
        ax.annotate(f'{glove_vals[-1]:.1f}', (8, glove_vals[-1]), xytext=(-4, 8), textcoords='offset points', ha='right', fontsize=8.0, fontweight='bold', color=GREEN)

        ax.set_xticks([1, 2, 4, 8])
        ax.set_xticklabels(['1 核', '2 核', '4 核', '8 核'], fontsize=9.2)
        ax.set_xlabel('工作线程数', fontsize=9.4)
        ax.set_ylabel('逻辑吞吐率（GB/s）', fontsize=9.4)
        ax.set_title(host_titles[host], fontsize=10.3, fontweight='bold', color=NAVY, pad=8)
        ax.set_ylim(bottom=min(min(triad), min(sift_vals), min(glove_vals)) * 0.78, top=max(max(triad), max(sift_vals), max(glove_vals)) * 1.14)
        ax.grid(alpha=0.32)
        ax.legend(loc='upper left' if host == 'local' else 'lower right', fontsize=8.2, frameon=True, facecolor='white', framealpha=0.92, edgecolor='#e2e8f0')

    fig.tight_layout()
    save(fig, 'v4_bandwidth')


def make_v4_bandwidth_roofline(d):
    def conf(host, t, dataset, nq, k):
        return next(r for r in d['configurations'] if (r['host'], r['threads'], r['dataset'], r['nq'], r['k']) == (host, t, dataset, nq, k))

    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.55))
    host_titles = {
        'local': '(a) 本机 WSL · 带宽侧简化 Roofline 模型',
        'server': '(b) 学校服务器 · 带宽侧简化 Roofline 模型',
    }
    intensities = np.linspace(0.08, 3.25, 100)

    for ax, host in zip(axes, ['local', 'server']):
        ymax = 0.0
        glove_t8_y = 0.0
        for t, color in [(1, GRAY), (4, BLUE), (8, ORANGE)]:
            bw = next(r['logical_gbps'] for r in d['bandwidth'] if r['host'] == host and r['threads'] == t)
            ax.plot(intensities, bw * intensities, color=color, lw=1.9, label=f'T={t} Triad 参考斜线（{bw:.1f} GB/s）')
            for dataset, n, dim, bpv, marker in [('sift1m', 1000000, 128, 132, 'o'), ('glove25', 1183514, 25, 100, 's')]:
                iv = 3.0 * dim / bpv
                pv = 3.0 * n * dim / conf(host, t, dataset, 1, 10)['seconds'] / 1e9
                ymax = max(ymax, pv, bw * 3.25)
                if dataset == 'glove25' and t == 8:
                    glove_t8_y = pv
                ax.scatter([iv], [pv], color=color, marker=marker, s=62, zorder=5, edgecolor='white', linewidth=0.7)
                if dataset == 'sift1m':
                    if t == 8:
                        dx, dy, ha = -8, 5, 'right'
                    elif t == 4:
                        dx, dy, ha = (-9, 6, 'right') if host == 'server' else (7, -12, 'left')
                    else:
                        dx, dy, ha = 7, -11, 'left'
                    ax.annotate(f'T{t}: {pv:.0f}', (iv, pv), xytext=(dx, dy), textcoords='offset points',
                                ha=ha, fontsize=7.7, fontweight='bold', color=color,
                                bbox=dict(boxstyle='round,pad=0.12', facecolor='white', edgecolor='none', alpha=0.85))

        ax.set_ylim(0, ymax * 1.15)
        ax.set_xlim(0.0, 3.40)
        ax.axvline(0.75, color='#cbd5e1', ls=':', lw=1.0, zorder=1)
        ax.axvline(3.0 * 128 / 132, color='#cbd5e1', ls=':', lw=1.0, zorder=1)
        ax.text(0.75, glove_t8_y + ymax * 0.065, 'GloVe25\n(I=0.75)', ha='center', va='bottom', fontsize=7.8, color=SLATE,
                bbox=dict(boxstyle='round,pad=0.18', facecolor='white', edgecolor='#cbd5e1', alpha=0.92))
        ax.text(3.0 * 128 / 132, ymax * 0.04, 'SIFT1M\n(I=2.91)', ha='center', va='bottom', fontsize=7.8, color=SLATE,
                bbox=dict(boxstyle='round,pad=0.18', facecolor='white', edgecolor='#cbd5e1', alpha=0.92))

        ax.set_title(host_titles[host], fontsize=10.3, fontweight='bold', color=NAVY, pad=8)
        ax.set_xlabel('等效计算强度（距离等效运算数 / 载荷字节）', fontsize=9.2)
        ax.set_ylabel('距离等效吞吐（Gop/s）', fontsize=9.4)
        ax.grid(alpha=0.32)

        line_handles, line_labels = ax.get_legend_handles_labels()
        shape_handles = [
            Line2D([0], [0], marker='o', color='w', markerfacecolor=NAVY, markersize=7, label='● SIFT1M Q1/K10'),
            Line2D([0], [0], marker='s', color='w', markerfacecolor=NAVY, markersize=7, label='■ GloVe25 Q1/K10'),
        ]
        ax.legend(
            line_handles + shape_handles,
            line_labels + ['SIFT1M Q1/K10（圆点）', 'GloVe25 Q1/K10（方点）'],
            loc='upper left', fontsize=7.8, frameon=True, facecolor='white', framealpha=0.94, edgecolor='#e2e8f0',
        )

    fig.tight_layout()
    save(fig, 'v4_bandwidth_roofline')


def write_sources_md():
    text = """# v4 报告图表数据来源说明

所有 v4 中文高清图表（300 DPI）均由 `packaging/generate_v4_figures.py` 直接读取已归档的实测汇总文件 `experiments/v4/summary/results.json`（及历史已归档的 v3 校准参考值）生成，不修改任何原始实验数据。

| 图表文件 | 对应正文内容 | 数据来源 |
|---|---|---|
| `v4_architecture.png` | v1 → v4 五层软硬件跨层优化演进与 v4 持久化/2D 并行执行流 | 项目实际代码结构、`experiments/v4/IMPLEMENTATION.md` 与 `history/` 归档摘要 |
| `v4_calibration.png` | 双机 1/4/8 线程 26 配置预算校准阶段拆解与相对 v3 降幅 | `experiments/v4/summary/results.json` (`calibration`) 与 v3 第五轮校准记录 |
| `v4_scaling.png` | 双机 SIFT1M 与 GloVe25 在 1/4/8 线程下的扩展曲线与效率 | `experiments/v4/summary/results.json` (`configurations`) |
| `v4_application.png` | 双机 4 线程完成 100 批请求的端到端应用耗时对照 | `experiments/v4/summary/results.json` (`applications`) |
| `v4_preparation.png` | 双机 SIFT Q1/K10 4 线程准备时间四阶段拆分 | `experiments/v4/summary/results.json` (`applications`) |
| `v4_bandwidth.png` | 双机 Q1/K10 逻辑扫描率与 Triad 流式带宽参考曲线 | `experiments/v4/summary/results.json` (`bandwidth`, `configurations`) |
| `v4_bandwidth_roofline.png` | 双机带宽侧简化 Roofline 模型（SIFT1M 与 GloVe25） | `experiments/v4/summary/results.json` (`bandwidth`, `configurations`) |
"""
    (OUT / 'V4_SOURCES.md').write_text(text.replace('\r\n', '\n'), encoding='utf-8')


def main():
    configure_style()
    d = json.loads(SUMMARY_PATH.read_text(encoding='utf-8'))
    assert d['status'] == 'passed', 'v4 summary status must be passed'
    make_v4_architecture()
    make_v4_calibration(d)
    make_v4_scaling(d)
    make_v4_application(d)
    make_v4_preparation(d)
    make_v4_bandwidth(d)
    make_v4_bandwidth_roofline(d)
    write_sources_md()
    sources = {
        'generator': 'packaging/generate_v4_figures.py',
        'summary': 'experiments/v4/summary/results.json',
        'figures': [
            'v4_architecture',
            'v4_scaling',
            'v4_application',
            'v4_calibration',
            'v4_bandwidth',
            'v4_bandwidth_roofline',
            'v4_preparation',
        ],
        'search_cases': len(d['search']),
        'application_processes': d['application_processes'],
        'dpi': 300,
    }
    (OUT / 'v4_sources.json').write_text(json.dumps(sources, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': 'ok', 'figures': len(sources['figures']), 'dpi': 300}, ensure_ascii=False))


if __name__ == '__main__':
    main()
