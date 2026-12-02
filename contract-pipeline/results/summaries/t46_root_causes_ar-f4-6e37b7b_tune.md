# T46 root-cause classes: ar-f4-6e37b7b, tune split (100 items)

| item result | count | share |
|---|---|---|
| missing columns | 29 | 0.290 |
| missing columns and wrong rule | 40 | 0.400 |
| no answer | 3 | 0.030 |
| pass | 15 | 0.150 |
| wrong rule | 13 | 0.130 |

| violated key or FK, class | count | share |
|---|---|---|
| Inclusion too strong: gold has no FK | 9 | 0.068 |
| Inclusion too strong: gold has no FK (fuzzy) | 8 | 0.061 |
| Inclusion too weak: not declared | 9 | 0.068 |
| Inclusion too weak: not declared (fuzzy) | 14 | 0.106 |
| Inclusion too weak: wrong target | 1 | 0.008 |
| Inclusion too weak: wrong target (fuzzy) | 9 | 0.068 |
| Key too strong: gold key dropped | 15 | 0.114 |
| Key too strong: gold key dropped (fuzzy) | 7 | 0.053 |
| Key too strong: narrower | 6 | 0.045 |
| Key too strong: narrower (fuzzy) | 3 | 0.023 |
| Key too strong: other | 6 | 0.045 |
| Key too strong: other (UNIQUE) | 3 | 0.023 |
| Key too strong: other (fuzzy) | 7 | 0.053 |
| Key too weak: key on extra column | 10 | 0.076 |
| Key too weak: key on extra column (fuzzy) | 8 | 0.061 |
| Key too weak: other | 4 | 0.030 |
| Key too weak: other (fuzzy) | 3 | 0.023 |
| Key too weak: wider | 7 | 0.053 |
| Key too weak: wider (fuzzy) | 3 | 0.023 |

| missing gold column, T34 class | count | share |
|---|---|---|
| A2 no table | 78 | 0.269 |
| B1 other table | 44 | 0.152 |
| B2 renamed | 110 | 0.379 |
| B3 absent attr in text | 17 | 0.059 |
| B3 absent attr not in text | 23 | 0.079 |
| B3 absent id in text | 13 | 0.045 |
| B3 absent id not in text | 5 | 0.017 |

| items failing on columns only, classes present | count | share |
|---|---|---|
| A2 no table | 4 | 0.138 |
| A2 no table + B1 other table | 1 | 0.034 |
| A2 no table + B2 renamed | 2 | 0.069 |
| A2 no table + B3 absent id | 1 | 0.034 |
| B1 other table | 7 | 0.241 |
| B1 other table + B2 renamed | 4 | 0.138 |
| B1 other table + B3 absent attr | 2 | 0.069 |
| B2 renamed | 6 | 0.207 |
| B3 absent attr | 2 | 0.069 |
