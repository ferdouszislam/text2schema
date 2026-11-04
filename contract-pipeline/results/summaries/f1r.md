| config | items | status | convergence | table_f1 | attr_f1 | pk_acc | fk_acc | type_acc | coverage | gold_pass | gold_pass_no_nn | gold_pass_full | ddl_invalid | too_weak_no_nn | too_strong_no_nn | sqlite_ai_rv | extraction_p_r | rounds | tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C2-F1R | 381 | error 7 fail 314 pass 60 | 0.15 0.15 0.15 0.16 0.16 | 0.875 | 0.799 | 0.707 | 0.702 | 0.757 | 0.833 | 0.003 | 0.131 | 0.037 | 0 | 0.096 | 0.215 | 295/4318 | 0.31/0.68 | 4.312 | 5626 |
| C2-F1 | 381 | error 7 fail 316 pass 58 | 0.15 0.15 0.15 0.15 0.15 | 0.876 | 0.801 | 0.714 | 0.706 | 0.759 | 0.834 | 0.003 | 0.136 | 0.042 | 0 | 0.089 | 0.214 | 273/4325 | 0.31/0.68 | 4.323 | 5588 |
| C2-F2 | 381 | error 7 fail 60 pass 314 | 0.15 0.55 0.80 0.82 0.82 | 0.877 | 0.801 | 0.716 | 0.700 | 0.759 | 0.834 | 0.003 | 0.396 | 0.136 | 2 | 0.090 | 0.112 | 276/3634 | 0.31/0.68 | 2.614 | 4027 |
| C2-F3 | 381 | error 7 fail 49 pass 325 | 0.15 0.60 0.81 0.85 0.85 | 0.877 | 0.801 | 0.716 | 0.700 | 0.759 | 0.834 | 0.003 | 0.375 | 0.131 | 7 | 0.094 | 0.111 | 274/3623 | 0.31/0.68 | 2.512 | 4540 |

Paired McNemar on gold pass without NotNull, against C2-F1R:

- C2-F1: passes only here 2, only in C2-F1R 0, p = 0.5000
- C2-F2: passes only here 103, only in C2-F1R 2, p = 0.0000
- C2-F3: passes only here 96, only in C2-F1R 3, p = 0.0000
