# T35 retrieval few-shot contracts (tuning split, compiled)

Items: 100; few-shot failures: 1

| contracts | no_nn name | full name | no_nn content | full content | T28 score |
|---|---|---|---|---|---|
| base | 0.450 | 0.130 | 0.410 | 0.150 | 0.499 |
| fewshot k=2 | 0.470 | 0.140 | 0.420 | 0.160 | 0.530 |

full name: few-shot only 3, base only 2

full content: few-shot only 4, base only 3

Missing gold columns (T34 classes, content table matching, items with a contract):

- base: missing 328 of 2124 gold columns (15.4%): A2 no table 122, B1 other table 28, B2 renamed 128, B3 absent attr in text 13, B3 absent attr not in text 22, B3 absent id in text 10, B3 absent id not in text 5
- few-shot: missing 297 of 2170 gold columns (13.7%): A2 no table 102, B1 other table 33, B2 renamed 111, B3 absent attr in text 10, B3 absent attr not in text 31, B3 absent id in text 6, B3 absent id not in text 4
