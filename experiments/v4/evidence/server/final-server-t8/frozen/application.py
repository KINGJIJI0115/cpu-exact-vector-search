"""Fresh processes: first build, persisted reload, calibration and 1/10/100 batches."""
import argparse,subprocess,resource,math,gc
from common import *
from calibrate_v4 import calibrate_one
from benchmark import confirmation_ids

APP_CONFIGS=[('sift1m',1,10),('sift1m',128,100),('glove25',1,10),('glove25',128,10)]
def application_ids():
    scope=json.loads((ROOT/'autotune_v2/goal_scope.json').read_text());forbidden=set(confirmation_ids(scope))|set(sum(query_splits()['train']+query_splits()['validation'],[]))
    return random.Random(2026120617).sample([i for i in range(128,10000) if i not in forbidden],256)
def rss():
    for line in Path('/proc/self/status').read_text().splitlines():
        if line.startswith('VmRSS:'):return int(line.split()[1])
def child(a):
    start=time.perf_counter();cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus));stages={}
    prefix='sift' if a.dataset=='sift1m' else 'glove'
    s=time.perf_counter();queries=load_vectors(a.data/a.dataset/(prefix+'_query.fvecs'));q=np.ascontiguousarray(queries[application_ids()[:a.nq]]);stages['queries_read']=time.perf_counter()-s
    x=None
    if a.state in ['raw-fixed','raw-calibrate','load-calibrate','faiss-build','v3-fixed']:
        s=time.perf_counter();x=load_vectors(a.data/a.dataset/(prefix+'_base.fvecs'));stages['database_read']=time.perf_counter()-s
    index=None;f=None;calibration=None
    if a.state.startswith('faiss'):
        import faiss
        from threadpoolctl import threadpool_limits
        f=FaissMethods.__new__(FaissMethods);f.faiss=faiss;f.limit=threadpool_limits;f.threads=len(cpus);f.default_threshold=int(faiss.cvar.distance_compute_blas_threshold);f.configure_runtime()
        s=time.perf_counter()
        if a.state=='faiss-build':
            index=faiss.IndexScalarQuantizer(128,faiss.ScalarQuantizer.QT_8bit_direct,faiss.METRIC_L2) if a.method=='faiss_sq8' else faiss.IndexFlatL2(q.shape[1])
            if a.method=='faiss_sq8':index.train(x)
            index.add(x);stages['index_build']=time.perf_counter()-s;s=time.perf_counter();faiss.write_index(index,str(a.out/'created-faiss.index'));stages['index_save']=time.perf_counter()-s
        else:
            suffix='faiss_sq8' if a.method=='faiss_sq8' else 'faiss_flat';index=faiss.read_index(str(a.faiss_indexes/(a.dataset+'-'+suffix+'.index')));stages['index_load']=time.perf_counter()-s
        f.flat=index;f.sq=index if a.method=='faiss_sq8' else None;f.prepare(a.method,a.nq);call=lambda:index.search(q,a.k)
    elif a.state=='v3-fixed':
        from integrated import SearchIndex as V3
        s=time.perf_counter();index=V3(x,profile=a.v3_profile);stages['index_build_and_selection']=time.perf_counter()-s
        assert index.profile_status=='matched';call=lambda:index.search(q,a.k)
    else:
        s=time.perf_counter()
        if a.state.startswith('raw'):
            index=SearchIndex(x);stages['index_build']=time.perf_counter()-s;s=time.perf_counter();index.save(a.out/'created.v4idx');stages['index_save']=time.perf_counter()-s
        else:index=SearchIndex.load(a.indexes/(a.dataset+'.v4idx'),mapped=a.state!='copy-fixed');stages['index_load']=time.perf_counter()-s
        s=time.perf_counter();index.configure(cpus);stages['thread_pool']=time.perf_counter()-s
        if a.state.endswith('calibrate'):
            s=time.perf_counter();e,calibration=calibrate_one(index,x,queries,a.nq,a.k,a.cache);stages['calibration']=time.perf_counter()-s
        else:
            s=time.perf_counter();assert index.load_profile(a.profile)=='matched' and (a.nq,a.k) in index.selection;stages['selection_read']=time.perf_counter()-s
        call=lambda:index.search(q,a.k)
    del x;gc.collect();prepared=time.perf_counter();steady_rss=rss();times=[];milestones=[]
    for i in range(1,101):
        s=time.perf_counter();ds,ids=call();times.append(time.perf_counter()-s)
        if i in [1,10,100]:
            milestone=dict(batches=i,child_elapsed_seconds=time.perf_counter()-start,search_seconds=sum(times),last_batch_seconds=times[-1]);milestones.append(milestone);print(json.dumps({'milestone':milestone}),flush=True)
    np.savez(a.out/'result.npz',distances=ds,ids=ids)
    if index is not None and not a.state.startswith('faiss'):index.close()
    created=[dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in [a.out/'created.v4idx',a.out/'created-faiss.index'] if p.exists()]
    dump(a.out/'child.json',dict(status='passed',state=a.state,cpus=cpus,stages=stages,created_indexes=created,preparation_seconds=prepared-start,other_preparation_seconds=prepared-start-sum(stages.values()),
                               milestones=milestones,search_times=times,steady_rss_kib=steady_rss,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                               query_indices=application_ids()[:a.nq],calibration=calibration,faiss_method=a.method if f is not None else None))

