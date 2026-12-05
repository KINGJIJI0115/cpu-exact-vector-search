"""Integer bounds and compact 8-to-16 lane mapping, checked with Z3."""
import argparse
import hashlib
import json
from pathlib import Path
import z3


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True); a=ap.parse_args()
    checks=[]
    def prove(name, assumptions, property):
        solver=z3.Solver(); solver.add(*assumptions, z3.Not(property))
        result=solver.check(); assert result==z3.unsat,(name,str(result))
        checks.append(dict(name=name,result=str(result)))
    b,lane,j,s,n=z3.Ints('b lane j s n')
    valid=[b>=0,b%16==0,lane>=0,lane<16,j>=0,j<64,s>=0,s<2]
    index=(b/8)*1024+(lane/8)*1024+j*16+(lane%8)*2+s
    reference=((b+lane)/8)*1024+j*16+((b+lane)%8)*2+s
    prove('sixteen_lanes_match_existing_eight_lane_layout',valid,index==reference)
    prove('valid_high_lane_requires_present_high_tile',valid+[b+lane<n,lane>=8],b+8<n)
    prove('byte_load_stays_inside_padded_eight_lane_storage',valid+[n>=1,b+lane<n],
          z3.And(index>=0,index<((n+7)/8)*1024))
    prove('valid_norm_lane_is_inside_original_database',valid+[b<n,lane<z3.If(n-b<16,n-b,16)],b+lane<n)
    dot,nx,nq=z3.Ints('dot nx nq')
    upper=128*255*255
    prove('int32_norm_plus_norm_and_twice_dot_do_not_overflow',
          [dot>=0,dot<=upper,nx>=0,nx<=upper,nq>=0,nq<=upper],
          z3.And(nx+nq<2**31,2*dot<2**31,nx+nq-2*dot>-(2**31),nx+nq-2*dot<2**31))
    distance=z3.Int('distance')
    prove('bounded_integer_distance_is_exactly_representable_in_float32',
          [distance>=0,distance<=upper],distance<2**24)
    ba,qa,block=z3.Ints('ba qa block')
    prove('block_increment_cannot_overflow_int32',[n>=1,n<=2147483391,ba>=0,ba<n,z3.Or(block==128,block==256)],ba+block<2**31)
    prove('query_increment_cannot_overflow_int32',[nq>=1,nq<=2147483631,qa>=0,qa<nq],qa+16<2**31)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    result=dict(status='passed',z3_version=z3.get_version_string(),checks=checks,
                candidate_source_sha256=hashlib.sha256(Path(__file__).with_name('avx512_candidate.cpp').read_bytes()).hexdigest(),
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                scope='Arithmetic and layout specifications; native correctness and memory safety checked separately')
    a.out.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))


if __name__=='__main__': main()
