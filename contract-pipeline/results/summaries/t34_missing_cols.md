# T34 missing gold columns (final-c2_f2, compiled contracts, content=False)

Items: 374; gold columns: 8126; missing: 1560 (19.2%)
Items that pass without NOT NULL but fail strict (missing columns only): 120

| class | columns | share | only class in item |
|---|---|---|---|
| A1 table name | 274 | 17.6% | 17 |
| A2 no table | 687 | 44.0% | 18 |
| B1 other table | 119 | 7.6% | 6 |
| B2 renamed | 309 | 19.8% | 9 |
| B3 absent attr in text | 37 | 2.4% | 3 |
| B3 absent attr not in text | 86 | 5.5% | 5 |
| B3 absent id in text | 37 | 2.4% | 1 |
| B3 absent id not in text | 11 | 0.7% | 0 |

Items by number of missing gold columns:

| missing | items |
|---|---|
| 0 | 108 |
| 1-2 | 71 |
| 3-5 | 86 |
| 6+ | 109 |

Unmatched junction-style gold tables (2+ FKs, at most 4 columns):

| what the generated schema has | tables |
|---|---|
| present as a FK column | 43 |
| junction table under another name | 36 |
| relationship absent | 22 |
| an end table unmatched | 19 |
| self relation | 3 |
