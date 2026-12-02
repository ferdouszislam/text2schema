# T104 latency, tokens and quality: qwen38-27b, client on a PC, model on the Aleph gateway, cleaned dataset

Items run one at a time; every model call is a real call (no cache). Times are wall-clock seconds per item.

| pipeline | items | with a schema | model calls per item | tokens in per item | tokens out per item | time mean | time median | time 90th pct | share of time in model calls |
|---|---|---|---|---|---|---|---|---|---|
| ours | 375 | 370 | 1.00 | 632 | 1003 | 11.3 | 9.4 | 16.6 | 0.998 |
| ours+nf | 375 | 370 | 2.62 | 3411 | 2032 | 23.6 | 19.0 | 40.5 | 0.996 |
| his | 375 | 375 | 3.41 | 6754 | 578 | 8.7 | 7.6 | 14.9 | 0.989 |

| pipeline | stage | uses per item | seconds per use (mean) | seconds per item (mean) |
|---|---|---|---|---|
| ours | contract | 1.00 | 11.31 | 11.31 |
| ours | compile | 0.99 | 0.00 | 0.00 |
| ours | z3 check | 0.99 | 0.03 | 0.02 |
| ours+nf | contract | 1.00 | 11.31 | 11.31 |
| ours+nf | compile | 1.06 | 0.00 | 0.00 |
| ours+nf | z3 check | 1.06 | 0.02 | 0.03 |
| ours+nf | fd extraction | 0.99 | 3.75 | 3.70 |
| ours+nf | nf verifier | 0.99 | 0.07 | 0.07 |
| ours+nf | revision | 0.64 | 13.38 | 8.53 |
| his | his call | 3.41 | 2.51 | 8.56 |
| his | his verifier | 1.00 | 0.10 | 0.10 |
| his | his sql writer | 1.00 | 0.00 | 0.00 |
| his | his schema parse | 1.00 | 0.00 | 0.00 |

| pipeline | strict | no_nn | PK accuracy | FK accuracy | status counts |
|---|---|---|---|---|---|
| ours | 0.160 | 0.373 | 0.053 | 0.085 | {'schema': 370, 'no schema': 5} |
| ours+nf | 0.168 | 0.373 | 0.053 | 0.085 | {'verified': 161, 'same': 170, 'guard': 33, 'limit': 3, 'no schema': 5, 'error': 1, 'no revision': 2} |
| his | 0.000 | 0.133 | 0.037 | 0.011 | {'verified': 125, 'early-stop': 184, 'exhausted': 66} |

Model calls that failed: 0. Retries inside calls that gave an answer: 3. 'his' has no foreign keys in its SQL (T96), so its FK accuracy is low by design.
