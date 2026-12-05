"""Same-process randomized v2 vs compact public-search pilot, archived modes."""
import argparse,hashlib,json,os,random,statistics,sys,time
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
import numpy as np
from compact import CompactIndex,ROOT
sys.path.insert(0,str(ROOT/'autotune_v2'))
from adaptive import AdaptiveIndex
from oracle_cache import exact_oracles
from memory_compact import fvecs

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--profile',type=Path,required=True);ap.add_argument('--cache',type=Path,required=True);ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();os.sched_setaffinity(0,{a.cpu});os.nice(15);a.out.mkdir(parents=True,exist_ok=False)
    x=fvecs(a.data/'sift1m/sift_base.fvecs');queries=fvecs(a.data/'sift1m/sift_query.fvecs');rows=[]
    payload=json.loads(a.profile.read_text())['payload'];entries={e['label']:e for e in payload['entries'].values()}
    with AdaptiveIndex(x) as old,CompactIndex(x) as new:
      for nq,k in [(1,10),(4,10),(8,10),(128,1),(128,100),(256,100)]:
        label=f'sift1m_q{nq}_k{k}';entry=entries[label]
        indices=json.loads((ROOT/f'evidence/faiss78/{label}_b0.json').read_text())['validation']['query_indices'];q=queries[indices]
        old.profile={'entries':{old.key(nq,k,'byte'):entry}};new.profile={new.key(nq,k):entry}
        od,oi,meta=exact_oracles(x,q,k,None,a.cache)
        methods={'v2':lambda:old.search(q,k),'compact':lambda:new.search(q,k)}
        for call in methods.values():
            ds,ids=call();np.testing.assert_array_equal(ds,od);np.testing.assert_array_equal(ids,oi)
        raw=[];rng=random.Random(2026120505)
        for rep in range(7):
            order=list(methods);rng.shuffle(order)
            for method in order:
                start=time.perf_counter_ns();methods[method]();ms=(time.perf_counter_ns()-start)/1e6
                raw.append({'repeat':rep,'method':method,'ms':ms})
        med={m:statistics.median(r['ms'] for r in raw if r['method']==m) for m in methods}
        rows.append({'label':label,'mode':entry['mode'],'block':entry['block'],'medians_ms':med,'v2_over_compact':med['v2']/med['compact'],'correct':True,'raw':raw,'query_indices':indices,'oracle':meta});(a.out/'results.json').write_text(json.dumps(rows,indent=2));print(label,rows[-1]['v2_over_compact'],flush=True)
    (a.out/'SUCCESS.json').write_text(json.dumps({'status':'passed','cases':len(rows),'repeats':7,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'scope':'pilot: historical batch-0 queries, same host archived v2 modes applied to both layouts; no new tuning or Faiss ranking claim'},indent=2))
if __name__=='__main__':main()
