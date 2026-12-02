# T97 the teammate's verifier on our contracts, with a revision loop (final-c5-gepa, tuning split)

Items 100; stored C5-GEPA judged pass 0.750.

Their verifier on the stored contracts (first check):

| check | contracts that pass |
|---|---|
| 2NF | 93 of 98 |
| 3NF | 87 of 98 |
| lossless_decomposition | 50 of 98 |
| dependency_preservation | 97 of 98 |

Errors in the verifier: 1. Mean FDs per contract: 4.6. Revisions per item: 0.93. Verified after the loop: 50 of 98. Contracts changed by the loop: 17.

Judged pass after the loop 0.760: lost 2, gained 3 against stored, p = 1.0000.
