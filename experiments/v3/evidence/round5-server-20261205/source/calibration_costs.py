"""Instrument preserved v2 calibration with exclusive phase timers.

The original candidate search/selection code is executed unchanged, except for
an explicitly recorded optional config subset. Nested validation work is charged
to oracle_validation, not counted again in training/heldout phases.
"""
import argparse,contextlib,hashlib,json,os,sys,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

class Meter:
    def __init__(self):self.stack=[];self.totals={};self.calls={}
    @contextlib.contextmanager
    def phase(self,name):
        node=[time.perf_counter(),0.0];self.stack.append(node)
        try:yield
        finally:
            total=time.perf_counter()-node[0];self.stack.pop()
            self.totals[name]=self.totals.get(name,0)+total-node[1]
            self.calls[name]=self.calls.get(name,0)+1
            if self.stack:self.stack[-1][1]+=total
    def wrap(self,name,func):
        def run(*args,**kwargs):
            with self.phase(name):return func(*args,**kwargs)
        return run

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--configs',help='dataset:q:k, ...; omit for all 26');ap.add_argument('--cost-out',type=Path,required=True);ap.add_argument('--strategy',choices=['full','halving'],default='full');ap.add_argument('--oracle-cache',type=Path,help='Separate answer cache for explicit cold/warm experiments')
    a,rest=ap.parse_known_args();chosen=[(d,int(q),int(k)) for d,q,k in (s.split(':') for s in a.configs.split(','))] if a.configs else None
    allowed={tuple(c) for c in json.loads((ROOT/'autotune_v2/goal_scope.json').read_text())['configs']}
    assert chosen is None or (chosen and all(c in allowed for c in chosen))
    a.cost_out.parent.mkdir(parents=True,exist_ok=True)
    source=ROOT/'autotune_v2/calibrate.py';text=source.read_text()
    marker="    if a.quick:configs=[['sift1m',1,100],['glove25',8,10]]"
    assert text.count(marker)==1
    text=text.replace(marker,marker+"\n    if selected_configs is not None:configs=[list(c) for c in selected_configs]")
    text=text.replace('full_scope=not a.quick','full_scope=(not a.quick and selected_configs is None)')
    if a.strategy=='halving':
        old='                modes=candidates(kind,index.d,nq);records=[]';assert text.count(old)==1
        text=text.replace(old,'                modes=screening.screen(index,queries,nq,k,kind,splits,out,label);records=[]')
        old='                # Freeze selection before examining validation query measurements.';assert text.count(old)==1
        text=text.replace(old,'                screening.remember(index,kind,nq,label,modes,records)\n'+old)
        old='    cached,reason=read_profile(a.profile,facts)';assert text.count(old)==1
        text=text.replace(old,"    policy['screening']=screening_identity\n"+old)
    sys.path.insert(0,str(ROOT/'autotune_v2'));mod=types.ModuleType('v2_cost_probe');mod.__file__=str(source);mod.selected_configs=chosen
    exec(compile(text,str(source),'exec'),mod.__dict__)
    if a.strategy=='halving':
        from halving_policy import Screening,strategy_identity
        mod.screening=Screening(mod);mod.screening_identity=strategy_identity()
    meter=Meter()
    mod.build=meter.wrap('compilation',mod.build)
    mod.load_vectors=meter.wrap('index_and_data_load',mod.load_vectors)
    mod.AdaptiveIndex=meter.wrap('index_and_data_load',mod.AdaptiveIndex)
    oracle_calls=[];original_oracle=mod.exact_oracles
    def measured_oracle(*args,**kwargs):
        with meter.phase('oracle_validation'):
            if a.oracle_cache is not None:args=(*args[:-1],a.oracle_cache)
            result=original_oracle(*args,**kwargs);oracle_calls.append(result[2]);return result
    mod.exact_oracles=measured_oracle
    mod.verify=meter.wrap('oracle_validation',mod.verify)
    original=mod.time_methods
    def measured(index,q,k,methods,*args,**kwargs):
        phase='independent_validation' if 'selected' in methods else 'candidate_training'
        with meter.phase(phase):return original(index,q,k,methods,*args,**kwargs)
    mod.time_methods=measured
    sys.argv=[str(source),*rest]
    start=time.perf_counter();status='failed'
    try:
        mod.main();status='passed'
    finally:
        elapsed=time.perf_counter()-start
        record={'status':status,'configs':chosen or 'all26','elapsed_seconds':elapsed,'exclusive_seconds':meter.totals,'calls':meter.calls,'other_seconds':elapsed-sum(meter.totals.values()),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'probe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'scope':'build+data/index+oracle/correctness+training+heldout; exclusive timing, other includes profile I/O, identity hashing and interpreter overhead; performance ranking uses uninstrumented gate'}
        record['oracle_calls']=oracle_calls
        record['full_scope']=chosen is None and '--quick' not in rest
        record['strategy']=a.strategy
        record['oracle_cache_override']=str(a.oracle_cache) if a.oracle_cache else None
        if a.strategy=='halving':record['screening']={'identity':mod.screening_identity,'configs':len(mod.screening.records),'coarse':sum(r['strategy']=='coarse' for r in mod.screening.records),'cross_k':sum(r['strategy']=='cross_k' for r in mod.screening.records),'candidate_counts':[(r['label'],len(r['all_modes']),len(r['kept'])) for r in mod.screening.records]}
        a.cost_out.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)

if __name__=='__main__':main()
