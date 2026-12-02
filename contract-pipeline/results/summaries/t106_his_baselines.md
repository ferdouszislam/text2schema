# T106 baselines from his saved run (commit b5ffba8): one-shot and Bernstein, cleaned gold, 375 items

His run: pipeline/results/qwen3.8-27b-q8_0/results.csv (commit in the title). Items 375.

| pipeline | no schema | judged pass | strict | no_nn | data-type accuracy | foreign keys | lost / gained vs ours | p | model calls per item | model s per item (his run) |
|---|---|---|---|---|---|---|---|---|---|---|
| ours (C5-GEPA) | 4 | 0.760 | 0.179 | 0.387 | 0.703 | 1322 | 0 / 0 | 1.0000 | 1.00 | n/a |
| ours 27b | 0 | 0.843 | 0.160 | 0.379 | 0.758 | 1362 | 16 / 47 | 0.0001 | 1.00 | 52.6 |
| ours+nf 27b | 0 | 0.856 | 0.165 | 0.381 | 0.758 | 1387 | 14 / 50 | 0.0000 | 2.62 | 109.0 |
| oneshot | 7 | 0.059 | 0.003 | 0.136 | 0.852 | 0 | 265 / 2 | 0.0000 | 1.99 | 32.7 |
| oneshot+fk | 7 | 0.301 | 0.059 | 0.264 | 0.852 | 591 | 185 / 13 | 0.0000 | 1.99 | 32.7 |
| bernstein | 5 | 0.379 | 0.051 | 0.205 | 0.820 | 1464 | 162 / 19 | 0.0000 | 1.00 | 22.9 |
| his final | 9 | 0.075 | 0.003 | 0.101 | 0.844 | 0 | 261 / 4 | 0.0000 | 5.57 | 73.6 |

His final status: {'early-stop': 179, 'verified': 119, 'exhausted': 68, 'error': 9}.
Model seconds: his rows are his run's llm_seconds (his hardware); the 27b rows of ours are T104 on Vulcan (one L40S); C5-GEPA is the stored run (shared gateway, no time).

