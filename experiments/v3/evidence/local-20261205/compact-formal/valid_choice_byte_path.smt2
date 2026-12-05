; benchmark generated from python API
(set-info :status unknown)
(declare-fun mode_valid () Bool)
(declare-fun cache_valid () Bool)
(declare-fun cache_present () Bool)
(declare-fun valid_input () Bool)
(assert
 (let (($x10 (and cache_present cache_valid mode_valid)))
 (let ((?x13 (ite $x10 2 1)))
 (let (($x9 (not valid_input)))
 (let ((?x15 (ite $x9 0 ?x13)))
 (and valid_input cache_present cache_valid mode_valid (and (distinct ?x15 2) true)))))))
(check-sat)
