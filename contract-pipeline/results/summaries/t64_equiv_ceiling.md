# T64 ceiling of pass modulo design equivalence (audit labels only)

| split | excused units (cumulative) | items | audit correct | pass | accuracy | kappa |
|---|---|---|---|---|---|---|
| tuning | matcher misses (SCORER) | 30 | 22 | 5 | 0.43 | 0.14 |
| tuning | + other key (CONV, PK and UNIQUE rules) | 30 | 22 | 9 | 0.57 | 0.27 |
| tuning | + other foreign key (CONV, FK rules) | 30 | 22 | 9 | 0.57 | 0.27 |
| tuning | + other tables (CONV, table units) | 30 | 22 | 12 | 0.67 | 0.39 |
| tuning | + other columns (CONV, column units) | 30 | 22 | 17 | 0.83 | 0.64 |
| tuning | + gold rules without support (GOLD, rule units) | 30 | 22 | 17 | 0.83 | 0.64 |
| held-out | matcher misses (SCORER) | 60 | 47 | 0 | 0.22 | 0.00 |
| held-out | + other key (CONV, PK and UNIQUE rules) | 60 | 47 | 6 | 0.32 | 0.06 |
| held-out | + other foreign key (CONV, FK rules) | 60 | 47 | 6 | 0.32 | 0.06 |
| held-out | + other tables (CONV, table units) | 60 | 47 | 11 | 0.40 | 0.12 |
| held-out | + other columns (CONV, column units) | 60 | 47 | 24 | 0.62 | 0.31 |
| held-out | + gold rules without support (GOLD, rule units) | 60 | 47 | 30 | 0.72 | 0.43 |
