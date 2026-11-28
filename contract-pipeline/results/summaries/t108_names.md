# T108 names from the words of the text (qwen38-27b, tuning)

Items 100 (tuning). Model qwen38-27b. His metrics in %, mean per item; in brackets the items better / worse than base and the sign-test p.

| variant | table exact | table similar | column exact | column similar | judged pass | lost / gained, p | strict | no_nn | data-type accuracy | output tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| base | 50.2 | 76.9 | 41.0 | 68.0 | 0.820 | 0 / 0, 1 | 0.170 | 0.380 | 0.879 | 936 |
| types | 40.6 (2/16, 0.0013) | 78.3 (5/2, 0.45) | 33.8 (8/18, 0.076) | 69.8 (16/4, 0.012) | 0.790 | 6 / 3, 0.51 | 0.160 | 0.380 | 0.872 | 1007 |
| names | 61.5 (26/5, 0.00019) | 79.1 (20/12, 0.22) | 48.3 (38/21, 0.036) | 67.9 (24/36, 0.16) | 0.640 | 19 / 1, 4e-05 | 0.150 | 0.340 | 0.841 | 968 |
| tnames | 62.9 (25/2, 5.6e-06) | 80.1 (18/8, 0.076) | 51.4 (45/8, 2.4e-07) | 71.8 (31/17, 0.059) | 0.760 | 7 / 1, 0.07 | 0.160 | 0.400 | 0.885 | 945 |
| types_tnames | 62.7 (25/2, 5.6e-06) | 79.9 (19/9, 0.087) | 51.6 (44/6, 3.2e-08) | 72.1 (32/15, 0.019) | 0.810 | 4 / 3, 1 | 0.180 | 0.400 | 0.860 | 1019 |
