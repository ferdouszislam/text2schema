# T110 Z3 key witnesses (C5-GEPA contracts, tuning split, 100 items)

Candidates: 24 in 19 items. Judge NO (adopt): 15; no witness: 0. Judge model: qwen35-122b.

| variant | strict | no_nn | PK acc | FK acc |
|---|---|---|---|---|
| base | 0.170 | 0.480 | 0.070 | 0.060 |
| always | 0.130 | 0.410 | 0.070 | 0.060 |
| judged | 0.150 | 0.450 | 0.070 | 0.060 |

| base against | metric | lost | gained | McNemar p |
|---|---|---|---|---|
| always | strict | 4 | 0 | 0.1250 |
| always | PK acc | 0 | 0 | 1.0000 |
| judged | strict | 2 | 0 | 0.5000 |
| judged | PK acc | 0 | 0 | 1.0000 |
