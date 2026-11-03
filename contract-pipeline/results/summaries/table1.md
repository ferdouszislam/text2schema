| config | items | status | convergence | table_f1 | attr_f1 | pk_acc | fk_acc | type_acc | gold_pass | gold_pass_no_nn | too_weak_no_nn | too_strong_no_nn | sqlite_ai_rv | extraction_p_r | rounds | tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 381 | done 380 error 1 | 0.00 | 0.876 | 0.800 | 0.717 | 0.702 | 0.758 | 0.003 | 0.134 | 0.090 | 0.216 | 265/4316 | - | 1 | 590 |
| C2-F1 | 381 | error 7 fail 316 pass 58 | 0.15 0.15 0.15 0.15 0.15 | 0.876 | 0.801 | 0.714 | 0.706 | 0.759 | 0.003 | 0.136 | 0.089 | 0.214 | 273/4325 | 0.31/0.68 | 4.323 | 5588 |
| C2-F2 | 381 | error 7 fail 60 pass 314 | 0.15 0.55 0.80 0.82 0.82 | 0.877 | 0.801 | 0.716 | 0.700 | 0.759 | 0.003 | 0.396 | 0.090 | 0.112 | 276/3634 | 0.31/0.68 | 2.614 | 4027 |
| C2-F3 | 381 | error 7 fail 49 pass 325 | 0.15 0.60 0.81 0.85 0.85 | 0.877 | 0.801 | 0.716 | 0.700 | 0.759 | 0.003 | 0.378 | 0.094 | 0.111 | 274/3623 | 0.31/0.68 | 2.512 | 4540 |
| C3 | 381 | fail 129 pass 252 | 0.00 0.34 0.56 0.63 0.66 | 0.990 | 0.981 | 0.923 | 0.954 | 0.976 | 0.661 | 0.793 | 0.027 | 0.026 | 109/885 | - | 3.470 | 5874 |
| C4 | 381 | done 374 error 7 | 0.00 | 0.808 | 0.739 | 0.658 | 0.597 | 0.659 | 0.150 | 0.459 | 0.126 | 0.103 | 875/204 | 0.31/0.67 | 0.982 | 1549 |

Paired McNemar on gold pass without NotNull, against C1:

- C2-F1: passes only here 1, only in C1 0, p = 1.0000
- C2-F2: passes only here 103, only in C1 3, p = 0.0000
- C2-F3: passes only here 97, only in C1 4, p = 0.0000
- C3: passes only here 254, only in C1 3, p = 0.0000
- C4: passes only here 128, only in C1 4, p = 0.0000
