# T29 GEPA on the contract instruction

DSPy 3.4.1 GEPA, task model qwen35-122b without reasoning, reflection model qwen35-122b
(reasoning low), metric: T28 score with its feedback text. Tuning split: 50 items to train
on, 50 to select on (seed 664). Budget 400 metric calls, 17 iterations, 1 h 41 min.

| program | validation T28 score (50 items) |
|---|---|
| seed (prompts/contract.txt, reordered) | 0.461 |
| iteration 1 | 0.495 |
| iteration 11 (best, exported) | 0.521 |
| iteration 17 | 0.520 |

The exported prompt (prompts/contract_gepa.txt) adds six guidelines. Two of them restate
findings that the analysis made by hand: list every attribute that the description names
(T34: missing columns), and key event tables by their participants plus the time instead
of a generated id (T36/T40: 52 of 82 gold tables of that shape). The validation items
chose the best program, so 0.521 is optimistic; T41 measures it through compile, and only
a held-out run is a fair test.
