# T92 normal-form violation metric (FDs listed on each schema, name filter of T91): final-c5-gepa

## tuning split, 100 items

| schemas | with a schema | FDs after the filter | schemas with a table not in BCNF | schemas with a table not in 3NF | tables not in 3NF / tables |
|---|---|---|---|---|---|
| gold | 100 | 56 | 22 (0.220) | 22 (0.220) | 33 / 449 |
| base | 98 | 25 | 11 (0.112) | 11 (0.112) | 14 / 419 |
| nf_named | 98 | 12 | 1 (0.010) | 1 (0.010) | 2 / 430 |

base against nf_named, schema has a table not in 3NF: removed in 10, added in 0, p = 0.0020.

## held-out split, 281 items

| schemas | with a schema | FDs after the filter | schemas with a table not in BCNF | schemas with a table not in 3NF | tables not in 3NF / tables |
|---|---|---|---|---|---|
| gold | 281 | 110 | 44 (0.157) | 44 (0.157) | 80 / 1299 |
| base | 279 | 56 | 30 (0.108) | 30 (0.108) | 35 / 1223 |
| nf_named | 279 | 26 | 5 (0.018) | 5 (0.018) | 6 / 1251 |

base against nf_named, schema has a table not in 3NF: removed in 25, added in 0, p = 0.0000.
