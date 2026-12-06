; benchmark generated from python API
(set-info :status unknown)
(declare-fun x4 () Real)
(declare-fun x3 () Real)
(declare-fun x2 () Real)
(declare-fun x1 () Real)
(declare-fun x0 () Real)
(assert
 (and (distinct x0 x1 x2 x3 x4) true))
(assert
 (let ((?x40 (ite (< x1 x0) x1 x0)))
 (let ((?x107 (ite (< x2 ?x40) x2 ?x40)))
 (let ((?x208 (ite (< x3 ?x107) x3 ?x107)))
 (let ((?x274 (ite (< x4 ?x208) x4 ?x208)))
 (let ((?x167 (+ (ite (< x0 ?x274) 1 0) (ite (< x1 ?x274) 1 0) (ite (< x2 ?x274) 1 0) (ite (< x3 ?x274) 1 0) (ite (< x4 ?x274) 1 0))))
 (let (($x381 (= ?x167 0)))
 (let (($x179 (or (= ?x274 x0) (= ?x274 x1) (= ?x274 x2) (= ?x274 x3) (= ?x274 x4))))
 (not (and $x179 $x381))))))))))
(check-sat)
