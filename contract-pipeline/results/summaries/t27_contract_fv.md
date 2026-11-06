# T27 contract-layer formal checks

## B. Keys implied by the contract's FDs (final-c2_f2 contracts)

- contracts: 374; with at least one implied, unlisted key: 19
- implied keys: 34; equal to a gold key: 0

## A. Rule precision by entailment support (vote-5 samples, Z3, k=3)

Items: 363. Support = samples (of up to 5) that imply the rule.

| type | support | rules | in gold | precision |
|---|---|---|---|---|
| Inclusion | 1 | 10 | 1 | 0.10 |
| Inclusion | 2 | 18 | 9 | 0.50 |
| Inclusion | 3 | 30 | 19 | 0.63 |
| Inclusion | 4 | 119 | 51 | 0.43 |
| Inclusion | 5 | 1198 | 772 | 0.64 |
| Key | 1 | 77 | 7 | 0.09 |
| Key | 2 | 35 | 8 | 0.23 |
| Key | 3 | 49 | 24 | 0.49 |
| Key | 4 | 150 | 78 | 0.52 |
| Key | 5 | 1511 | 1061 | 0.70 |
| NotNull | 1 | 442 | 57 | 0.13 |
| NotNull | 2 | 471 | 90 | 0.19 |
| NotNull | 3 | 682 | 75 | 0.11 |
| NotNull | 4 | 1044 | 157 | 0.15 |
| NotNull | 5 | 3705 | 438 | 0.12 |
