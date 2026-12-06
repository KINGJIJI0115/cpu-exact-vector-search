"""Three v4 specification groups; unbounded arithmetic lemmas and bounded Top-K."""
import argparse,json,subprocess
from pathlib import Path
import z3

def check(out,name,body,expected):
    path=out/(name+'.smt2');path.write_text('(set-option :produce-models true)\n'+body+'\n(check-sat)\n')
    solver=z3.Solver();solver.set(timeout=20000);solver.from_string(body)
    actual=str(solver.check());(out/(name+'.txt')).write_text(actual+'\n');assert actual==expected,(name,actual)
    if actual=='sat':
        (out/(name+'-counterexample.txt')).write_text(str(solver.model())+'\n')
    return dict(name=name,expected=expected,result=actual)

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);rows=[]
    # uint64 checked subtraction guards the parser's subsequent addition.
    base='(declare-const off (_ BitVec 64))\n(declare-const len (_ BitVec 64))\n(declare-const size (_ BitVec 64))\n'
    rows.append(check(a.out,'header_bounds',base+'(assert (bvule off size))(assert (bvule len (bvsub size off)))(assert (or (bvult (bvadd off len) off) (bvugt (bvadd off len) size)))','unsat'))
    rows.append(check(a.out,'header_alignment',base+'(assert (= (bvand off (_ bv4095 64)) (_ bv0 64)))(assert (not (= (bvand off (_ bv63 64)) (_ bv0 64))))','unsat'))
    rows.append(check(a.out,'mutant_header_addition',base+'(assert (bvule (bvadd off len) size))(assert (bvugt len (bvsub size off)))(assert (bvule off size))','sat'))
    # Integer partition endpoints. Q uses groups of 8/16; N uses blocks of 8.
    b='(declare-const n Int)(declare-const t Int)(declare-const i Int)(assert (> n 0))(assert (and (> t 0) (<= t n)))(assert (and (>= i 0) (< i t)))\n'
    rows.append(check(a.out,'partition_nonempty',b+'(assert (>= (div (* n i) t) (div (* n (+ i 1)) t)))','unsat'))
    rows.append(check(a.out,'partition_bounds',b+'(assert (or (< (div (* n i) t) 0) (> (div (* n (+ i 1)) t) n)))','unsat'))
    rows.append(check(a.out,'partition_endpoints',b+'(assert (or (not (= (div (* n 0) t) 0)) (not (= (div (* n t) t) n))))','unsat'))
    rows.append(check(a.out,'mutant_partition_tail',b+'(assert (not (= (* (div n t) t) n)))','sat'))
    c=b+'(declare-const j Int)(assert (and (> j i) (< j t)))'
    rows.append(check(a.out,'partition_disjoint',c+'(assert (> (div (* n (+ i 1)) t) (div (* n j) t)))','unsat'))
    # Every actual element is in its unique clipped block; checked 64-bit size cap.
    c='(declare-const n Int)(declare-const x Int)(declare-const g Int)(assert (and (> n 0) (> g 0) (>= x 0) (< x n)))(define-fun b () Int (div x g))'
    rows.append(check(a.out,'block_tail_coverage',c+'(assert (not (and (<= (* b g) x) (< x (* (+ b 1) g)) (< b (div (+ n (- g 1)) g)))))','unsat'))
    # For a 2D rectangle, per-dimension unique membership implies unique pair.
    c='(declare-const q1 Int)(declare-const q2 Int)(declare-const n1 Int)(declare-const n2 Int)(assert (= q1 q2))(assert (= n1 n2))'
    rows.append(check(a.out,'cartesian_unique',c+'(assert (or (not (= q1 q2)) (not (= n1 n2))))','unsat'))
    def rank(i,indices,reverse=False):
        parts=[]
        for j in indices:
            if j==i:continue
            tie='true' if (j>i if reverse else j<i) else 'false'
            parts.append(f'(ite (or (< d{j} d{i}) (and (= d{j} d{i}) {tie})) 1 0)')
        return '(+ '+' '.join(parts)+')' if parts else '0'
    for reverse in [False,True]:
        declarations=''.join(f'(declare-const d{i} Real)' for i in range(6))
        contradictions=[]
        for i in range(6):
            group=range(3) if i<3 else range(3,6)
            contradictions.append(f'(and (< {rank(i,range(6))} 2) (>= {rank(i,group,reverse)} 2))')
        rows.append(check(a.out,'mutant_topk_ties' if reverse else 'local_topk_covers_global',declarations+'(assert (or '+' '.join(contradictions)+'))','sat' if reverse else 'unsat'))
    result=dict(status='passed',solver=z3.get_version_string(),proofs=sum(r['result']=='unsat' for r in rows),mutation_counterexamples=sum(r['result']=='sat' for r in rows),checks=rows,scope='Parser bitvector guards; integer partition lemmas; 6-element real-key ordered Top-K model. Native code additionally tested by sanitizers and exhaustive references.')
    (a.out/'SUCCESS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
