"""Budgeted two-level calibration; the prepared index goes directly into service."""
import argparse,fcntl,math
from common import *
import selection

def ordered_plans(index,nq,priors=()):
    plans=index.plans(nq);order=[];notes=[]
    topologies=sorted(set((p[1],p[2]) for p in plans),reverse=True)
    ranked={}
    for tq,tn in topologies:
        choices=[p for p in plans if p[1:]==(tq,tn)]
        sub=max(1,(nq+ tq-1)//tq)
        default=([303,300,202,201,203,200,7,100] if index.compact and sub>=8 else [7,100,121,120])
        candidates=[e for e in priors if e['database_hash']==index.database_hash]
        candidates.sort(key=lambda e:(abs(math.log2(max(1,e['nq']))-math.log2(sub)),e['nq']))
        preferred=[e['plan'][0] for e in candidates[:2]]
        modes=list(dict.fromkeys(preferred+default+[p[0] for p in choices]))
        ranked[(tq,tn)]=sorted(choices,key=lambda p:modes.index(p[0]))
        notes.append(dict(tq=tq,tn=tn,q_sub=sub,prior_modes=preferred))
    # One representative per topology first, then a second, before wider search.
    for depth in range(max(map(len,ranked.values()))):
        for t in topologies:
            if depth<len(ranked[t]):order.append(ranked[t][depth])
    return order,notes

def calibrate_one(index,x,queries,nq,k,cache,budget=6.0,priors=()):
    start=time.perf_counter();splits=query_splits();qhash=hashlib.sha256(memoryview(queries).cast('B')).hexdigest()
    stages=dict(oracle=0.,candidate=0.,training_check=0.,validation=0.);raw=[];oracles=[]
    training=[np.ascontiguousarray(queries[b[:nq]]) for b in splits['train']]
    answers=[]
    for q in training:
        s=time.perf_counter();od,oi,meta=exact_oracles(x,q,k,None,cache);stages['oracle']+=time.perf_counter()-s;answers.append((od,oi));oracles.append(meta)
    plans,prior_notes=ordered_plans(index,nq,priors);coarse={}
    # Half of the candidate-call budget screens plans, half refines finalists.
    for plan in plans:
        if coarse and stages['candidate']>=budget*.5:break
        s=time.perf_counter();result=index.search(training[0],k,plan);seconds=time.perf_counter()-s;stages['candidate']+=seconds
        raw.append(dict(stage='coarse',batch=0,plan=list(plan),repeat=0,seconds=seconds));coarse[plan]=seconds
        s=time.perf_counter();verify(x,training[0],k,result,*answers[0]);stages['training_check']+=time.perf_counter()-s
    finalists=sorted(coarse,key=coarse.get)[:2];fine={p:[[],[]] for p in finalists};rng=random.Random(20261206+nq+k)
    # Every finalist is measured on BOTH training batches before selection.
    for repeat in range(5):
        if repeat>=3:
            scores={p:math.exp(statistics.mean(math.log(statistics.median(v)) for v in fine[p])) for p in finalists}
            if len(scores)<2 or max(scores.values())/min(scores.values())>=selection.PROTOCOL['close_ratio'] or stages['candidate']>=budget:break
        if repeat>=1 and stages['candidate']>=budget:break
        for b,q in enumerate(training):
            shuffled=list(finalists);rng.shuffle(shuffled)
            for plan in shuffled:
                s=time.perf_counter();index.search(q,k,plan);sec=time.perf_counter()-s;stages['candidate']+=sec;fine[plan][b].append(sec)
                raw.append(dict(stage='fine',batch=b,plan=list(plan),repeat=repeat,seconds=sec))
    med={p:[statistics.median(v) for v in fine[p]] for p in finalists}
    incumbent=finalists[0];chosen=incumbent
    for plan in finalists[1:]:
        if all(med[incumbent][b]/med[plan][b]>=selection.PROTOCOL['improvement_ratio'] for b in range(2)):chosen=plan
    # The choice is frozen before reading validation queries; validation cannot retune.
    validations=[]
    for b,indices in enumerate(splits['validation']):
        q=np.ascontiguousarray(queries[indices[:nq]]);s=time.perf_counter();od,oi,meta=exact_oracles(x,q,k,None,cache);stages['oracle']+=time.perf_counter()-s;oracles.append(meta)
        s=time.perf_counter();check=verify(x,q,k,index.search(q,k,chosen),od,oi);stages['validation']+=time.perf_counter()-s
        validations.append(dict(batch=b,query_indices=indices[:nq],check=check))
    entry=dict(database_hash=index.database_hash,n=index.n,d=index.d,nq=nq,k=k,plan=list(chosen),validated=True,query_sha256=qhash)
    index.selection[(nq,k)]=chosen
    elapsed=time.perf_counter()-start
    return entry,dict(entry=entry,elapsed_seconds=elapsed,stages=stages,other_seconds=elapsed-sum(stages.values()),budget_seconds=budget,
                      budget_scope='Measured native/public search calls only; checked between complete coarse calls and complete fine rounds. Validation and oracle preparation separately timed.',
                      exhausted=stages['candidate']>=budget,available_plans=len(plans),measured_plans=len(coarse),prior=prior_notes,
                      raw=raw,fine_medians={':'.join(map(str,p)):v for p,v in med.items()},validation=validations,oracle_calls=oracles,
                      train_query_indices=[b[:nq] for b in splits['train']])

def main():
    ap=argparse.ArgumentParser()
    for name in ['data','cache','indexes','profile','out']:ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpus',required=True);ap.add_argument('--budget',type=float,default=6.0);ap.add_argument('--prior',type=Path);ap.add_argument('--configs');a=ap.parse_args()
    cpus=list(map(int,a.cpus.split(',')));os.sched_setaffinity(0,set(cpus));a.out.mkdir(parents=True,exist_ok=False);a.profile.parent.mkdir(parents=True,exist_ok=True)
    scope=json.loads((ROOT/'autotune_v2/goal_scope.json').read_text());configs=scope['configs'] if not a.configs else [[d,int(q),int(k)] for d,q,k in [v.split(':') for v in a.configs.split(',')]]
    if not all(c in scope['configs'] for c in configs) or not math.isfinite(a.budget) or a.budget<=0:raise ValueError('Invalid configuration/budget')
    start=time.perf_counter();facts=selection.identity(cpus);prior_entries=[]
    if a.prior:
        wrapped=json.loads(a.prior.read_text());prior=wrapped['payload'];old=prior['identity']
        if wrapped['sha256']!=selection.digest(prior) or any(old[k]!=facts[k] for k in ['cpu','machine','sources','protocol']) or old['threads']!=1:raise ValueError('Incompatible single-thread prior')
        prior_entries=list(prior['entries'].values())
    with a.profile.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        payload,reason=selection.read(a.profile,facts);payload=payload or dict(schema=1,complete=True,identity=facts,entries={});records=[];setup={}
        for dataset in dict.fromkeys(c[0] for c in configs):
            s=time.perf_counter();x,queries=data_load(a.data,dataset);data_seconds=time.perf_counter()-s
            file=a.indexes/(dataset+'.v4idx');s=time.perf_counter()
            if file.exists():index=SearchIndex.load(file)
            else:index=SearchIndex(x);index.save(file)
            index.configure(cpus);setup[dataset]=dict(data_seconds=data_seconds,index_seconds=time.perf_counter()-s,stages=index.stages,index_sha256=sha(file))
            qhash=hashlib.sha256(memoryview(queries).cast('B')).hexdigest()
            try:
                for _,nq,k in [c for c in configs if c[0]==dataset]:
                    label=f'{dataset}-q{nq}-k{k}';old=payload['entries'].get(selection.key(index,nq,k))
                    if old and old['query_sha256']==qhash:
                        records.append(dict(label=label,status='reused',entry=old));continue
                    priors=prior_entries or list(payload['entries'].values()) if len(cpus)==1 else prior_entries
                    entry,record=calibrate_one(index,x,queries,nq,k,a.cache,a.budget,priors);payload['entries'][selection.key(index,nq,k)]=entry
                    dump(a.out/(label+'.json'),record);records.append(dict(label=label,status='calibrated',entry=entry,seconds=record['elapsed_seconds']))
                    print(json.dumps(records[-1]),flush=True)
            finally:index.close()
        selection.save(a.profile,payload)
    dump(a.out/'SUCCESS.json',dict(status='passed',identity=facts,configs=configs,records=records,setup=setup,profile_status=reason,elapsed_seconds=time.perf_counter()-start))
if __name__=='__main__':main()
