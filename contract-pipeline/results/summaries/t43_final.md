# T43 final comparison (content table matching, errors count as fails)

## held-out

| run | items | no_nn | strict | attr F1 | table acc |
|---|---|---|---|---|---|
| full-c1 | 281 | 0.117 | 0.046 | 0.843 | 0.518 |
| final-c2_f2 | 281 | 0.349 | 0.149 | 0.832 | 0.513 |
| full-c4 | 281 | 0.327 | 0.125 | 0.811 | 0.496 |
| final-c5-base | 281 | 0.377 | 0.146 | 0.841 | 0.534 |
| final-c5-gepa | 281 | 0.345 | 0.178 | 0.849 | 0.553 |
| final-c5-stack | 281 | 0.359 | 0.167 | 0.860 | 0.557 |
| final-c3 | 281 | 0.762 | 0.690 | 0.981 | 0.912 |

- final-c5-base vs final-c2_f2, no_nn: 17 vs 9, p = 0.1686
- final-c5-base vs final-c2_f2, strict: 3 vs 4, p = 1.0000
- final-c5-gepa vs final-c2_f2, no_nn: 34 vs 35, p = 1.0000
- final-c5-gepa vs final-c2_f2, strict: 18 vs 10, p = 0.1849
- final-c5-gepa vs final-c5-base, no_nn: 29 vs 38, p = 0.3284
- final-c5-gepa vs final-c5-base, strict: 18 vs 9, p = 0.1221
- final-c5-stack vs final-c5-gepa, no_nn: 17 vs 13, p = 0.5847
- final-c5-stack vs final-c5-gepa, strict: 6 vs 9, p = 0.6072
- final-c5-stack vs final-c2_f2, no_nn: 35 vs 32, p = 0.8072
- final-c5-stack vs final-c2_f2, strict: 15 vs 10, p = 0.4244

## tuning

| run | items | no_nn | strict | attr F1 | table acc |
|---|---|---|---|---|---|
| full-c1 | 100 | 0.130 | 0.050 | 0.849 | 0.505 |
| final-c2_f2 | 100 | 0.350 | 0.150 | 0.832 | 0.499 |
| full-c4 | 100 | 0.430 | 0.150 | 0.805 | 0.478 |
| final-c5-base | 100 | 0.410 | 0.150 | 0.837 | 0.519 |
| final-c5-gepa | 100 | 0.480 | 0.170 | 0.840 | 0.548 |
| final-c5-stack | 100 | 0.490 | 0.190 | 0.858 | 0.523 |
| final-c3 | 100 | 0.850 | 0.810 | 0.990 | 0.961 |

- final-c5-base vs final-c2_f2, no_nn: 7 vs 1, p = 0.0703
- final-c5-base vs final-c2_f2, strict: 1 vs 1, p = 1.0000
- final-c5-gepa vs final-c2_f2, no_nn: 18 vs 5, p = 0.0106
- final-c5-gepa vs final-c2_f2, strict: 3 vs 1, p = 0.6250
- final-c5-gepa vs final-c5-base, no_nn: 14 vs 7, p = 0.1892
- final-c5-gepa vs final-c5-base, strict: 3 vs 1, p = 0.6250
- final-c5-stack vs final-c5-gepa, no_nn: 13 vs 12, p = 1.0000
- final-c5-stack vs final-c5-gepa, strict: 6 vs 4, p = 0.7539
- final-c5-stack vs final-c2_f2, no_nn: 21 vs 7, p = 0.0125
- final-c5-stack vs final-c2_f2, strict: 7 vs 3, p = 0.3438

## all

| run | items | no_nn | strict | attr F1 | table acc |
|---|---|---|---|---|---|
| full-c1 | 381 | 0.121 | 0.047 | 0.845 | 0.515 |
| final-c2_f2 | 381 | 0.349 | 0.150 | 0.832 | 0.509 |
| full-c4 | 381 | 0.354 | 0.131 | 0.810 | 0.491 |
| final-c5-base | 381 | 0.386 | 0.147 | 0.840 | 0.530 |
| final-c5-gepa | 381 | 0.381 | 0.176 | 0.846 | 0.552 |
| final-c5-stack | 381 | 0.394 | 0.173 | 0.859 | 0.548 |
| final-c3 | 381 | 0.785 | 0.722 | 0.984 | 0.925 |

- final-c5-base vs final-c2_f2, no_nn: 24 vs 10, p = 0.0243
- final-c5-base vs final-c2_f2, strict: 4 vs 5, p = 1.0000
- final-c5-gepa vs final-c2_f2, no_nn: 52 vs 40, p = 0.2513
- final-c5-gepa vs final-c2_f2, strict: 21 vs 11, p = 0.1102
- final-c5-gepa vs final-c5-base, no_nn: 43 vs 45, p = 0.9152
- final-c5-gepa vs final-c5-base, strict: 21 vs 10, p = 0.0708
- final-c5-stack vs final-c5-gepa, no_nn: 30 vs 25, p = 0.5901
- final-c5-stack vs final-c5-gepa, strict: 12 vs 13, p = 1.0000
- final-c5-stack vs final-c2_f2, no_nn: 56 vs 39, p = 0.1002
- final-c5-stack vs final-c2_f2, strict: 22 vs 13, p = 0.1755
