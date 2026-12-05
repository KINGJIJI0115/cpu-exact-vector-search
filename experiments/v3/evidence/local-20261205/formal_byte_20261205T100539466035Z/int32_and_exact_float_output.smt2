; benchmark generated from python API
(set-info :status unknown)
(declare-fun d () Int)
(declare-fun total () Int)
(declare-fun term () Int)
(assert
 (>= d 1))
(assert
 (<= d 258))
(assert
 (>= total 0))
(assert
 (<= total (* (- d 1) 65025)))
(assert
 (>= term 0))
(assert
 (<= term 65025))
(assert
 (let ((?x47 (+ total term)))
 (let (($x50 (>= ?x47 16777216)))
 (or (< ?x47 0) $x50))))
(check-sat)
