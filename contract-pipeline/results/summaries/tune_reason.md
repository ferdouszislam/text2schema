| config | items | status | convergence | table_f1 | attr_f1 | pk_acc | fk_acc | type_acc | coverage | gold_pass | gold_pass_no_nn | gold_pass_full | ddl_invalid | too_weak_no_nn | too_strong_no_nn | sqlite_ai_rv | extraction_p_r | rounds | tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 100 | error 2 fail 18 pass 80 | 0.09 0.46 0.76 0.80 0.80 | 0.888 | 0.806 | 0.723 | 0.697 | 0.767 | 0.839 | 0.010 | 0.380 | 0.140 | 0 | 0.089 | 0.136 | 70/973 | 0.31/0.67 | 2.810 | 4246 |
| reason | 100 | error 3 fail 28 pass 69 | 0.14 0.47 0.64 0.67 0.69 | 0.887 | 0.806 | 0.721 | 0.695 | 0.767 | 0.838 | 0.010 | 0.260 | 0.090 | 0 | 0.086 | 0.186 | 68/1042 | 0.31/0.68 | 2.960 | 10491 |

Paired McNemar on gold_pass_no_nn, against base:

- reason: passes only here 1, only in base 13, p = 0.0018

Paired McNemar on gold_pass_full, against base:

- reason: passes only here 0, only in base 5, p = 0.0625
