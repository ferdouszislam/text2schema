# T30 compile the contract directly

| run | items | loop no_nn | compiled no_nn | loop full | compiled full |
|---|---|---|---|---|---|
| tune-base | 98 | 0.388 | 0.459 | 0.143 | 0.133 |
| tune-t11-names | 98 | 0.439 | 0.459 | 0.133 | 0.133 |
| tune-t8-reason | 97 | 0.268 | 0.289 | 0.093 | 0.103 |
| final-c2_f2 | 374 | 0.404 | 0.452 | 0.139 | 0.131 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes come from one-off commands run in the session, not from the script above; they are not yet reproducible from the repository.

Paired on final-c2_f2 (374 items), exact McNemar: gold_pass_no_nn compiled only 27, loop only 9, p = 0.0039; gold_pass_full compiled only 3, loop only 6, p = 0.51.
