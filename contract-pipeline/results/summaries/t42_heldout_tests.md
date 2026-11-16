# T42 held-out paired tests (281 items, compiled, content matching)

| prompt | no_nn | strict | T28 | attr F1 | table acc | no_nn vs base (+/-, p) | strict vs base (+/-, p) |
|---|---|---|---|---|---|---|---|
| gepa | 0.345 | 0.178 | 0.491 | 0.849 | 0.553 | 29/38, p = 0.328 | 18/9, p = 0.122 |
| gepa + few-shot | 0.374 | 0.192 | 0.497 | 0.815 | 0.532 | 32/33, p = 1.000 | 22/9, p = 0.029 |
| base prompt | 0.377 | 0.146 | 0.504 | 0.841 | 0.534 | 0/0, p = 1.000 | 0/0, p = 1.000 |
| base + few-shot | 0.391 | 0.164 | 0.525 | 0.857 | 0.562 | 21/17, p = 0.627 | 12/7, p = 0.359 |
