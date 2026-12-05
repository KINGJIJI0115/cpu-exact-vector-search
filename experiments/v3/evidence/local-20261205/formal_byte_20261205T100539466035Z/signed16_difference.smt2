; benchmark generated from python API
(set-info :status unknown)
(declare-fun x () Int)
(declare-fun q () Int)
(assert
 (>= x 0))
(assert
 (<= x 255))
(assert
 (>= q 0))
(assert
 (<= q 255))
(assert
 (or (< (- x q) (- 32768)) (> (- x q) 32767)))
(check-sat)
