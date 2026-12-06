(set-option :produce-models true)
(declare-const n Int)(declare-const t Int)(declare-const i Int)(assert (> n 0))(assert (and (> t 0) (<= t n)))(assert (and (>= i 0) (< i t)))
(assert (or (not (= (div (* n 0) t) 0)) (not (= (div (* n t) t) n))))
(check-sat)
