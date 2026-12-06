; benchmark generated from python API
(set-info :status unknown)
(declare-fun x3 () Real)
(declare-fun x2 () Real)
(declare-fun x1 () Real)
(declare-fun x0 () Real)
(assert
 (and (distinct x0 x1 x2 x3) true))
(assert
 (let ((?x40 (ite (< x1 x0) x1 x0)))
 (let ((?x107 (ite (< x2 ?x40) x2 ?x40)))
 (let ((?x208 (ite (< x3 ?x107) x3 ?x107)))
 (let ((?x270 (+ (ite (< x0 ?x208) 1 0) (ite (< x1 ?x208) 1 0) (ite (< x2 ?x208) 1 0) (ite (< x3 ?x208) 1 0))))
 (let (($x219 (= ?x270 0)))
 (let (($x216 (or (= ?x208 x0) (= ?x208 x1) (= ?x208 x2) (= ?x208 x3))))
 (not (and $x216 $x219)))))))))
(check-sat)
