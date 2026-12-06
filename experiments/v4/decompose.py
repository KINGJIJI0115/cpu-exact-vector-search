"""Untuned development-query decomposition with a frozen selected kernel."""
import argparse
from common import *
from pilot_baseline import CONFIGS
def main():
    ap=argparse.ArgumentParser()
    for key in ['data','indexes','profile','out']:ap.add_argument('--'+key,type=Path,required=True)
    ap.add_argument('--cpus',required=True);a=ap.parse_args();cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus));rows=[]
    for dataset in ['sift1m','glove25']:
        prefix='sift' if dataset=='sift1m' else 'glove';queries=load_vectors(a.data/dataset/(prefix+'_query.fvecs'))
        with SearchIndex.load(a.indexes/(dataset+'.v4idx')) as idx:
            idx.configure(cpus);assert idx.load_profile(a.profile)=='matched'
            for _,nq,k in [c for c in CONFIGS if c[0]==dataset]:
                q=np.ascontiguousarray(queries[query_splits()['train'][0][:nq]]);selected=idx.selection[(nq,k)]
                for plan in [p for p in idx.plans(nq) if p[0]==selected[0]]:
                    idx.search(q,k,plan);raw=[]
                    for repeat in range(7):
                        s=time.perf_counter();cpu=time.process_time();idx.search(q,k,plan);cpu_seconds=time.process_time()-cpu;elapsed=time.perf_counter()-s;parts=idx.stats()
                        raw.append(dict(repeat=repeat,wall_seconds=elapsed,cpu_seconds=cpu_seconds,**parts,
                                        remainder_seconds=elapsed-parts['scan_max']-parts['merge']))
                    rows.append(dict(dataset=dataset,nq=nq,k=k,threads=len(cpus),plan=list(plan),selected=list(plan)==list(selected),raw=raw))
    dump(a.out,dict(status='passed',cpus=cpus,rows=rows,scope='Scan includes local distance, Top-K and ID adjustment; merge includes final copying/K-way merge. Remainder combines input checks, allocation, scheduling and synchronization. Parallel scan timers overlap; do not add scan_sum to wall time.'))
if __name__=='__main__':main()
