| config | items | status | convergence | table_f1 | attr_f1 | pk_acc | fk_acc | type_acc | coverage | gold_pass | gold_pass_no_nn | gold_pass_full | ddl_invalid | too_weak_no_nn | too_strong_no_nn | sqlite_ai_rv | extraction_p_r | rounds | tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 281 | error 5 fail 42 pass 234 | 0.17 0.58 0.81 0.83 0.83 | 0.873 | 0.799 | 0.713 | 0.701 | 0.756 | 0.833 | 0 | 0.402 | 0.135 | 2 | 0.090 | 0.103 | 206/2661 | 0.31/0.68 | 2.544 | 3949 |
| names | 281 | error 5 fail 31 pass 245 | 0.26 0.65 0.85 0.87 0.87 | 0.870 | 0.787 | 0.701 | 0.692 | 0.697 | 0.817 | 0.007 | 0.423 | 0.128 | 3 | 0.092 | 0.098 | 194/2614 | 0.31/0.68 | 2.299 | 3673 |

Paired McNemar on gold_pass_no_nn, against base:

- names: passes only here 15, only in base 9, p = 0.3075

Paired McNemar on gold_pass_full, against base:

- names: passes only here 2, only in base 4, p = 0.6875
