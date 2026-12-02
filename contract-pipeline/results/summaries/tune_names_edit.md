| config | items | status | convergence | table_f1 | attr_f1 | pk_acc | fk_acc | type_acc | coverage | gold_pass | gold_pass_no_nn | gold_pass_full | ddl_invalid | too_weak_no_nn | too_strong_no_nn | sqlite_ai_rv | extraction_p_r | rounds | tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 100 | error 2 fail 18 pass 80 | 0.09 0.46 0.76 0.80 0.80 | 0.888 | 0.806 | 0.723 | 0.697 | 0.767 | 0.839 | 0.010 | 0.380 | 0.140 | 0 | 0.089 | 0.136 | 70/973 | 0.31/0.67 | 2.810 | 4246 |
| names | 100 | error 2 fail 6 pass 92 | 0.14 0.60 0.88 0.91 0.92 | 0.879 | 0.781 | 0.720 | 0.669 | 0.698 | 0.806 | 0 | 0.430 | 0.130 | 3 | 0.094 | 0.120 | 65/924 | 0.31/0.67 | 2.390 | 3676 |
| names_edit | 100 | error 2 fail 7 pass 91 | 0.14 0.81 0.90 0.91 0.91 | 0.879 | 0.781 | 0.715 | 0.663 | 0.696 | 0.805 | 0 | 0.440 | 0.130 | 0 | 0.092 | 0.123 | 68/927 | 0.31/0.67 | 2.160 | 8491 |

Paired McNemar on gold_pass_no_nn, against base:

- names: passes only here 7, only in base 2, p = 0.1797
- names_edit: passes only here 8, only in base 2, p = 0.1094

Paired McNemar on gold_pass_full, against base:

- names: passes only here 0, only in base 1, p = 1.0000
- names_edit: passes only here 0, only in base 1, p = 1.0000
