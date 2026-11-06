# T33 LLM answers to counterexample questions (gold as reference)

Items: 40; questions: 337; gold says forbidden: 297

| prompt | accuracy | FORBIDDEN answers | forbidden recall | forbidden precision |
|---|---|---|---|---|
| v1 | 0.404 | 116 | 0.357 | 0.914 |
| v2 | 0.893 | 323 | 0.983 | 0.904 |

| contract | gold pass no_nn (compiled) |
|---|---|
| sample0 | 0.375 |
| oracle | 0.500 |
| v1 | 0.100 |
| v2 | 0.350 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes are read from the table above or copied from other summary files.

Base rate: 88% of the rules are implied by gold, so always answering FORBIDDEN has accuracy 0.88. v2 is near that (it keeps 96% of rules) and v1 deletes most rules. Neither prompt separates right from wrong rules.
