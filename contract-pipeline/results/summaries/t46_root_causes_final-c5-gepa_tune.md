# T46 root-cause classes: final-c5-gepa, tune split (100 items)

| item result | count | share |
|---|---|---|
| missing columns | 31 | 0.310 |
| missing columns and wrong rule | 39 | 0.390 |
| no answer | 2 | 0.020 |
| pass | 17 | 0.170 |
| wrong rule | 11 | 0.110 |

| violated key or FK, class | count | share |
|---|---|---|
| Inclusion too strong: gold has no FK | 10 | 0.077 |
| Inclusion too strong: gold has no FK (fuzzy) | 17 | 0.131 |
| Inclusion too weak: not declared | 1 | 0.008 |
| Inclusion too weak: not declared (fuzzy) | 9 | 0.069 |
| Inclusion too weak: wrong target | 1 | 0.008 |
| Inclusion too weak: wrong target (fuzzy) | 11 | 0.085 |
| Key too strong: gold key dropped | 24 | 0.185 |
| Key too strong: gold key dropped (fuzzy) | 9 | 0.069 |
| Key too strong: narrower | 8 | 0.062 |
| Key too strong: other | 8 | 0.062 |
| Key too strong: other (UNIQUE) | 2 | 0.015 |
| Key too strong: other (fuzzy) | 5 | 0.038 |
| Key too weak: key on extra column | 4 | 0.031 |
| Key too weak: key on extra column (fuzzy) | 4 | 0.031 |
| Key too weak: other | 4 | 0.031 |
| Key too weak: other (fuzzy) | 4 | 0.031 |
| Key too weak: wider | 5 | 0.038 |
| Key too weak: wider (fuzzy) | 4 | 0.031 |

| missing gold column, T34 class | count | share |
|---|---|---|
| A2 no table | 133 | 0.395 |
| B1 other table | 28 | 0.083 |
| B2 renamed | 112 | 0.332 |
| B3 absent attr in text | 10 | 0.030 |
| B3 absent attr not in text | 27 | 0.080 |
| B3 absent id in text | 20 | 0.059 |
| B3 absent id not in text | 7 | 0.021 |

| items failing on columns only, classes present | count | share |
|---|---|---|
| A2 no table | 6 | 0.194 |
| A2 no table + B2 renamed | 3 | 0.097 |
| B1 other table | 3 | 0.097 |
| B1 other table + B2 renamed | 2 | 0.065 |
| B1 other table + B3 absent attr | 1 | 0.032 |
| B2 renamed | 10 | 0.323 |
| B2 renamed + B3 absent attr | 1 | 0.032 |
| B2 renamed + B3 absent attr + B3 absent id | 1 | 0.032 |
| B2 renamed + B3 absent id | 1 | 0.032 |
| B3 absent attr | 2 | 0.065 |
| B3 absent id | 1 | 0.032 |
