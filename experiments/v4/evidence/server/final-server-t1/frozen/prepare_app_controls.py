"""Prepare Faiss persisted indexes and select controls on training queries."""
import argparse
from common import *
from application import APP_CONFIGS
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cpus',required=True);a=ap.parse_args();cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus));a.out.mkdir(parents=True,exist_ok=False);rows=[];setup={}
    for dataset in dict.fromkeys(c[0] for c in APP_CONFIGS):
        x,queries=data_load(a.data,dataset);s=time.perf_counter();f=FaissMethods(x,len(cpus));build=time.perf_counter()-s;saved=[]
        for name,index in [('faiss_flat',f.flat)]+([('faiss_sq8',f.sq)] if f.sq is not None else []):
            file=a.out/(dataset+'-'+name+'.index');s=time.perf_counter();f.faiss.write_index(index,str(file));saved.append(dict(name=name,seconds=time.perf_counter()-s,bytes=file.stat().st_size,sha256=sha(file)))
        setup[dataset]=dict(build_seconds=build,saved=saved)
        for _,nq,k in [c for c in APP_CONFIGS if c[0]==dataset]:
            q=np.ascontiguousarray(queries[query_splits()['train'][0][:nq]]);calls={name:lambda name=name:f.search(name,q,k) for name in f.names()}
            for name,call in calls.items():f.prepare(name,nq);call()
            raw,med=time_calls(calls,3,lambda name:f.prepare(name,nq));rows.append(dict(dataset=dataset,nq=nq,k=k,best_faiss=min(med,key=med.get),medians=med,raw=raw))
    dump(a.out/'SUCCESS.json',dict(status='passed',cpus=cpus,rows=rows,setup=setup,scope='Faiss control selection uses training queries, not application queries.'))
if __name__=='__main__':main()
