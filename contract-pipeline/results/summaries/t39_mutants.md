# T39 mutation score vs the T28 score

Runs: 10; items: 931

| metric | item AUC | run Spearman |
|---|---|---|
| mutation score | 0.687 | 0.818 |
| T28 score | 0.842 | 0.939 |

| run | pass | mutation | T28 |
|---|---|---|---|
| tune-base | 0.39 | 0.797 | 0.509 |
| tune-t10-prompt2 | 0.37 | 0.803 | 0.499 |
| tune-t15-reason-cite | 0.34 | 0.751 | 0.462 |
| tune-t16-cite | 0.31 | 0.747 | 0.462 |
| tune-t17-reason-narrow | 0.39 | 0.822 | 0.497 |
| tune-t18-narrow | 0.37 | 0.800 | 0.486 |
| tune-t3-staged | 0.40 | 0.814 | 0.501 |
| tune-t4-vote5 | 0.39 | 0.815 | 0.500 |
| tune-t8-reason | 0.27 | 0.788 | 0.427 |
| tune-t9-json | 0.36 | 0.793 | 0.492 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes are read from the table above or copied from other summary files.

Role 2 check: t15 (complete), t17 and t18 were not used to choose the T28 formula. On these 10 runs the T28 score keeps its quality (AUC 0.842, Spearman 0.939). Pass rates here count only items with a contract (t17: 62 of 100).
