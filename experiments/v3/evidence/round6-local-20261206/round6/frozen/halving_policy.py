"""Two-stage candidate screening and same-database/Q cross-K priors.

This module is experimental and only narrows the training candidate list.
The preserved v2 3% two-batch rule and held-out validation still run afterward.
"""
import hashlib,json,math
from pathlib import Path

PARAMETERS={'name':'halving_cross_k_v2','coarse_repeats':2,'coarse_ratio':1.10,'fine_total_candidates':3,'prior_candidates':2,'small_set_policy':'all_direct_to_fine'}

class Screening:
    def __init__(self,module):self.m=module;self.priors={};self.records=[]
    def key(self,index,kind,nq):return (index.database_hash,index.d,kind,nq)
    def screen(self,index,queries,nq,k,kind,splits,out,label):
        m=self.m;all_modes=m.candidates(kind,index.d,nq);key=self.key(index,kind,nq)
        inherited=self.priors.get(key)
        if len(all_modes)<=PARAMETERS['fine_total_candidates']:
            # Screening cannot reduce a set that already fits the fine budget.
            # Keep every applicable candidate, including on subsequent K values.
            kept=list(all_modes)
            record={'label':label,'all_modes':all_modes,'kept':kept,'strategy':'direct_fine','reason':'candidate_count_within_fine_budget','parameters':PARAMETERS}
        elif inherited is not None:
            kept=[7]+[mode for mode in inherited['modes'] if mode!=7 and mode in all_modes]
            record={'label':label,'all_modes':all_modes,'kept':kept,'strategy':'cross_k','parent_label':inherited['label'],'parameters':PARAMETERS}
        else:
            q=m.np.ascontiguousarray(queries[splits['train'][0][:nq]])
            od,oi,meta=m.exact_oracles(index.x,q,k,None,m.ROOT/'.oracle_cache')
            coarse=m.time_methods(index,q,k,{mode:lambda mode=mode:index.forced(q,k,mode) for mode in all_modes},2,2026120506,(od,oi))
            med=coarse['medians'];best=min(med.values())
            ranked=sorted([mode for mode in all_modes if mode!=7 and med[str(mode)]<=1.10*best],key=lambda mode:med[str(mode)])
            kept=[7]+ranked[:2]
            record={'label':label,'all_modes':all_modes,'kept':kept,'strategy':'coarse','coarse':coarse,'oracle':meta,'query_indices':splits['train'][0][:nq],'parameters':PARAMETERS}
        self.records.append(record);(out/(label+'_screening.json')).write_text(json.dumps(record,indent=2));return kept
    def remember(self,index,kind,nq,label,modes,records):
        key=self.key(index,kind,nq)
        if key not in self.priors:
            ranked=sorted(modes,key=lambda mode:sum(math.log(r['medians'][str(mode)]) for r in records))
            self.priors[key]={'label':label,'modes':ranked[:2]}

def strategy_identity():
    return dict(PARAMETERS,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
