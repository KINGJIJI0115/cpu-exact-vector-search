"""Abstract CPU/layout/cache dispatch specification; implementation tested separately."""
import argparse,hashlib,json
from pathlib import Path
import z3


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    valid,cpu,compact,byte,cache,wide=z3.Bools('input_valid cpu_avx512 compact_layout byte_input cache_valid wide_mode')
    d,n,nq=z3.Ints('d n nq')
    eligible=z3.And(cpu,compact,byte,d==128,n>=1,n<=2147483391,nq>=8,nq<=2147483631)
    route=z3.If(z3.Not(valid),0,z3.If(z3.And(cache,wide,eligible),2,1))
    cases=[('unsupported_cpu_never_wide',z3.And(z3.Not(cpu),route==2)),
           ('legacy_layout_never_wide',z3.And(z3.Not(compact),route==2)),
           ('float_input_never_wide',z3.And(z3.Not(byte),route==2)),
           ('bad_range_never_wide',z3.And(z3.Or(d!=128,n<1,n>2147483391,nq<8,nq>2147483631),route==2)),
           ('invalid_input_rejected',z3.And(z3.Not(valid),route!=0)),
           ('invalid_cache_uses_fallback',z3.And(valid,z3.Not(cache),route!=1)),
           ('eligible_cached_mode_executes',z3.And(valid,cache,wide,eligible,route!=2))]
    proofs=[]
    for name,bad in cases:
        solver=z3.Solver();solver.add(bad);assert solver.check()==z3.unsat
        (a.out/(name+'.smt2')).write_text(solver.to_smt2());proofs.append(dict(name=name,result='unsat'))
    solver=z3.Solver();solver.add(valid,cache,wide,z3.Not(cpu));assert solver.check()==z3.sat
    (a.out/'unguarded_mutant.smt2').write_text(solver.to_smt2())
    result=dict(status='passed',z3=z3.get_version_string(),proofs=proofs,unguarded_mutant='sat',
                registry_sha256=hashlib.sha256(Path(__file__).with_name('candidate_registry.py').read_bytes()).hexdigest(),
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (a.out/'SUCCESS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


if __name__=='__main__':main()
