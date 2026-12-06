(set-option :produce-models true)
(declare-const n Int)(declare-const t Int)(declare-const i Int)(assert (> n 0))(assert (and (> t 0) (<= t n)))(assert (and (>= i 0) (< i t)))
(assert (or (< (div (* n i) t) 0) (> (div (* n (+ i 1)) t) n)))
(check-sat)
