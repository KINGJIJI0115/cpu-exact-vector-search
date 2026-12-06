; benchmark generated from python API
(set-info :status unknown)
(declare-fun u () Int)
(declare-fun v () Int)
(assert
 (>= u (- 255)))
(assert
 (<= u 255))
(assert
 (>= v (- 255)))
(assert
 (<= v 255))
(assert
 (or (< (+ (* u u) (* v v)) 0) (> (+ (* u u) (* v v)) 130050)))
(check-sat)
