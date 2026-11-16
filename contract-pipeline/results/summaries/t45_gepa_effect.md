# T45 GEPA effect and how much is right (content matching, errors fail)

## held-out (281 items)

### final-c5-base

| answered | all gold columns | no wrong rule (no_nn) | strict |
|---|---|---|---|
| 276 (0.982) | 93 (0.331) | 106 (0.377) | 41 (0.146) |

Column precision 0.867, recall 0.860 (mean over answered items)

| rule type | gold rules checked | enforced | schema rules checked | allowed by gold |
|---|---|---|---|---|
| Key | 1045 | 0.873 | 1016 | 0.877 |
| Inclusion | 781 | 0.914 | 775 | 0.917 |
| FD | 0 | 1.000 | 0 | 1.000 |
| NotNull | 820 | 0.971 | 4238 | 0.412 |

### final-c5-gepa

| answered | all gold columns | no wrong rule (no_nn) | strict |
|---|---|---|---|
| 279 (0.993) | 90 (0.320) | 97 (0.345) | 50 (0.178) |

Column precision 0.876, recall 0.847 (mean over answered items)

| rule type | gold rules checked | enforced | schema rules checked | allowed by gold |
|---|---|---|---|---|
| Key | 1000 | 0.887 | 1059 | 0.822 |
| Inclusion | 757 | 0.917 | 795 | 0.868 |
| FD | 0 | 1.000 | 0 | 1.000 |
| NotNull | 833 | 0.970 | 4298 | 0.399 |

Strict: final-c5-gepa only 18, final-c5-base only 9, p = 0.1221

- final-c5-gepa wins, cause of fail in the other run: wrong rule 14, missing columns 2, missing columns and wrong rule 2
  - wrong rule types there (items): Key too weak 12, Key too strong 5, Inclusion too weak 2, Inclusion too strong 1
- final-c5-base wins, cause of fail in the other run: missing columns and wrong rule 8, wrong rule 1
  - wrong rule types there (items): Key too strong 8, Inclusion too strong 3, Key too weak 2, Inclusion too weak 1

## all (381 items)

### final-c5-base

| answered | all gold columns | no wrong rule (no_nn) | strict |
|---|---|---|---|
| 374 (0.982) | 124 (0.325) | 147 (0.386) | 56 (0.147) |

Column precision 0.866, recall 0.859 (mean over answered items)

| rule type | gold rules checked | enforced | schema rules checked | allowed by gold |
|---|---|---|---|---|
| Key | 1408 | 0.882 | 1388 | 0.874 |
| Inclusion | 1033 | 0.908 | 1029 | 0.909 |
| FD | 0 | 1.000 | 0 | 1.000 |
| NotNull | 1091 | 0.973 | 5707 | 0.410 |

### final-c5-gepa

| answered | all gold columns | no wrong rule (no_nn) | strict |
|---|---|---|---|
| 377 (0.990) | 118 (0.310) | 145 (0.381) | 67 (0.176) |

Column precision 0.876, recall 0.848 (mean over answered items)

| rule type | gold rules checked | enforced | schema rules checked | allowed by gold |
|---|---|---|---|---|
| Key | 1345 | 0.897 | 1431 | 0.829 |
| Inclusion | 1003 | 0.915 | 1058 | 0.864 |
| FD | 0 | 1.000 | 0 | 1.000 |
| NotNull | 1104 | 0.974 | 5818 | 0.394 |

Strict: final-c5-gepa only 21, final-c5-base only 10, p = 0.0708

- final-c5-gepa wins, cause of fail in the other run: wrong rule 16, missing columns and wrong rule 3, missing columns 2
  - wrong rule types there (items): Key too weak 14, Key too strong 6, Inclusion too weak 2, Inclusion too strong 1
- final-c5-base wins, cause of fail in the other run: missing columns and wrong rule 8, wrong rule 2
  - wrong rule types there (items): Key too strong 9, Key too weak 3, Inclusion too strong 3, Inclusion too weak 1
