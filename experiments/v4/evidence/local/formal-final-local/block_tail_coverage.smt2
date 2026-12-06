(set-option :produce-models true)
(declare-const n Int)(declare-const x Int)(declare-const g Int)(assert (and (> n 0) (> g 0) (>= x 0) (< x n)))(define-fun b () Int (div x g))(assert (not (and (<= (* b g) x) (< x (* (+ b 1) g)) (< b (div (+ n (- g 1)) g)))))
(check-sat)
