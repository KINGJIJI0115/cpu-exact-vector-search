; benchmark generated from python API
(set-info :status unknown)
(declare-fun valid_input () Bool)
(declare-fun cache_valid () Bool)
(assert
 valid_input)
(assert
 (not cache_valid))
(assert
 (let ((?x52 (ite cache_valid 2 3)))
 (= ?x52 3)))
(check-sat)
