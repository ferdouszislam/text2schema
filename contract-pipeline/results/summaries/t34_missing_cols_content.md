# T34 missing gold columns (final-c2_f2, compiled contracts, content=True)

Items: 374; gold columns: 8126; missing: 1210 (14.9%)
Items that pass without NOT NULL but fail strict (missing columns only): 91

| class | columns | share | only class in item |
|---|---|---|---|
| A1 table name | 15 | 1.2% | 1 |
| A2 no table | 594 | 49.1% | 17 |
| B1 other table | 102 | 8.4% | 8 |
| B2 renamed | 317 | 26.2% | 12 |
| B3 absent attr in text | 41 | 3.4% | 3 |
| B3 absent attr not in text | 90 | 7.4% | 4 |
| B3 absent id in text | 39 | 3.2% | 1 |
| B3 absent id not in text | 12 | 1.0% | 0 |

Items by number of missing gold columns:

| missing | items |
|---|---|
| 0 | 124 |
| 1-2 | 88 |
| 3-5 | 87 |
| 6+ | 75 |

Unmatched junction-style gold tables (2+ FKs, at most 4 columns):

| what the generated schema has | tables |
|---|---|
| present as a FK column | 43 |
| relationship absent | 20 |
| junction table under another name | 14 |
| an end table unmatched | 9 |
| self relation | 3 |
