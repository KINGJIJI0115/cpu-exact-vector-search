; benchmark generated from python API
(set-info :status unknown)
(declare-fun x1 () Real)
(declare-fun x0 () Real)
(assert
 (and (distinct x0 x1) true))
(assert
 (let ((?x49 (+ (ite (< x0 (ite (< x1 x0) x1 x0)) 1 0) (ite (< x1 (ite (< x1 x0) x1 x0)) 1 0))))
 (let (($x50 (= ?x49 0)))
 (let (($x44 (or (= (ite (< x1 x0) x1 x0) x0) (= (ite (< x1 x0) x1 x0) x1))))
 (not (and $x44 $x50))))))
(check-sat)
