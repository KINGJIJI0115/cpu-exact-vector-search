"""Plot measured application totals and crossover checks; no extrapolated points."""
import argparse
import json
import platform
import statistics
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

from summarize_application import summarize, read, sha
from summarize_round3 import crossover_summary

HERE = Path(__file__).resolve().parent
TITLES = {'sift1m_q1_k10': 'SIFT · Q1 / K10', 'sift1m_q128_k100': 'SIFT · Q128 / K100', 'glove25_q8_k10': 'GloVe · Q8 / K10'}


def points(ax, records, counts, name, color, marker, style='-'):
    values = [[next(c['total_seconds'] for c in row['checkpoints'] if c['requests'] == n) for row in records] for n in counts]
    med = np.array([statistics.median(v) for v in values])
    errors = np.array([[m - min(v) for m, v in zip(med, values)], [max(v) - m for m, v in zip(med, values)]])
    assert np.all(errors >= 0)
    ax.errorbar(counts, med, yerr=errors, label=name, color=color, marker=marker,
                linestyle=style, linewidth=1.8, markersize=5, capsize=3, elinewidth=.8)


def save(fig, out, stem):
    for extension in ['png', 'svg', 'pdf']:
        fig.savefig(out / f'{stem}.{extension}', dpi=250, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', choices=['local', 'server'], required=True)
    ap.add_argument('--font', type=Path)
    ap.add_argument('--out', type=Path, default=HERE / 'figures')
    a = ap.parse_args()
    if a.font:
        font_manager.fontManager.addfont(str(a.font))
        plt.rcParams['font.family'] = font_manager.FontProperties(fname=str(a.font)).get_name()
    else:
        plt.rcParams['font.family'] = ['Noto Sans CJK SC', 'Microsoft YaHei', 'DejaVu Sans']
    plt.rcParams.update({'axes.unicode_minus': False, 'font.size': 10, 'axes.spines.top': False,
                         'axes.spines.right': False, 'svg.fonttype': 'path', 'pdf.fonttype': 42})
    root = HERE / 'evidence' / f'round3-{a.host}-20261205'
    application, cross = root / 'application', root / 'crossover'
    summary = summarize(application)
    checks = crossover_summary(cross)
    a.out.mkdir(exist_ok=True, parents=True)
    title = '本机' if a.host == 'local' else '学校服务器'
    fig, axes = plt.subplots(1, 3, figsize=(14.2, 4.4), constrained_layout=True)
    for ax, label in zip(axes, TITLES):
        default = next(r for r in summary['crossovers'] if r['label'] == label and r['state'] == 'warm_answers' and r['reference_blas'] == 'default')
        paths = [('A', 'warm_answers', 'Haswell', 'A · 新校准', '#6b7280', 's', '-'),
                 ('D', 'warm_answers', 'Haswell', 'D · 新校准', '#1d4ed8', 'o', '-'),
                 ('D', 'reuse', 'Haswell', 'D · 选择缓存复用', '#0284c7', 'D', '--'),
                 (default['reference'], 'reuse', 'default', 'Faiss · 默认库最快搜索路径', '#15803d', '^', '-'),
                 ('faiss_blas', 'reuse', 'Haswell', 'Faiss · 固定 Haswell BLAS', '#b45309', 'x', ':')]
        for method, state, blas, name, color, marker, style in paths:
            rows = [read(application / label / f'{method}-{blas}-{r}-{state}/SUCCESS.json') for r in range(3)]
            counts = sorted(set.intersection(*(set(c['requests'] for c in row['checkpoints']) for row in rows)))
            points(ax, rows, counts, name, color, marker, style)
        reference_name = 'SQ8 direct' if default['reference'] == 'faiss_sq8' else 'BLAS' if default['reference'] == 'faiss_blas' else default['reference']
        ax.set_title(TITLES[label] + '\n默认对照：' + reference_name, fontweight='bold')
        ax.set_xscale('log'); ax.set_xticks([1, 10, 100]); ax.set_xticklabels(['1', '10', '100'])
        ax.set_xlabel('累计查询批数（对数坐标）'); ax.set_ylabel('启动至完成查询的总时间（秒）')
        ax.set_ylim(bottom=0); ax.grid(True, alpha=.18)
    fig.suptitle(title + '：准备成本与持续查询的总耗时', fontsize=15, fontweight='bold')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(.5, -.18), ncol=3, frameon=False)
    fig.text(.5, -.03, '每点为 3 个独立进程的中位数，误差线为最小–最大值；连接线仅辅助阅读。依赖与编译产物已准备。', ha='center', fontsize=9)
    save(fig, a.out, f'application-{a.host}')
    fig, axes = plt.subplots(1, 3, figsize=(14.2, 4.4), constrained_layout=True)
    for ax, case in zip(axes, checks):
        ax.set_title(TITLES[case['label']], fontweight='bold')
        if case['skipped_reason']:
            row = next(r for r in summary['crossovers'] if r['label'] == case['label'] and r['state'] == 'warm_answers' and r['reference_blas'] == 'default')
            text = ('每批搜索慢于默认 Faiss\n没有持续查询回收点' if row['per_batch_saving_seconds'] <= 0
                    else '准备成本已经更低' if row['extra_ready_seconds'] <= 0 else '预计回收点超出本轮补测预算')
            ax.text(.5, .5, text, ha='center', va='center', transform=ax.transAxes, fontsize=13, color='#4b5563')
            ax.set_xticks([]); ax.set_yticks([])
            continue
        counts = [p['requests'] for p in case['points']]
        for method, name, color, marker in [('D', 'D · 含首次校准', '#1d4ed8', 'o'), (case['reference'], 'Faiss · 默认库最快搜索路径', '#15803d', '^')]:
            rows = [read(cross / case['label'] / f'{method}-{r}/SUCCESS.json') for r in range(3)]
            points(ax, rows, counts, name, color, marker)
        ax.set_xlabel('累计查询批数'); ax.set_ylabel('启动至完成查询的总时间（秒）')
        ax.set_xticks(counts); ax.set_ylim(bottom=0); ax.grid(True, alpha=.18)
    fig.suptitle(title + '：首次校准成本的回收点补测', fontsize=15, fontweight='bold')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(.5, -.13), ncol=2, frameon=False)
    fig.text(.5, -.03, '每点为 3 个独立进程的中位数，误差线为最小–最大值。两侧点按预先估计批数的 75% 和 125% 选择。', ha='center', fontsize=9)
    save(fig, a.out, f'crossover-{a.host}')
    metadata = dict(host=a.host, python=platform.python_version(), matplotlib=matplotlib.__version__, numpy=np.__version__,
                    font=str(a.font) if a.font else 'system CJK font', font_sha256=sha(a.font) if a.font else None,
                    source_sha256=sha(__file__), plan_sha256=sha(application / 'plan.json'),
                    crossover_plan_sha256=sha(cross / 'plan.json'), statistic='median, min/max across 3 independent processes')
    (a.out / f'plot-{a.host}.json').write_text(json.dumps(metadata, indent=2) + '\n')


if __name__ == '__main__':
    main()
