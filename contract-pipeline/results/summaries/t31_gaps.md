# T31 translation validation gaps (final-c2_f2)

Items: 374; compiled DDL proved equal to its contract (k = 3): 344

| rule type | not stated by the DDL | columns not in gold | implied by gold |
|---|---|---|---|
| FD | 35 | 16 | 4 |
| Inclusion | 12 | 4 | 1 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes are read from the table above or copied from other summary files.

Of the 27 checkable gaps, 5 are implied by gold: about 80% of the rules that SQL cannot state are spec errors. Repair by normalization can help at most 5 rules in 374 items, so it was not built.
