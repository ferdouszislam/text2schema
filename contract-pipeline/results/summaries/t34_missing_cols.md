# T34 missing gold columns (final-c2_f2, compiled contracts)

Items: 374; gold columns: 8126; missing: 1560 (19.2%)
Items that pass without NOT NULL but fail strict (missing columns only): 120

| class | columns | share | items where it is the only class |
|---|---|---|---|
| A1 table name | 274 | 17.6% | 17 |
| A2 no table | 687 | 44.0% | 18 |
| B1 other table | 119 | 7.6% | 6 |
| B2 renamed | 309 | 19.8% | 9 |
| B3 absent attr in text | 37 | 2.4% | 3 |
| B3 absent attr not in text | 86 | 5.5% | 5 |
| B3 absent id in text | 37 | 2.4% | 1 |
| B3 absent id not in text | 11 | 0.7% | 0 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes come from one-off commands run in the session, not from the script above; they are not yet reproducible from the repository.

With content matching, A1 falls from 274 to 15 columns: most A1 cases were table-name misses of the scorer. Of the 123 junction-style gold tables unmatched by name: 36 exist in the generated schema under another name, 43 are present as a FK column on an entity (convention difference), 22 are absent, 19 have an unmatched end table, 3 are self relations.
