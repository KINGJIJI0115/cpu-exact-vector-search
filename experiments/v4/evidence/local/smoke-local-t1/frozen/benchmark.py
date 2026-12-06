"""Frozen 26 x 3 confirmation; seven interleaved calls, unchanged query partition."""
import argparse,csv,math,shutil
from common import *
import selection

def confirmation_ids(scope):
    trained=set(random.Random(scope['baseline_seed']).sample(range(128,10000),256))
    ids=random.Random(scope['confirmation_seed']).sample([i for i in range(128,10000) if i not in trained],768)
    assert not set(ids)&set(sum(query_splits()['train']+query_splits()['validation'],[]))
    return ids

def main():
    ap=argparse.ArgumentParser()
    for name in ['data','cache','indexes','profile','out']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpus',required=True);ap.add_argument('--v3-profile',type=Path);ap.add_argument('--smoke',action='store_true');ap.add_argument('--resume',action='store_true');a=ap.parse_args()
    cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus));a.out.mkdir(parents=True,exist_ok=a.resume)
    scope=json.loads((ROOT/'autotune_v2/goal_scope.json').read_text());ids=confirmation_ids(scope)
    configs=[scope['configs'][0],scope['configs'][8]] if a.smoke else scope['configs'];batches=1 if a.smoke else 3
    facts=selection.identity(cpus);payload,status=selection.read(a.profile,facts)
    if status!='matched':raise ValueError('Profile must match before frozen confirmation: '+status)
    profile_hash=sha(a.profile);frozen={str(p.relative_to(HERE)):sha(p) for p in HERE.rglob('*') if p.is_file() and (p.parent==HERE and p.suffix=='.py' or p.parent==HERE/'src')}
    manifest=dict(status='running',identity=facts,profile_sha256=profile_hash,source_sha256=frozen,cpus=cpus,
                  query_indices=ids,configs=configs,batches=batches,repeats=7,blas_setting=os.environ.get('OPENBLAS_CORETYPE','default'),
                  timing='Public search, input checks and output allocation; configuration/validation/index preparation outside query timer.',
                  threads='OMP T, BLAS T, nested active OpenMP teams disabled. Fixed CPU set inherited by native workers.',
                  faiss_paths='Installed default; direct-threshold=1e9; BLAS-threshold=0; exact SQ8. Faiss 1.15.1 database-parallel dispatcher for Q<T may precede the threshold.')
    if a.resume:
        previous=json.loads((a.out/'manifest.json').read_text())
        for k,v in manifest.items():
            if k!='status':assert previous[k]==v,k
    dump(a.out/'manifest.json',manifest);snapshot=a.out/'frozen';snapshot.mkdir(exist_ok=True)
    for name in frozen:
        t=snapshot/name;t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(HERE/name,t)
    shutil.copy2(a.profile,snapshot/'profile.json');rows=[];setup={};started=time.perf_counter()
    for dataset in dict.fromkeys(c[0] for c in configs):
        x,queries=data_load(a.data,dataset);query_hash=hashlib.sha256(memoryview(queries).cast('B')).hexdigest()
        s=time.perf_counter();index=SearchIndex.load(a.indexes/(dataset+'.v4idx'));index.configure(cpus)
        assert index.load_profile(a.profile,query_hash)=='matched'
        setup[dataset]=dict(index_seconds=time.perf_counter()-s,index_stages=index.stages,database_hash=index.database_hash,query_sha256=query_hash,payload_bytes=index.payload_bytes)
        f=FaissMethods(x,len(cpus));v3=None
        if len(cpus)==1 and a.v3_profile:
            from integrated import SearchIndex as V3
            v3=V3(x,profile=a.v3_profile)
            if v3.profile_status!='matched':raise ValueError('v3 profile identity mismatch: '+v3.profile_status)
        try:
            for _,nq,k in [c for c in configs if c[0]==dataset]:
                if (nq,k) not in index.selection:raise ValueError('Missing selected configuration')
                for batch in range(batches):
                    label=f'{dataset}-q{nq}-k{k}-b{batch}';target=a.out/(label+'.json')
                    if a.resume and target.exists():rows.append(json.loads(target.read_text())['summary']);continue
                    selected=ids[batch*256:batch*256+nq];q=np.ascontiguousarray(queries[selected]);od,oi,oracle=exact_oracles(x,q,k,None,a.cache)
                    calls={'v4':lambda:index.search(q,k)}
                    for name in f.names():calls[name]=lambda name=name:f.search(name,q,k)
                    if v3 is not None:calls['v3']=lambda:v3.search(q,k)
                    def prepare(name):
                        if name.startswith('faiss'):f.prepare(name,nq)
                    checks={};thread_settings={}
                    for name,call in calls.items():
                        prepare(name);checks[name]=verify(x,q,k,call(),od,oi,name.startswith('v'))
                        if name.startswith('faiss'):thread_settings[name]=dict(omp=f.faiss.omp_get_max_threads(),pools=f.pools(),threshold=f.faiss.cvar.distance_compute_blas_threshold)
                    raw,med=time_calls(calls,7,prepare,seed=2026120600+len(rows));best=min(f.names(),key=med.get)
                    # Separate decomposition sample after timings; it does not drive selection.
                    index.search(q,k);stats=index.stats()
                    row=dict(dataset=dataset,nq=nq,k=k,batch=batch,threads=len(cpus),plan=list(index.last_plan),seconds=med['v4'],
                             best_faiss=best,faiss_seconds=med[best],gain=med[best]/med['v4'],faster_or_equal=med['v4']<=med[best],correct=True,
                             v3_seconds=med.get('v3'),gain_vs_v3=med.get('v3',med['v4'])/med['v4'] if v3 is not None else None)
                    dump(target,dict(summary=row,raw=raw,medians=med,checks=checks,thread_settings=thread_settings,query_indices=selected,oracle=oracle,native_stages=stats))
                    rows.append(row);dump(a.out/'partial.json',rows);print(f'{len(rows)}/{len(configs)*batches} {label} T{len(cpus)} gain={row["gain"]:.3f}',flush=True)
        finally:
            index.close()
            if v3 is not None:v3.close()
        del x,queries,f,index,v3
    assert len(rows)==len(configs)*batches and sha(a.profile)==profile_hash and selection.identity(cpus)==facts
    assert all(sha(HERE/p)==v for p,v in frozen.items())
    with (a.out/'summary.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    dump(a.out/'setup.json',setup)
    result=dict(status='passed',correct_cases=len(rows),faster_or_equal=sum(r['faster_or_equal'] for r in rows),gain_min=min(r['gain'] for r in rows),
                gain_geomean=math.exp(statistics.mean(math.log(r['gain']) for r in rows)),elapsed_seconds=time.perf_counter()-started)
    manifest.update(result);dump(a.out/'manifest.json',manifest);dump(a.out/'SUCCESS.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
