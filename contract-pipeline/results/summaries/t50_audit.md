# T50 audit of 30 strict failures (final-c5-gepa, tuning split)

| units | n | MISS | WRONG | CONV | SCORER | GOLD |
|---|---|---|---|---|---|---|
| all | 141 | 5 (0.04) | 3 (0.02) | 50 (0.35) | 65 (0.46) | 18 (0.13) |
| gold table | 12 | 1 (0.08) | 0 (0.00) | 8 (0.67) | 1 (0.08) | 2 (0.17) |
| gold column | 78 | 4 (0.05) | 0 (0.00) | 27 (0.35) | 36 (0.46) | 11 (0.14) |
| rule | 51 | 0 (0.00) | 3 (0.06) | 15 (0.29) | 28 (0.55) | 5 (0.10) |

Items: 30. Correct by the rubric: 22. One model error: 8. Two or more: 0.

Tuning items 100; strict passes 17; no schema 2; failures with a schema 81.
Strict if correct-by-rubric failures passed: 0.76 (95% interval 0.62 to 0.87).
