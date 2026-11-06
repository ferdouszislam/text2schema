# T35 retrieval few-shot contracts (tuning split, compiled)

Items: 100; few-shot failures: 1

| contracts | no_nn name | full name | no_nn content | full content | T28 score |
|---|---|---|---|---|---|
| base | 0.450 | 0.130 | 0.410 | 0.150 | 0.499 |
| fewshot k=2 | 0.470 | 0.140 | 0.420 | 0.160 | 0.530 |

full name: few-shot only 3, base only 2

full content: few-shot only 4, base only 3

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes come from one-off commands run in the session, not from the script above; they are not yet reproducible from the repository.

Missing gold columns (content matching, compiled): base 15.4%, few-shot 13.7%; whole-table misses 122 to 102, renamed 128 to 111. Strict pass needs zero missing columns over about 22 columns per item; on final-c2_f2 compiled, 124 of 374 items miss none, 88 miss 1-2, 87 miss 3-5, 75 miss 6 or more.
