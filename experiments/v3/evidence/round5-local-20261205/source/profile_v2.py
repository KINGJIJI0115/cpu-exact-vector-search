"""Re-profile the actual v2 integer-dot kernels; diagnostic counts are sampled."""
import argparse,ctypes as ct,hashlib,inspect,json,os,random,shutil,statistics,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'experiments/v2'))
import build_profile as bp
from profile_bottlenecks import Native,vectors

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--profile',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cpu',type=int,required=True);a=ap.parse_args()
    os.sched_setaffinity(0,{a.cpu});os.nice(15);a.out.mkdir(parents=True,exist_ok=False)
    src=ROOT/'autotune_v2/src/autotune_kernels.cpp';s=src.read_text()
    ns=bp.__dict__.copy();fn=inspect.getsource(bp.instrument).replace("['byte_search','byte128_search']","['byte_search','byte128_search','dot128_search','fixed25_search']")
    fn=fn.replace("needle='        __m256i acc[R][S];'","needle='        __m256 acc[R][S];' if name=='fixed25_search' else '        __m256i acc[R][S];'")
    exec(fn,ns)
    normalized=s.replace('float* ds,int* ids) {','float* ds,int* ids){').replace('for(int r=0;r<std::min(R,nq-qa);++r) {','for(int r=0;r<std::min(R,nq-qa);++r){')
    diagnostic=ns['instrument'](normalized)
    shutil.copy2(ROOT/'autotune_v2/src/benchmark.cpp',a.out/'benchmark.cpp')
    (a.out/'diagnostic.cpp').write_text(diagnostic)
    flags=['-std=c++17','-O3','-mavx2','-mfma','-ffp-contract=off','-shared','-fPIC']
    subprocess.run(['g++',*flags,str(a.out/'diagnostic.cpp'),'-o',str(a.out/'diagnostic.so')],check=True)
    payload=json.loads(a.profile.read_text())['payload'];entries={e['label']:e for e in payload['entries'].values()}
    x=vectors(a.data/'sift1m/sift_base.fvecs');queries=vectors(a.data/'sift1m/sift_query.fvecs')
    control=Native(ROOT/'autotune_v2/build/libautotune.so',x);diag=Native(a.out/'diagnostic.so',x,True)
    rows=[];summary=[];rng=random.Random(2026120503)
    try:
      current_dataset='sift1m'
      for dataset,nq,k in [('sift1m',1,10),('sift1m',128,100),('sift1m',256,100),('glove25',1,10),('glove25',128,10)]:
        if dataset!=current_dataset:
            control.close();diag.close();del x,queries
            x=vectors(a.data/'glove25/glove_base.fvecs');queries=vectors(a.data/'glove25/glove_query.fvecs')
            control=Native(ROOT/'autotune_v2/build/libautotune.so',x);diag=Native(a.out/'diagnostic.so',x,True);current_dataset=dataset
        label=f'{dataset}_q{nq}_k{k}';e=entries[label];mode=201 if e['mode']==203 else 200 if e['mode'] in [200,201,202] else e['mode'];block=e['block']
        ids=json.loads((ROOT/f'evidence/faiss78/{label}_b0.json').read_text())['validation']['query_indices'];q=queries[ids]
        ds,ii,_,_=control.search(q,k,mode,block)
        for rep in range(3):
          periods=[0,128,512];rng.shuffle(periods)
          for period in periods:
            start=time.perf_counter_ns();prepared=q.copy();assert __import__('numpy').isfinite(prepared).all()
            if dataset=='sift1m':assert ((prepared>=0)&(prepared<=255)&(prepared==__import__('numpy').floor(prepared))).all()
            prep=(time.perf_counter_ns()-start)/1e6
            d,i,ms,stats=(control if period==0 else diag).search(prepared,k,mode,block,period or 128,rep*991+31)
            __import__('numpy').testing.assert_array_equal(d,ds);__import__('numpy').testing.assert_array_equal(i,ii)
            rows.append(dict(label=label,mode=e['mode'],block=block,period=period,repeat=rep,native_ms=ms,python_prepare_ms=prep,**stats))
        base=statistics.median(r['native_ms'] for r in rows if r['label']==label and r['period']==0)
        for period in [128,512]:
            rr=[r for r in rows if r['label']==label and r['period']==period];distance=sum(r['distance_ns'] for r in rr);selection=sum(r['selection_ns'] for r in rr)
            summary.append(dict(label=label,mode=e['mode'],block=block,period=period,control_ms=base,overhead_ratio=statistics.median(r['native_ms'] for r in rr)/base,distance_share=distance/(distance+selection),selection_share=selection/(distance+selection),prepare_ms=statistics.median(r['prepare_ns']/1e6 for r in rr),finalize_ms=statistics.median(r['finalize_ns']/1e6 for r in rr)))
        (a.out/'raw.json').write_text(json.dumps(rows,indent=2));(a.out/'summary.json').write_text(json.dumps(summary,indent=2));print(label,'profile complete',flush=True)
    finally:control.close();diag.close()
    (a.out/'SUCCESS.json').write_text(json.dumps({'status':'passed','control_source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'cases':5,'periods':[128,512],'scope':'sampled distance excludes reduction; selection includes reduction, norm finishing, mask and heap. Preparation/final sorting separate. Compared to uninstrumented control; diagnostic counts are not PMU hardware events.'},indent=2))

if __name__=='__main__':main()
