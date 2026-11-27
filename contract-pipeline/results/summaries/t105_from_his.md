# T105 three ideas from the pipeline of Ferdous Islam, on our contract (tuning)

| variant | judged pass | strict | no_nn | lost / gained vs base | data-type accuracy | output tokens per item |
|---|---|---|---|---|---|---|
| base | 0.750 | 0.170 | 0.480 | 0 / 0 | 0.725 | 1056 |
| types | 0.770 | 0.180 | 0.480 | 3 / 5 | 0.843 | 1299 |
| compact | 0.380 | 0.030 | 0.160 | 40 / 3 | 0.826 | 165 |
| his_cover | 0.760 | 0.150 | 0.410 | 0 / 1 | 0.723 | 1056 |

Data-type accuracy: the share of matched columns (exact names) whose type equals gold's (int, text, real, date, bool).
Output tokens: of the contract call only. For his_cover this is the stored call; its extraction call and its revision call are not counted.
