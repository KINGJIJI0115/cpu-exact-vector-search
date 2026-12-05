"""Abstract compact dispatch invariants; native behavior tested separately."""
import argparse,json
from pathlib import Path
import z3

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    valid_input,cache_present,cache_valid,mode_valid=z3.Bools('valid_input cache_present cache_valid mode_valid')
    # Actions: 0 safe reject, 1 default byte path, 2 selected byte path; 3 float path.
    route=z3.If(z3.Not(valid_input),0,z3.If(z3.And(cache_present,cache_valid,mode_valid),2,1))
    cases=[('no_float_access',route==3),('invalid_input_rejected',z3.And(z3.Not(valid_input),route!=0)),('missing_corrupt_inapplicable_cache_fallback',z3.And(valid_input,z3.Not(z3.And(cache_present,cache_valid,mode_valid)),route!=1)),('valid_choice_byte_path',z3.And(valid_input,cache_present,cache_valid,mode_valid,route!=2))]
    rows=[]
    for name,bad in cases:
        solver=z3.Solver();solver.add(bad);status=solver.check();assert status==z3.unsat
        (a.out/(name+'.smt2')).write_text(solver.to_smt2());rows.append({'name':name,'result':str(status)})
    mutant=z3.If(cache_valid,2,3);solver=z3.Solver();solver.add(valid_input,z3.Not(cache_valid),mutant==3);assert solver.check()==z3.sat
    result={'status':'passed','z3':z3.get_version_string(),'proofs':rows,'mutation':'sat','counterexample':str(solver.model()),'scope':'Abstract eligibility/cache routing model only. C++ layout, pointer safety and compiled instructions are covered by implementation regressions, not proved here.'}
    (a.out/'mutation.smt2').write_text(solver.to_smt2());(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':main()
