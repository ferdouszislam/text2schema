# T73 fault injection on the compile check: final-c5-gepa, tuning split, k = 3, seed 73

| kind | operator | mutants | z3 alarm | sets alarm | text alarm | z3 alarms confirmed by SQLite | no z3 alarm, refuted by SQLite | timeouts |
|---|---|---|---|---|---|---|---|---|
| fault | drop_key | 97 | 97 | 97 | 97 | 97 of 97 | 0 of 0 | 0 |
| fault | pk_to_unique | 97 | 1 | 97 | 97 | 1 of 1 | 4 of 96 | 0 |
| fault | key_add_col | 90 | 90 | 90 | 90 | 90 of 90 | 0 of 0 | 0 |
| fault | key_drop_col | 72 | 72 | 72 | 72 | 72 of 72 | 0 of 0 | 0 |
| fault | drop_fk | 95 | 94 | 95 | 95 | 94 of 94 | 0 of 1 | 0 |
| fault | fk_retarget | 86 | 86 | 86 | 86 | 86 of 86 | 0 of 0 | 0 |
| fault | drop_nn | 97 | 59 | 97 | 97 | 59 of 59 | 0 of 38 | 0 |
| fault | add_nn | 58 | 58 | 58 | 58 | 58 of 58 | 0 of 0 | 0 |
| fault | add_unique | 97 | 97 | 97 | 97 | 97 of 97 | 0 of 0 | 0 |
| fault | all | 789 | 654 | 789 | 789 | 654 of 654 | 4 of 135 | 0 |
| rewrite | reorder | 97 | 0 | 0 | 91 | 0 of 0 | 0 of 97 | 0 |
| rewrite | nn_on_pk | 2 | 0 | 2 | 2 | 0 of 0 | 0 of 2 | 0 |
| rewrite | unique_on_pk | 97 | 0 | 97 | 97 | 0 of 0 | 0 of 97 | 0 |
| rewrite | unique_superset | 97 | 0 | 97 | 97 | 0 of 0 | 0 of 97 | 0 |
| rewrite | all | 293 | 0 | 196 | 287 | 0 of 0 | 0 of 293 | 0 |
