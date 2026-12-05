"""Train four explicit candidates, freeze one, then compare held-out batches."""
import argparse
import hashlib
import json
import math
import os
import random
import statistics
import sys
import time
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
from compact import CompactIndex, ROOT
from avx512_candidate import Candidate, VARIANTS
from calibrate_integrated import query_splits
from adaptive import host_facts, digest
from calibrate import load_vectors
from oracle_cache import exact_oracles
import numpy as np


def dump(path, value): Path(path).write_text(json.dumps(value, indent=2) + '\n')
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def timed(methods, q, x, k, answers, repeats, seed):
    od, oi = answers
    checks = {}
    for name, call in methods.items():
        ds, ids = call()
        assert np.all((ids >= 0) & (ids < len(x))) and all(len(set(row)) == k for row in ids)
        truth = ((x[ids].astype('float64') - q[:,None,:].astype('float64'))**2).sum(axis=2)
        np.testing.assert_array_equal(truth, od)
        np.testing.assert_allclose(ds, truth, rtol=1e-5, atol=1e-4)
        if name != 'faiss_blas':
            np.testing.assert_array_equal(ds, od)
            np.testing.assert_array_equal(ids, oi)
        checks[name] = True
    rng = random.Random(seed)
    raw = []
    for repeat in range(repeats):
        order = list(methods); rng.shuffle(order)
        for name in order:
            start = time.perf_counter_ns(); methods[name](); elapsed = (time.perf_counter_ns()-start)/1e6
            raw.append(dict(method=name, repeat=repeat, ms=elapsed))
    return dict(medians_ms={n: statistics.median(r['ms'] for r in raw if r['method']==n) for n in methods}, raw=raw, checks=checks)


def main():
    ap = argparse.ArgumentParser()
    for name in ['data','cache','profile','selection','out']: ap.add_argument('--'+name, type=Path, required=True)
    ap.add_argument('--phase', choices=['train','confirm'], required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args(); os.sched_setaffinity(0,{a.cpu}); a.out.mkdir(parents=True,exist_ok=False)
    sources = {n: sha(ROOT/'experiments/v3'/n) for n in ['avx512_candidate.cpp','avx512_candidate.py','pilot_avx512.py','build_avx512.py','build/avx512/candidate.so','build/compact.so']}
    old = json.loads(a.profile.read_text()); assert old['sha256'] == digest(old['payload'])
    facts = host_facts()
    assert facts['cpu']['model name'] == old['payload']['identity']['cpu']['model name']
    assert sha(ROOT/'autotune_v2/src/autotune_kernels.cpp') == old['payload']['identity']['src/autotune_kernels.cpp']
    entries = {r['label']:r for r in old['payload']['entries'].values()}
    x = load_vectors(a.data/'sift1m/sift_base.fvecs')
    queries = load_vectors(a.data/'sift1m/sift_query.fvecs')
    with CompactIndex(x) as index:
        candidate = Candidate(index)
        if not candidate.available:
            dump(a.out/'SKIPPED.json',dict(reason='AVX-512F/BW unavailable',host=facts,sources=sources)); return
        config = dict(host=facts,sources=sources,database_hash=index.database_hash,blas=os.environ.get('OPENBLAS_CORETYPE','default'),phase=a.phase)
        dump(a.out/'plan.json',config)
        if a.phase == 'train':
            assert not a.selection.exists()
            rows = []
            for batch, ids in enumerate(query_splits()['train']):
                q = np.ascontiguousarray(queries[ids[:128]]); k=100
                od, oi, meta = exact_oracles(x,q,k,None,a.cache)
                methods = {f'r{r}_b{b}':lambda r=r,b=b:candidate.search(q,k,r,b) for r,b in VARIANTS}
                methods['avx2'] = lambda:index.forced(q,k,entries['sift1m_q128_k100']['mode'])
                row=timed(methods,q,x,k,(od,oi),3,2026120510+batch)
                row.update(query_indices=ids[:128],oracle=meta); rows.append(row)
                dump(a.out/'training.json',rows); print('TRAIN',batch,row['medians_ms'],flush=True)
            best=min([n for n in methods if n!='avx2'],key=lambda n:sum(math.log(r['medians_ms'][n]) for r in rows))
            shape=next([r,b] for r,b in VARIANTS if f'r{r}_b{b}'==best)
            dump(a.selection,dict(status='frozen',shape=shape,name=best,sources=sources,database_hash=index.database_hash,
                                  host=facts,query_indices=[r['query_indices'] for r in rows],selection_rule='minimum geometric mean across two training batches; four preset variants'))
            dump(a.out/'SUCCESS.json',dict(status='passed',selected=best)); return
        frozen=json.loads(a.selection.read_text()); frozen_sha=sha(a.selection)
        assert frozen['sources']==sources and frozen['database_hash']==index.database_hash and frozen['host']==facts
        import faiss
        from threadpoolctl import threadpool_info
        faiss.omp_set_num_threads(1); faiss.cvar.distance_compute_blas_threshold=0
        flat=faiss.IndexFlatL2(128); flat.add(x)
        scope=json.loads((ROOT/'autotune_v2/goal_scope.json').read_text())
        oldtrain=set(random.Random(scope['baseline_seed']).sample(range(128,10000),256))
        testids=random.Random(scope['confirmation_seed']).sample([i for i in range(128,10000) if i not in oldtrain],768)
        blocked=set(sum(query_splits()['train']+query_splits()['validation'],[]))
        assert not set(testids)&blocked
        rows=[]
        for nq,k in [(128,1),(128,100),(256,100)]:
            label=f'sift1m_q{nq}_k{k}'; oldmode=entries[label]['mode']
            for batch in range(3):
                ids=testids[batch*256:batch*256+nq]; q=np.ascontiguousarray(queries[ids])
                od,oi,meta=exact_oracles(x,q,k,None,a.cache)
                methods={'avx2':lambda:index.forced(q,k,oldmode),'avx512':lambda:candidate.search(q,k,*frozen['shape']),'faiss_blas':lambda:flat.search(q,k)}
                row=timed(methods,q,x,k,(od,oi),5,2026120520+batch)
                row.update(label=label,batch=batch,old_mode=oldmode,query_indices=ids,oracle=meta)
                rows.append(row); dump(a.out/'results.json',rows)
                print(label,batch,row['medians_ms'],flush=True)
        pools=threadpool_info(); assert all(p['num_threads']==1 for p in pools)
        assert sha(a.selection)==frozen_sha
        dump(a.out/'SUCCESS.json',dict(status='passed',cases=len(rows),selection_sha256=frozen_sha,
                                      faiss_version=faiss.__version__,threadpools=pools,
                                      scope='Three large-Q configs, three independent held-out batches, five interleaved timings; prototype forced API, not formal 78-case confirmation'))


if __name__=='__main__': main()
