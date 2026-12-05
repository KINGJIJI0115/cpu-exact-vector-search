; benchmark generated from python API
(set-info :status unknown)
(declare-fun total () Int)
(assert
 (>= total 0))
(assert
 (<= total 16777216))
(assert
 (and (distinct (+ total 0) total) true))
(check-sat)
