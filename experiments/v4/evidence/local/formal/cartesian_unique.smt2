(set-option :produce-models true)
(declare-const q1 Int)(declare-const q2 Int)(declare-const n1 Int)(declare-const n2 Int)(assert (= q1 q2))(assert (= n1 n2))(assert (or (not (= q1 q2)) (not (= n1 n2))))
(check-sat)
