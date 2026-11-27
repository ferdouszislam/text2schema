# T108 names from the words of the text (qwen38-27b, tuning)

Items 100 (tuning). Model qwen38-27b. His metrics in %, mean per item; in brackets the items better / worse than base and the sign-test p.

| variant | table exact | table similar | column exact | column similar | judged pass | lost / gained, p | strict | no_nn | data-type accuracy | output tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| base | 50.2 | 76.9 | 41.0 | 68.0 | 0.820 | 0 / 0, 1 | 0.170 | 0.380 | 0.879 | 936 |
| types | 40.6 (2/16, 0.0013) | 78.3 (5/2, 0.45) | 33.8 (8/18, 0.076) | 69.8 (16/4, 0.012) | 0.790 | 6 / 3, 0.51 | 0.160 | 0.380 | 0.872 | 1007 |
| names | 61.5 (26/5, 0.00019) | 79.1 (20/12, 0.22) | 48.3 (38/21, 0.036) | 67.9 (24/36, 0.16) | 0.640 | 19 / 1, 4e-05 | 0.150 | 0.340 | 0.841 | 968 |
