; benchmark generated from python API
(set-info :status unknown)
(declare-fun x2 () Real)
(declare-fun x1 () Real)
(declare-fun x0 () Real)
(assert
 (and (distinct x0 x1 x2) true))
(assert
 (let ((?x40 (ite (< x1 x0) x1 x0)))
 (let ((?x107 (ite (< x2 ?x40) x2 ?x40)))
 (let ((?x136 (+ (ite (< x0 ?x107) 1 0) (ite (< x1 ?x107) 1 0) (ite (< x2 ?x107) 1 0))))
 (let (($x137 (= ?x136 0)))
 (let (($x129 (or (= ?x107 x0) (= ?x107 x1) (= ?x107 x2))))
 (not (and $x129 $x137))))))))
(check-sat)