def parent(a):
    a.out.mkdir(parents=True,exist_ok=False);cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus));configs=APP_CONFIGS if not a.smoke else APP_CONFIGS[:1];rows=[]
    pilot=json.loads(a.pilot.read_text());controls={(r['dataset'],r['nq'],r['k']):r['best_faiss'] for r in pilot['rows']}
    states=['raw-fixed','raw-calibrate','load-calibrate','copy-fixed','mmap-fixed','faiss-build','faiss-load']
    if len(cpus)==1 and a.v3_profile:states.insert(0,'v3-fixed')
    if a.smoke:states=['mmap-fixed','faiss-load']
    for dataset,nq,k in configs:
        # Correctness references are prepared in the parent, outside app timing.
        x,queries=data_load(a.data,dataset);q=np.ascontiguousarray(queries[application_ids()[:nq]]);od,oi,oracle=exact_oracles(x,q,k,None,a.cache)
        for repeat in range(1 if a.smoke else 3):
            order=list(states);random.Random(2026120607+repeat).shuffle(order)
            for state in order:
                out=a.out/f'{dataset}-q{nq}-k{k}-{state}-r{repeat}';out.mkdir()
                cmd=[sys.executable,str(Path(__file__).resolve()),'--child','--dataset',dataset,'--nq',str(nq),'--k',str(k),'--state',state,'--method',controls[(dataset,nq,k)],'--cpus',a.cpus]
                for name in ['data','cache','indexes','profile','faiss_indexes','v3_profile']:
                    if getattr(a,name) is not None:cmd+=['--'+name.replace('_','-'),str(getattr(a,name).resolve())]
                cmd+=['--out',str(out.resolve())];s=time.perf_counter();milestones=[];lines=[]
                with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as process:
                    for line in process.stdout:
                        lines.append(line)
                        try:item=json.loads(line)
                        except ValueError:continue
                        if 'milestone' in item:milestones.append(dict(**item['milestone'],parent_elapsed_seconds=time.perf_counter()-s))
                    code=process.wait()
                wall=time.perf_counter()-s;(out/'run.log').write_text(''.join(lines));assert code==0,(out,code)
                with np.load(out/'result.npz') as result:check=verify(x,q,k,(result['distances'],result['ids']),od,oi,not state.startswith('faiss'))
                child_record=json.loads((out/'child.json').read_text());row=dict(dataset=dataset,nq=nq,k=k,threads=len(cpus),state=state,repeat=repeat,wall_seconds=wall,milestones=milestones,correctness=check,child=child_record,oracle=oracle)
                dump(out/'record.json',row);rows.append(row);dump(a.out/'partial.json',rows);print(f'{dataset} Q{nq} {state} repeat{repeat} total100={milestones[-1]["parent_elapsed_seconds"]:.3f}s',flush=True)
                # Derived per-process indexes are disposable; hashes and sizes are retained.
                for name in ['created.v4idx','created-faiss.index']:
                    generated=out/name
                    if generated.exists():generated.unlink()
        del x,queries
    dump(a.out/'SUCCESS.json',dict(status='passed',cpus=cpus,records=len(rows),rows=rows,notes='Three fresh processes per state/configuration; 1/10/100 are cumulative milestones in each process. Parent elapsed includes interpreter/import and all application preparation. OS page cache is not flushed. Faiss path selected on development queries.'))

def main():
    ap=argparse.ArgumentParser()
    for name in ['data','cache','indexes','profile','out','faiss-indexes']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--v3-profile',type=Path);ap.add_argument('--cpus',required=True);ap.add_argument('--pilot',type=Path);ap.add_argument('--smoke',action='store_true');ap.add_argument('--child',action='store_true')
    ap.add_argument('--dataset');ap.add_argument('--nq',type=int);ap.add_argument('--k',type=int);ap.add_argument('--state');ap.add_argument('--method');a=ap.parse_args()
    if a.child:child(a)
    else:parent(a)
if __name__=='__main__':main()
