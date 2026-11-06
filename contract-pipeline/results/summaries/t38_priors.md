# T38 attribute P/R/F1 and convention priors (tuning split, compiled)

| contracts | attr P | attr R | attr F1 | table acc | full content | no_nn content |
|---|---|---|---|---|---|---|
| base | 0.848 | 0.839 | 0.837 | 0.519 | 0.150 | 0.410 |
| base + priors | 0.687 | 0.839 | 0.747 | 0.172 | 0.150 | 0.420 |
| few-shot | 0.874 | 0.860 | 0.862 | 0.567 | 0.160 | 0.420 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes are read from the table above or copied from other summary files.

Priors add no recall (0.839 to 0.839) and cost precision (0.848 to 0.687): the missing conventional columns are named or placed differently. Extra columns never lower gold pass, so attribute precision must be reported next to it. Base table accuracy 0.519 and attribute F1 0.837 are in the range that the RSchema paper reports for SchemaAgent with GPT-4o (49.9, 79.5), under a different matcher.
