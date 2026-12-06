; benchmark generated from python API
(set-info :status unknown)
(declare-fun x0 () Real)
(assert
 (and true))
(assert
 (let (($x14 (= (+ (ite (< x0 x0) 1 0)) 0)))
 (let (($x8 (or (= x0 x0))))
 (not (and $x8 $x14)))))
(check-sat)
