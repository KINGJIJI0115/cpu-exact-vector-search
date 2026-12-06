"""E1/E2/E3 development experiments; one fresh process per CPU resource group."""
import argparse,json,os,time,gc,resource
from pathlib import Path
from common import *
from pilot_baseline import CONFIGS

def main():
    ap=argparse.ArgumentParser()
    for key in ['data','cache','indexes','out','prior']:ap.add_argument('--'+key,type=Path,required=True)
    ap.add_argument('--cpus',required=True);a=ap.parse_args();cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus))
    a.out.mkdir(parents=True,exist_ok=False);a.indexes.mkdir(parents=True,exist_ok=True)
    prior=json.loads(a.prior.read_text())['chosen'];rows=[];setup={}
    for dataset in ['sift1m','glove25']:
        start=time.perf_counter();x,queries=data_load(a.data,dataset);load_seconds=time.perf_counter()-start
        start=time.perf_counter();index=SearchIndex(x);build_seconds=time.perf_counter()-start
        file=a.indexes/(dataset+'.v4idx');saved=index.save(file);payload=index.payload_bytes;stages=index.stages;index.close()
        io=[]
        for mapped in [False,True]:
            start=time.perf_counter();loaded=SearchIndex.load(file,mapped);elapsed=time.perf_counter()-start
            io.append(dict(mapped=mapped,load_seconds=elapsed,stages=loaded.stages));loaded.close()
        index=SearchIndex.load(file,mapped=True);index.configure(cpus);faiss=FaissMethods(x,len(cpus));v3=None
        if len(cpus)==1:
            from integrated import SearchIndex as V3
            v3=V3(x)
        setup[dataset]=dict(input_load_seconds=load_seconds,build_seconds=build_seconds,build_stages=stages,payload_bytes=payload,save=saved,io=io)
        for _,nq,k in [c for c in CONFIGS if c[0]==dataset]:
            q=np.ascontiguousarray(queries[query_splits()['train'][0][:nq]])
            od,oi,oracle=exact_oracles(x,q,k,None,a.cache)
            plans=index.plans(nq);calls={f'v4:{m}:{tq}:{tn}':lambda plan=(m,tq,tn):index.search(q,k,plan) for m,tq,tn in plans}
            for name in faiss.names():calls[name]=lambda name=name:faiss.search(name,q,k)
            if v3 is not None:calls['v3']=lambda:v3.forced(q,k,prior[f'{dataset}:{nq}:{k}'])
            def prepare(name):
                if name.startswith('faiss_'):faiss.prepare(name,nq)
            checks={}
            for name,call in calls.items():prepare(name);checks[name]=verify(x,q,k,call(),od,oi,name.startswith('v'))
            raw,med=time_calls(calls,3,prepare)
            best=min([name for name in med if name.startswith('v4:')],key=med.get);best_faiss=min(faiss.names(),key=med.get)
            row=dict(dataset=dataset,nq=nq,k=k,threads=len(cpus),best_plan=best,best_seconds=med[best],best_faiss=best_faiss,gain=med[best_faiss]/med[best],medians=med,raw=raw,checks=checks,oracle=oracle)
            rows.append(row);dump(a.out/f'{dataset}-q{nq}-k{k}.json',row)
            print(json.dumps({k:row[k] for k in ['dataset','nq','k','threads','best_plan','gain']}),flush=True)
        if v3:v3.close()
        index.close();del index,v3,faiss,x,queries;gc.collect()
    dump(a.out/'SUCCESS.json',dict(status='passed',scope='Development/selection queries only; three randomized repeats',cpus=cpus,setup=setup,rows=rows,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
if __name__=='__main__':main()
