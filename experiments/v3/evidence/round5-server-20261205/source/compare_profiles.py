"""Paired selection-quality pilot on historical confirmation queries, never tunes."""
import argparse,json,os,random,statistics,sys,time
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'autotune_v2'))
import numpy as np
from adaptive import AdaptiveIndex,digest,read_profile
from calibrate import load_vectors,verify
from oracle_cache import exact_oracles

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--full',type=Path,required=True);ap.add_argument('--fast',type=Path,required=True);ap.add_argument('--cache',type=Path,required=True);ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();os.sched_setaffinity(0,{a.cpu});os.nice(15);a.out.mkdir(parents=True,exist_ok=False)
    profiles={}
    for name,path in [('full',a.full),('fast',a.fast)]:
        w=json.loads(path.read_text());assert w['sha256']==digest(w['payload']);assert w['payload']['complete'];profiles[name]=w['payload']
    scope=json.loads((ROOT/'autotune_v2/goal_scope.json').read_text());rows=[]
    for dataset in dict.fromkeys(c[0] for c in scope['configs']):
      prefix='sift' if dataset=='sift1m' else 'glove';x=load_vectors(a.data/dataset/(prefix+'_base.fvecs'));queries=load_vectors(a.data/dataset/(prefix+'_query.fvecs'))
      with AdaptiveIndex(x) as index:
        for p in profiles.values():assert p['identity']==index.facts
        for _,nq,k in [c for c in scope['configs'] if c[0]==dataset]:
          label=f'{dataset}_q{nq}_k{k}';indices=json.loads((ROOT/f'evidence/faiss78/{label}_b0.json').read_text())['validation']['query_indices'];q=queries[indices]
          key=index.key(nq,k,index.prepare(q,k)[1]);entries={name:p['entries'][key] for name,p in profiles.items()}
          od,oi,meta=exact_oracles(x,q,k,None,a.cache)
          def call(name):
              index.profile={'entries':{key:entries[name]}};return index.search(q,k)
          checks={name:verify(index,q,k,call(name),(od,oi)) for name in entries}
          same=entries['full']['mode']==entries['fast']['mode'];raw=[]
          if not same:
            rng=random.Random(2026120507)
            for rep in range(7):
              order=list(entries);rng.shuffle(order)
              for name in order:
                t=time.perf_counter_ns();call(name);ms=(time.perf_counter_ns()-t)/1e6;raw.append({'method':name,'repeat':rep,'ms':ms})
          med={name:statistics.median(r['ms'] for r in raw if r['method']==name) for name in entries} if raw else None
          rows.append({'label':label,'full_mode':entries['full']['mode'],'fast_mode':entries['fast']['mode'],'identical_mode':same,'gain_full_over_fast':med['full']/med['fast'] if med else None,'medians_ms':med,'validation':checks,'raw':raw,'query_indices':indices})
          (a.out/'results.json').write_text(json.dumps(rows,indent=2));print(label,rows[-1]['gain_full_over_fast'],flush=True)
      del index,x,queries
    (a.out/'SUCCESS.json').write_text(json.dumps({'status':'passed','configs':len(rows),'changed_modes':sum(not r['identical_mode'] for r in rows),'scope':'All 26 configs correctness; only different selected modes timed, paired 7 repeats. Historical confirmation batch 0, no post-hoc tuning; final 78-item confirmation remains separate.'},indent=2))
if __name__=='__main__':main()
