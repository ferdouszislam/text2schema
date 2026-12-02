# T30 compile the contract directly

| run | items | loop no_nn | compiled no_nn | loop full | compiled full |
|---|---|---|---|---|---|
| tune-base | 98 | 0.388 | 0.459 | 0.143 | 0.133 |
| tune-t11-names | 98 | 0.439 | 0.459 | 0.133 | 0.133 |
| tune-t8-reason | 97 | 0.268 | 0.289 | 0.093 | 0.103 |
| final-c2_f2 | 374 | 0.404 | 0.452 | 0.139 | 0.131 |

Paired exact McNemar, compiled vs loop:

- tune-base: no_nn: compiled only 9, loop only 2, p = 0.0654; full: compiled only 0, loop only 1, p = 1.0000
- tune-t11-names: no_nn: compiled only 2, loop only 0, p = 0.5000; full: compiled only 0, loop only 0, p = 1.0000
- tune-t8-reason: no_nn: compiled only 4, loop only 2, p = 0.6875; full: compiled only 1, loop only 0, p = 1.0000
- final-c2_f2: no_nn: compiled only 27, loop only 9, p = 0.0039; full: compiled only 3, loop only 6, p = 0.5078
