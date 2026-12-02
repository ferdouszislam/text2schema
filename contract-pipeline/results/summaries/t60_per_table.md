# T60 paper PK and FK accuracy: per item (T56) against per table

## Matcher: bge-m3 cosine >= 0.6, exact names, common substring >= 0.75

| run | split | items | pk_acc | pk_tab | pk_any | fk_acc | fk_tab |
|---|---|---|---|---|---|---|---|
| final-c5-gepa | all | 381 | 25.5 | 69.5 | 69.6 | 33.6 | 68.5 |
| final-c5-base | all | 381 | 23.1 | 71.0 | 71.0 | 33.9 | 69.3 |
| final-c2_f2 | all | 381 | 21.0 | 71.3 | 72.8 | 33.9 | 69.8 |
| final-c3 | all | 381 | 73.5 | 92.3 | 94.4 | 84.3 | 95.4 |
| final-c5-gepa | held-out | 281 | 23.5 | 68.6 | 68.7 | 34.5 | 68.9 |
| final-c5-base | held-out | 281 | 22.1 | 70.1 | 70.1 | 34.5 | 69.8 |
| final-c2_f2 | held-out | 281 | 21.0 | 71.0 | 71.9 | 33.5 | 69.6 |
| final-c3 | held-out | 281 | 69.0 | 90.9 | 93.4 | 81.9 | 94.6 |
| final-c5-gepa | tuning | 100 | 31.0 | 72.1 | 72.1 | 31.0 | 67.5 |
| final-c5-base | tuning | 100 | 26.0 | 73.4 | 73.4 | 32.0 | 67.9 |
| final-c2_f2 | tuning | 100 | 21.0 | 72.4 | 75.2 | 35.0 | 70.3 |
| final-c3 | tuning | 100 | 86.0 | 96.2 | 97.3 | 91.0 | 97.9 |

## Matcher: exact names and common substring >= 0.75 only

| run | split | items | pk_acc | pk_tab | pk_any | fk_acc | fk_tab |
|---|---|---|---|---|---|---|---|
| final-c5-gepa | all | 381 | 6.8 | 46.6 | 46.6 | 8.7 | 45.9 |
| final-c5-base | all | 381 | 5.0 | 46.7 | 46.7 | 8.4 | 45.5 |
| final-c2_f2 | all | 381 | 6.6 | 48.0 | 48.4 | 8.1 | 45.2 |
| final-c3 | all | 381 | 73.2 | 92.2 | 94.3 | 84.3 | 95.4 |
| final-c5-gepa | held-out | 281 | 6.8 | 47.2 | 47.3 | 9.6 | 46.0 |
| final-c5-base | held-out | 281 | 5.3 | 47.6 | 47.6 | 9.6 | 46.2 |
| final-c2_f2 | held-out | 281 | 6.8 | 48.9 | 49.1 | 9.3 | 45.9 |
| final-c3 | held-out | 281 | 68.7 | 90.8 | 93.3 | 81.9 | 94.5 |
| final-c5-gepa | tuning | 100 | 7.0 | 44.9 | 44.9 | 6.0 | 45.9 |
| final-c5-base | tuning | 100 | 4.0 | 44.0 | 44.0 | 5.0 | 43.6 |
| final-c2_f2 | tuning | 100 | 6.0 | 45.5 | 46.7 | 5.0 | 43.4 |
| final-c3 | tuning | 100 | 86.0 | 96.2 | 97.3 | 91.0 | 97.9 |

## Why per-item PK fails (all items, bge-m3)

- final-c5-gepa: 1 matched table(s) with another PK: 72; 1 matched table(s) with another PK, and a table missing or extra: 62; 2 matched table(s) with another PK: 24; 2 matched table(s) with another PK, and a table missing or extra: 21; 3+ matched table(s) with another PK: 11; 3+ matched table(s) with another PK, and a table missing or extra: 18; PK correct: 97; all matched tables have the gold PK; a table is missing or extra: 72; no schema: 4
- final-c5-base: 1 matched table(s) with another PK: 73; 1 matched table(s) with another PK, and a table missing or extra: 71; 2 matched table(s) with another PK: 23; 2 matched table(s) with another PK, and a table missing or extra: 19; 3+ matched table(s) with another PK: 8; 3+ matched table(s) with another PK, and a table missing or extra: 6; PK correct: 88; all matched tables have the gold PK; a table is missing or extra: 86; no schema: 7
- final-c2_f2: 1 matched table(s) with another PK: 79; 1 matched table(s) with another PK, and a table missing or extra: 68; 2 matched table(s) with another PK: 22; 2 matched table(s) with another PK, and a table missing or extra: 26; 3+ matched table(s) with another PK: 9; 3+ matched table(s) with another PK, and a table missing or extra: 7; PK correct: 80; all matched tables have the gold PK; a table is missing or extra: 83; no schema: 7
- final-c3: 1 matched table(s) with another PK: 55; 1 matched table(s) with another PK, and a table missing or extra: 1; 2 matched table(s) with another PK: 14; 2 matched table(s) with another PK, and a table missing or extra: 3; 3+ matched table(s) with another PK: 6; 3+ matched table(s) with another PK, and a table missing or extra: 2; PK correct: 280; all matched tables have the gold PK; a table is missing or extra: 20
