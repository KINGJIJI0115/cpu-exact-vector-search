"""Plot actual application checkpoints; three-process median and min/max range."""
import argparse
import json
import platform
import tempfile
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, fontManager
from summarize_round6_e2e import read, sha

HERE=Path(__file__).resolve().parent
LABELS={'sift1m_q1_k10':'SIFT Q1/K10','glove25_q8_k10':'GloVe Q8/K10',
        'sift1m_q128_k100':'SIFT Q128/K100','sift1m_q256_k100':'SIFT Q256/K100'}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--font',type=Path,required=True)
    ap.add_argument('--audit',type=Path,default=HERE/'round6-audit.json')
    a=ap.parse_args();audit=read(a.audit);assert audit['status']=='passed'
    temporary=tempfile.TemporaryDirectory(prefix='v3-plot-font-')
    plot_font=a.font
    if a.font.suffix.lower() in ['.ttc','.otc']:
        from fontTools.ttLib import TTFont
        plot_font=Path(temporary.name)/'chinese.ttf'
        face=TTFont(str(a.font),fontNumber=0,recalcTimestamp=False);face.save(str(plot_font));face.close()
    font=FontProperties(fname=str(plot_font)).get_name()
    fontManager.ttflist=[entry for entry in fontManager.ttflist if entry.name!=font]
    fontManager.addfont(str(plot_font))
    plt.rcParams.update({'font.family':font,'axes.unicode_minus':False,'font.size':10,'pdf.fonttype':42,'svg.fonttype':'path'})
    out=HERE/'figures';out.mkdir(exist_ok=True)
    for host, content in audit['hosts'].items():
        title='本机' if host=='local' else '学校服务器';rows=content['application']['summary']
        fig,axes=plt.subplots(2,2,figsize=(11,8),constrained_layout=True)
        for ax,(label,name) in zip(axes.flat,LABELS.items()):
            subset=[r for r in rows if r['label']==label]
            defaults=[r for r in subset if r['method'].startswith('faiss') and r['blas']=='default']
            reference=min(defaults,key=lambda r:r['steady_batch_seconds'])
            choices=[(next(r for r in subset if r['method']=='D' and r['state']=='warm_answers'),'自研：首次校准','#d55e00','s'),
                     (next(r for r in subset if r['method']=='D' and r['state']=='reuse'),'自研：已有选择','#0072b2','o'),
                     (reference,'Faiss：默认库','#009e73','^'),
                     (next(r for r in subset if r['method']=='faiss_blas' and r['blas']=='Haswell'),'Faiss：Haswell BLAS','#8b62a8','D')]
            for row,legend,color,marker in choices:
                ns=sorted(map(int,row['total_seconds']));ys=[row['total_seconds'][str(n)] for n in ns]
                lower=[v-min(row['total_samples'][str(n)]) for n,v in zip(ns,ys)]
                upper=[max(row['total_samples'][str(n)])-v for n,v in zip(ns,ys)]
                ax.errorbar(ns,ys,yerr=[lower,upper],label=legend,color=color,marker=marker,linewidth=1.6,capsize=3,markersize=4)
            ref={'faiss_sq8':'SQ8 direct','faiss_flat':'默认 Flat','faiss_direct':'直接计算','faiss_blas':'BLAS'}[reference['method']]
            ax.set_title(name+'（默认库对照：'+ref+'）',fontsize=11)
            ax.set_xscale('log');ax.set_yscale('log');ax.set_xticks([1,10,100]);ax.set_xticklabels(['1','10','100'])
            ax.set_xlabel('已完成请求批数');ax.set_ylabel('应用总耗时（秒，对数轴）')
            ax.grid(True,which='major',alpha=.22);ax.spines['top'].set_visible(False);ax.spines['right'].set_visible(False)
        handles,labels=axes.flat[0].get_legend_handles_labels()
        fig.legend(handles,labels,loc='lower center',ncol=4,bbox_to_anchor=(.5,-.045),frameon=False)
        fig.suptitle(title+'：从启动到完成检索请求\n三次独立进程；点为中位数，误差线为最小值至最大值',fontsize=14)
        for ext in ['png','pdf','svg']:fig.savefig(out/f'round6-application-{host}.{ext}',dpi=220,bbox_inches='tight',facecolor='white')
        plt.close(fig)
        # Two panels per row keep labels readable within the existing PDF renderer.
        for section, items in [('small',list(LABELS.items())[:2]),('large',list(LABELS.items())[2:])]:
            rowfig,rowaxes=plt.subplots(1,2,figsize=(11,4.4),constrained_layout=True)
            for ax,(label,name) in zip(rowaxes,items):
                subset=[r for r in rows if r['label']==label]
                default=min((r for r in subset if r['method'].startswith('faiss') and r['blas']=='default'),key=lambda r:r['steady_batch_seconds'])
                choices=[(next(r for r in subset if r['method']=='D' and r['state']=='warm_answers'),'自研：首次校准','#d55e00','s'),
                         (next(r for r in subset if r['method']=='D' and r['state']=='reuse'),'自研：已有选择','#0072b2','o'),
                         (default,'Faiss：默认库','#009e73','^'),
                         (next(r for r in subset if r['method']=='faiss_blas' and r['blas']=='Haswell'),'Faiss：Haswell BLAS','#8b62a8','D')]
                for row,legend,color,marker in choices:
                    ns=sorted(map(int,row['total_seconds']));ys=[row['total_seconds'][str(n)] for n in ns]
                    errors=[[v-min(row['total_samples'][str(n)]) for n,v in zip(ns,ys)],
                            [max(row['total_samples'][str(n)])-v for n,v in zip(ns,ys)]]
                    ax.errorbar(ns,ys,yerr=errors,label=legend,color=color,marker=marker,linewidth=1.7,capsize=3)
                ref={'faiss_sq8':'SQ8 direct','faiss_flat':'Flat','faiss_direct':'direct','faiss_blas':'BLAS'}[default['method']]
                ax.set_title(name+'\n默认对照：'+ref,fontsize=14)
                ax.set_xscale('log');ax.set_yscale('log');ax.set_xticks([1,10,100]);ax.set_xticklabels(['1','10','100'])
                ax.set_xlabel('已完成请求批数',fontsize=14);ax.set_ylabel('总耗时（秒，对数轴）',fontsize=14)
                ax.tick_params(labelsize=13);ax.grid(True,which='major',alpha=.22)
                ax.spines['top'].set_visible(False);ax.spines['right'].set_visible(False)
            handles,labels=rowaxes[0].get_legend_handles_labels()
            rowfig.legend(handles,labels,loc='lower center',ncol=2,bbox_to_anchor=(.5,-.18),frameon=False,fontsize=13)
            for ext in ['png','pdf','svg']:rowfig.savefig(out/f'round6-application-{host}-{section}.{ext}',dpi=220,bbox_inches='tight',facecolor='white')
            plt.close(rowfig)
    meta=dict(python=platform.python_version(),matplotlib=matplotlib.__version__,font_sha256=sha(a.font),render_font_sha256=sha(plot_font),
              audit_sha256=sha(a.audit),script_sha256=sha(__file__),scope='Measured checkpoints only; no inferred recovery points on curves. Error bars show 3-process range, not confidence intervals.')
    (out/'round6-plot.json').write_text(json.dumps(meta,indent=2)+'\n')
    temporary.cleanup()


if __name__=='__main__':main()
