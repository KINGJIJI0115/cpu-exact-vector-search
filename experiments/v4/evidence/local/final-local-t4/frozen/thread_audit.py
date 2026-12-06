"""Observe task CPU time and affinity outside performance timings."""
import argparse
from common import *
def tasks():
    out={}
    for p in Path('/proc/self/task').iterdir():
        try:
            fields=(p/'stat').read_text().rsplit(')',1)[1].split()
            out[int(p.name)]={'ticks':int(fields[11])+int(fields[12]),'cpus':sorted(os.sched_getaffinity(int(p.name)))}
        except (FileNotFoundError,ProcessLookupError):pass
    return out
def measure(call,seconds=.5):
    call();before=tasks();start=time.perf_counter();calls=0
    while time.perf_counter()-start<seconds:call();calls+=1
    elapsed=time.perf_counter()-start;after=tasks();active=[]
    for tid,v in after.items():
        ticks=v['ticks']-before.get(tid,{'ticks':0})['ticks']
        if ticks:active.append(dict(tid=tid,cpu_seconds=ticks/os.sysconf('SC_CLK_TCK'),cpus=v['cpus']))
    return dict(calls=calls,wall_seconds=elapsed,active_tasks=active,total_cpu_seconds=sum(r['cpu_seconds'] for r in active))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cpus',required=True);a=ap.parse_args()
    cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus));x,queries=data_load(a.data,'sift1m');index=SearchIndex(x);index.configure(cpus);f=FaissMethods(x,len(cpus));rows=[]
    for nq in [1,8,128]:
        q=np.ascontiguousarray(queries[query_splits()['train'][0][:nq]])
        for name in ['v4']+f.names():
            if name=='v4':call=lambda:index.search(q,10)
            else:f.prepare(name,nq);call=lambda:f.search(name,q,10)
            row=dict(nq=nq,method=name,measurement=measure(call))
            if name!='v4':row.update(pools=f.pools(),omp=f.faiss.omp_get_max_threads(),threshold=f.faiss.cvar.distance_compute_blas_threshold)
            assert all(set(v['cpus'])<=set(cpus) for v in row['measurement']['active_tasks'])
            rows.append(row)
    index.close();dump(a.out,dict(status='passed',cpus=cpus,default_threshold=f.default_threshold,rows=rows,notes='Task CPU ticks quantify actual active workers; short idle/sleeping runtime threads excluded. No nested active OpenMP teams.'))
if __name__=='__main__':main()
