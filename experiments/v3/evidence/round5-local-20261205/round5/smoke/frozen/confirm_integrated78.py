"""Frozen v3 public API versus every applicable Faiss path, 26 x 3 cases."""
import argparse
import csv
import hashlib
import json
import math
import os
import random
import statistics
import time
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
import numpy as np
import faiss
from threadpoolctl import threadpool_info
from integrated import SearchIndex, ROOT
from integrated_build import sha
from calibrate_integrated import query_splits
from calibrate import load_vectors
from oracle_cache import exact_oracles

SOURCES=['integrated.py','compact.py','candidate_registry.py','avx512_candidate.py',
         'avx512_candidate.cpp','halving_policy.py','calibrate_integrated.py',
         'build_compact.py','build_avx512.py','integrated_build.py','confirm_integrated78.py',
         'build/compact.so','build/avx512/candidate.so']


def dump(path,value): Path(path).write_text(json.dumps(value,indent=2)+'\n')


def verify(x,q,k,result,od,oi,custom):
    ds,ids=result
    assert ds.shape==ids.shape==(len(q),k) and np.all((ids>=0)&(ids<len(x)))
    assert all(len(set(row))==k for row in ids)
    truth=((x[ids].astype('float64')-q[:,None,:].astype('float64'))**2).sum(axis=2)
    np.testing.assert_allclose(ds,truth,rtol=1e-5,atol=1e-4)
    np.testing.assert_allclose(truth,od,rtol=0 if x.shape[1]==128 else 1e-5,atol=0 if x.shape[1]==128 else 1e-6)
    if custom and x.shape[1]==128:
        np.testing.assert_array_equal(ds,od);np.testing.assert_array_equal(ids,oi)
    return dict(correct=True,max_rank_gap=float(np.max(abs(truth-od))),max_distance_error=float(np.max(abs(ds-truth))))


