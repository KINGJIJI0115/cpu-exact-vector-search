(set-option :produce-models true)
(declare-const n Int)(declare-const t Int)(declare-const i Int)(assert (> n 0))(assert (and (> t 0) (<= t n)))(assert (and (>= i 0) (< i t)))
(declare-const j Int)(assert (and (> j i) (< j t)))(assert (> (div (* n (+ i 1)) t) (div (* n j) t)))
(check-sat)
