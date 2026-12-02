# T104 latency, tokens and quality: qwen3.8:27b-q8_0, client and model on one Vulcan node (Ollama, one L40S), cleaned dataset

Items run one at a time; every model call is a real call (no cache). Times are wall-clock seconds per item.

| pipeline | items | with a schema | model calls per item | tokens in per item | tokens out per item | time mean | time median | time 90th pct | share of time in model calls |
|---|---|---|---|---|---|---|---|---|---|
| ours | 375 | 375 | 1.00 | 632 | 989 | 53.3 | 49.6 | 80.2 | 0.988 |
| ours+nf | 375 | 375 | 2.62 | 3442 | 2021 | 110.5 | 98.0 | 190.3 | 0.987 |
| his | 375 | 374 | 3.41 | 6824 | 586 | 39.2 | 37.5 | 64.0 | 0.972 |

| pipeline | stage | uses per item | seconds per use (mean) | seconds per item (mean) |
|---|---|---|---|---|
| ours | contract | 1.00 | 52.64 | 52.64 |
| ours | compile | 1.00 | 0.00 | 0.00 |
| ours | z3 check | 1.00 | 0.62 | 0.62 |
| ours+nf | contract | 1.00 | 52.64 | 52.64 |
| ours+nf | compile | 1.06 | 0.00 | 0.00 |
| ours+nf | z3 check | 1.06 | 0.61 | 0.65 |
| ours+nf | fd extraction | 1.00 | 17.62 | 17.62 |
| ours+nf | nf verifier | 1.00 | 0.82 | 0.82 |
| ours+nf | revision | 0.62 | 62.11 | 38.76 |
| his | his call | 3.41 | 11.18 | 38.12 |
| his | his verifier | 1.00 | 1.11 | 1.10 |
| his | his sql writer | 1.00 | 0.00 | 0.00 |
| his | his schema parse | 1.00 | 0.00 | 0.00 |

| pipeline | strict | no_nn | PK accuracy | FK accuracy | status counts |
|---|---|---|---|---|---|
| ours | 0.160 | 0.379 | 0.053 | 0.085 | {'schema': 375} |
| ours+nf | 0.165 | 0.381 | 0.053 | 0.088 | {'verified': 161, 'same': 179, 'guard': 32, 'limit': 1, 'error': 2} |
| his | 0.000 | 0.131 | 0.040 | 0.011 | {'verified': 120, 'early-stop': 205, 'exhausted': 49, 'error: ExtractionError': 1} |

Model calls that failed: 0. Retries inside calls that gave an answer: 0. 'his' has no foreign keys in its SQL (T96), so its FK accuracy is low by design.