def main():
    ap=argparse.ArgumentParser()
    for name in ['data','profile','cache','out']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--resume',action='store_true')
    ap.add_argument('--smoke',action='store_true',help='Only first course case; separate non-formal check')
    a=ap.parse_args();os.sched_setaffinity(0,{a.cpu});faiss.omp_set_num_threads(1)
    a.out.mkdir(parents=True,exist_ok=a.resume)
    scope=json.loads((ROOT/'autotune_v2/goal_scope.json').read_text())
    trained=set(random.Random(scope['baseline_seed']).sample(range(128,10000),256))
    ids=random.Random(scope['confirmation_seed']).sample([i for i in range(128,10000) if i not in trained],768)
    splits=query_splits();assert not set(ids)&set(sum(splits['train']+splits['validation'],[]))
    frozen={p:sha(ROOT/'experiments/v3'/p) for p in SOURCES}
    external={'profile':sha(a.profile),'scope':sha(ROOT/'autotune_v2/goal_scope.json'),
              'oracle':sha(ROOT/'autotune_v2/oracle_cache.py'),'adaptive':sha(ROOT/'autotune_v2/adaptive.py'),
              'legacy_library':sha(ROOT/'autotune_v2/build/libautotune.so')}
    payload=json.loads(a.profile.read_text())['payload']
    assert payload['complete'] and len(payload['entries'])==26
    expected=1 if a.smoke else 78
    manifest=dict(status='running',identity=payload['identity'],source_sha256=frozen,external_sha256=external,
                  cpu=a.cpu,query_indices=ids,splits=splits,scope=scope,expected_cases=expected,
                  repeats=scope['repeats'],blas_setting=os.environ.get('OPENBLAS_CORETYPE','default'),
                  faiss_version=faiss.__version__,faiss_compile_options=faiss.get_compile_options(),
                  faiss_default_threshold=faiss.cvar.distance_compute_blas_threshold,
                  timing='Public search including validation of inputs and allocation of outputs; build/calibration/reference outside timing; seven randomized interleaved repeats after correctness warmup.')
    if a.resume:
        previous=json.loads((a.out/'manifest.json').read_text())
        for key in manifest:
            if key!='status':assert previous[key]==manifest[key],key
    dump(a.out/'manifest.json',manifest)
    snapshot=a.out/'frozen';snapshot.mkdir(exist_ok=True)
    for p in SOURCES:
        if not p.endswith('.so'):
            target=snapshot/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/'experiments/v3'/p).read_bytes())
    (snapshot/'profile.json').write_bytes(a.profile.read_bytes())
    rows=[];setup={};start=time.perf_counter()
    for dataset in dict.fromkeys(c[0] for c in scope['configs']):
        if a.smoke and rows:break
        prefix='sift' if dataset=='sift1m' else 'glove'
        x=load_vectors(a.data/dataset/f'{prefix}_base.fvecs');queries=load_vectors(a.data/dataset/f'{prefix}_query.fvecs')
        assert list(x.shape)==[scope['datasets'][dataset]['n'],scope['datasets'][dataset]['d']]
        query_hash=hashlib.sha256(memoryview(queries).cast('B')).hexdigest()
        t=time.perf_counter();index=SearchIndex(x,profile=a.profile)
        assert index.profile_status=='matched'
        setup[dataset]=dict(index_seconds=time.perf_counter()-t,payload_bytes=index.payload_bytes,owned_float_bytes=index.owned_float_bytes,
                            database_hash=index.database_hash,query_sha256=query_hash)
        flat=faiss.IndexFlatL2(x.shape[1]);flat.add(x);sq=None
        if dataset=='sift1m':
            sq=faiss.IndexScalarQuantizer(128,faiss.ScalarQuantizer.QT_8bit_direct,faiss.METRIC_L2);sq.train(x);sq.add(x)
        try:
            for _,nq,k in [c for c in scope['configs'] if c[0]==dataset]:
                if a.smoke and rows:break
                for batch in range(3):
                    if a.smoke and rows:break
                    label=f'{dataset}_q{nq}_k{k}_b{batch}';target=a.out/(label+'.json')
                    if a.resume and target.exists():
                        old=json.loads(target.read_text());assert old['summary']['label']==label
                        rows.append(old['summary']);continue
                    assert sha(a.profile)==external['profile']
                    assert all(sha(ROOT/'experiments/v3'/p)==value for p,value in frozen.items())
                    selected_ids=ids[batch*256:batch*256+nq];q=np.ascontiguousarray(queries[selected_ids])
                    kind=index.prepare(q,k)[1];entry=index.entries[index.key(nq,k,kind)]
                    assert entry['validated'] and entry['query_file_sha256']==query_hash
                    od,oi,oracle=exact_oracles(x,q,k,None,a.cache)
                    def faiss_path(threshold):
                        previous=faiss.cvar.distance_compute_blas_threshold
                        try:faiss.cvar.distance_compute_blas_threshold=threshold;return flat.search(q,k)
                        finally:faiss.cvar.distance_compute_blas_threshold=previous
                    methods={'v3':lambda:index.search(q,k),'faiss_flat':lambda:flat.search(q,k),
                             'faiss_direct':lambda:faiss_path(10**9),'faiss_blas':lambda:faiss_path(0)}
                    if sq is not None:methods['faiss_sq8_direct']=lambda:sq.search(q,k)
                    checks={name:verify(x,q,k,call(),od,oi,name=='v3') for name,call in methods.items()}
                    assert index.last_mode==entry['mode']
                    raw=[];rng=random.Random(2026120500+len(rows))
                    for repeat in range(scope['repeats']):
                        order=list(methods);rng.shuffle(order)
                        for name in order:
                            t=time.perf_counter_ns();methods[name]();ms=(time.perf_counter_ns()-t)/1e6
                            raw.append(dict(method=name,repeat=repeat,ms=ms))
                    med={name:statistics.median(r['ms'] for r in raw if r['method']==name) for name in methods}
                    best=min(scope['faiss_methods'][dataset],key=med.get)
                    row=dict(label=label,dataset=dataset,q=nq,k=k,batch=batch,mode=entry['mode'],block=entry['block'],
                             custom_ms=med['v3'],best_faiss_method=best,best_faiss_ms=med[best],gain=med[best]/med['v3'],
                             faster_or_equal=med['v3']<=med[best],correct=True)
                    dump(target,dict(summary=row,medians_ms=med,raw=raw,checks=checks,query_indices=selected_ids,oracle=oracle))
                    rows.append(row);dump(a.out/'partial.json',rows)
                    print(f'{len(rows)}/{expected} {label} mode={entry["mode"]} gain={row["gain"]:.4f} best={best}',flush=True)
        finally:index.close()
        del index,flat,sq,x,queries
    assert len(rows)==expected and sha(a.profile)==external['profile']
    assert all(sha(ROOT/'experiments/v3'/p)==value for p,value in frozen.items())
    pools=threadpool_info();assert all(p['num_threads']==1 for p in pools) and faiss.omp_get_max_threads()==1
    with (a.out/'summary.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    dump(a.out/'setup.json',setup)
    manifest.update(status='passed',correct_cases=len(rows),faster_or_equal=sum(r['faster_or_equal'] for r in rows),
                    gain_min=min(r['gain'] for r in rows),gain_geomean=math.exp(statistics.mean(math.log(r['gain']) for r in rows)),
                    seconds=time.perf_counter()-start,threadpools=pools)
    dump(a.out/'manifest.json',manifest);dump(a.out/'SUCCESS.json',{k:manifest[k] for k in ['status','correct_cases','faster_or_equal','gain_min','gain_geomean','seconds']})
    print(json.dumps(json.loads((a.out/'SUCCESS.json').read_text())),flush=True)


if __name__=='__main__':main()
