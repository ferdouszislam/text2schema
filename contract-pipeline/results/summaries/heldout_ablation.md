| config | items | status | convergence | table_f1 | attr_f1 | pk_acc | fk_acc | type_acc | coverage | gold_pass | gold_pass_no_nn | gold_pass_full | ddl_invalid | too_weak_no_nn | too_strong_no_nn | sqlite_ai_rv | extraction_p_r | rounds | tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 281 | error 5 fail 42 pass 234 | 0.17 0.58 0.81 0.83 0.83 | 0.873 | 0.799 | 0.713 | 0.701 | 0.756 | 0.833 | 0 | 0.402 | 0.135 | 2 | 0.090 | 0.103 | 206/2661 | 0.31/0.68 | 2.544 | 3949 |
| t2_hints | 281 | error 5 fail 30 pass 246 | 0.17 0.63 0.84 0.88 0.88 | 0.874 | 0.802 | 0.719 | 0.700 | 0.755 | 0.833 | 0 | 0.402 | 0.139 | 3 | 0.093 | 0.106 | 207/2666 | 0.31/0.68 | 2.416 | 3854 |
| t3_staged | 281 | error 19 fail 46 pass 216 | 0.12 0.45 0.68 0.76 0.77 | 0.872 | 0.798 | 0.710 | 0.703 | 0.755 | 0.832 | 0.014 | 0.370 | 0.121 | 1 | 0.103 | 0.107 | 359/2699 | 0.33/0.62 | 2.712 | 6359 |
| t4_vote5 | 281 | error 11 fail 46 pass 224 | 0.13 0.45 0.71 0.79 0.80 | 0.872 | 0.798 | 0.711 | 0.705 | 0.755 | 0.833 | 0.018 | 0.377 | 0.128 | 1 | 0.101 | 0.109 | 355/2651 | 0.34/0.63 | 2.765 | 15329 |
| t5_dispute | 281 | error 5 fail 48 pass 228 | 0.17 0.64 0.77 0.80 0.81 | 0.872 | 0.799 | 0.713 | 0.705 | 0.756 | 0.833 | 0.004 | 0.320 | 0.110 | 0 | 0.092 | 0.134 | 204/2726 | 0.31/0.68 | 2.552 | 4366 |

Paired McNemar on gold pass without NotNull, against base:

- t2_hints: passes only here 2, only in base 2, p = 1.0000
- t3_staged: passes only here 10, only in base 19, p = 0.1360
- t4_vote5: passes only here 11, only in base 18, p = 0.2649
- t5_dispute: passes only here 2, only in base 25, p = 0.0000
