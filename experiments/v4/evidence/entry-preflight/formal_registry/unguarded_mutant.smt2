; benchmark generated from python API
(set-info :status unknown)
(declare-fun input_valid () Bool)
(declare-fun cache_valid () Bool)
(declare-fun wide_mode () Bool)
(declare-fun cpu_avx512 () Bool)
(assert
 input_valid)
(assert
 cache_valid)
(assert
 wide_mode)
(assert
 (not cpu_avx512))
(check-sat)
