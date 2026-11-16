# T46 root-cause classes: final-c5-stack, heldout split (281 items)

| item result | count | share |
|---|---|---|
| missing columns | 54 | 0.192 |
| missing columns and wrong rule | 137 | 0.488 |
| no answer | 1 | 0.004 |
| pass | 47 | 0.167 |
| wrong rule | 42 | 0.149 |

| violated key or FK, class | count | share |
|---|---|---|
| Inclusion too strong: gold has no FK | 28 | 0.067 |
| Inclusion too strong: gold has no FK (fuzzy) | 21 | 0.051 |
| Inclusion too weak: not declared | 14 | 0.034 |
| Inclusion too weak: not declared (fuzzy) | 48 | 0.116 |
| Inclusion too weak: wrong target | 1 | 0.002 |
| Inclusion too weak: wrong target (fuzzy) | 12 | 0.029 |
| Key too strong: gold has no key | 4 | 0.010 |
| Key too strong: gold has no key (fuzzy) | 3 | 0.007 |
| Key too strong: gold key dropped | 40 | 0.096 |
| Key too strong: gold key dropped (fuzzy) | 29 | 0.070 |
| Key too strong: narrower | 19 | 0.046 |
| Key too strong: narrower (fuzzy) | 3 | 0.007 |
| Key too strong: other | 24 | 0.058 |
| Key too strong: other (UNIQUE) | 14 | 0.034 |
| Key too strong: other (UNIQUE) (fuzzy) | 1 | 0.002 |
| Key too strong: other (fuzzy) | 24 | 0.058 |
| Key too weak: key on extra column | 36 | 0.087 |
| Key too weak: key on extra column (fuzzy) | 35 | 0.084 |
| Key too weak: other | 6 | 0.014 |
| Key too weak: other (fuzzy) | 10 | 0.024 |
| Key too weak: wider | 26 | 0.063 |
| Key too weak: wider (fuzzy) | 17 | 0.041 |

| missing gold column, T34 class | count | share |
|---|---|---|
| A1 table name | 8 | 0.009 |
| A2 no table | 456 | 0.499 |
| B1 other table | 91 | 0.100 |
| B2 renamed | 179 | 0.196 |
| B3 absent attr in text | 33 | 0.036 |
| B3 absent attr not in text | 83 | 0.091 |
| B3 absent id in text | 51 | 0.056 |
| B3 absent id not in text | 12 | 0.013 |

| items failing on columns only, classes present | count | share |
|---|---|---|
| A1 table name | 1 | 0.019 |
| A1 table name + B1 other table + B2 renamed + B3 absent attr + B3 absent id | 1 | 0.019 |
| A2 no table | 9 | 0.167 |
| A2 no table + B1 other table | 4 | 0.074 |
| A2 no table + B1 other table + B3 absent attr | 1 | 0.019 |
| A2 no table + B2 renamed | 4 | 0.074 |
| A2 no table + B3 absent attr | 3 | 0.056 |
| A2 no table + B3 absent id | 3 | 0.056 |
| B1 other table | 6 | 0.111 |
| B1 other table + B2 renamed | 1 | 0.019 |
| B1 other table + B3 absent attr | 1 | 0.019 |
| B2 renamed | 10 | 0.185 |
| B2 renamed + B3 absent attr | 2 | 0.037 |
| B3 absent attr | 6 | 0.111 |
| B3 absent attr + B3 absent id | 2 | 0.037 |
