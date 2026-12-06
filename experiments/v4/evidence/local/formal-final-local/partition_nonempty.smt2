(set-option :produce-models true)
(declare-const n Int)(declare-const t Int)(declare-const i Int)(assert (> n 0))(assert (and (> t 0) (<= t n)))(assert (and (>= i 0) (< i t)))
(assert (>= (div (* n i) t) (div (* n (+ i 1)) t)))
(check-sat)
