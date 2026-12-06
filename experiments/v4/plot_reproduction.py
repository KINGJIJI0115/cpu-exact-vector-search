"""Plot the actual results of one machine's reproduction run."""
import argparse,json,math,statistics
from pathlib import Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--group',action='append',required=True,help='T=completed-confirmation-directory');ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows=[]
    for item in a.group:
        t,folder=item.split('=',1);path=Path(folder);s=json.loads((path/'SUCCESS.json').read_text());assert s['status']=='passed'
        data=json.loads((path/'partial.json').read_text());assert len(data)==s['correct_cases'] and all(v['correct'] for v in data)
        rows.append(dict(threads=int(t),cases=len(data),gain=s['gain_geomean'],minimum=s['gain_min'],wins=s['faster_or_equal']))
    a.out.mkdir(parents=True,exist_ok=True);fig,axes=plt.subplots(1,2,figsize=(9.4,3.7))
    x=list(range(len(rows)));labels=[f"T={r['threads']}\n{r['cases']} cases" for r in rows]
    axes[0].bar(x,[r['gain'] for r in rows],color='#2563eb');axes[0].axhline(1,color='#ea580c',ls='--');axes[0].set_ylabel('Fastest Faiss / own (geometric mean)')
    axes[1].bar(x,[r['wins'] for r in rows],color='#16a34a');axes[1].set_ylabel('Cases at least as fast as Faiss')
    for ax in axes:ax.set_xticks(x,labels);ax.spines['top'].set_visible(False);ax.spines['right'].set_visible(False)
    fig.tight_layout();fig.savefig(a.out/'performance.png',dpi=170);plt.close(fig)
    (a.out/'performance.json').write_text(json.dumps(rows,indent=2)+'\n')

if __name__=='__main__':main()
