# T105 ideas from the pipeline of Ferdous Islam, on our contract (held-out)

| variant | judged pass | strict | no_nn | lost / gained vs base | data-type accuracy | output tokens per item |
|---|---|---|---|---|---|---|
| base | 0.758 | 0.178 | 0.345 | 0 / 0 | 0.696 | 1093 |
| types | 0.747 | 0.167 | 0.359 | 17 / 14 | 0.818 | 1368 |

Data-type accuracy: the share of matched columns (exact names) whose type equals gold's (int, text, real, date, bool).
Output tokens: of the contract call only. For his_cover this is the stored call; its extraction call and its revision call are not counted.
