# T40 event-key rule (tuning split, compiled)

| contracts | no_nn name | full name | no_nn content | full content | T28 score |
|---|---|---|---|---|---|
| base | 0.450 | 0.130 | 0.410 | 0.150 | 0.499 |
| base + event keys | 0.470 | 0.140 | 0.410 | 0.150 | 0.508 |
| few-shot | 0.470 | 0.140 | 0.420 | 0.160 | 0.530 |
| few-shot + event keys | 0.500 | 0.160 | 0.430 | 0.170 | 0.550 |

Tuning split: of 82 gold tables with two or more foreign keys and a time column, 52 are keyed by the foreign keys plus the time, 18 by the foreign keys only, and 12 by their own id. Gains are within noise on 100 items; the stack needs a held-out check.
