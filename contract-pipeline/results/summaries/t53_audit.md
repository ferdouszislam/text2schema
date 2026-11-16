# T53 audit of 60 strict failures (final-c5-gepa, held-out split, scorer v2)

| units | n | MISS | WRONG | CONV | SCORER | GOLD |
|---|---|---|---|---|---|---|
| all | 285 | 7 (0.02) | 10 (0.04) | 150 (0.53) | 46 (0.16) | 72 (0.25) |
| gold table | 44 | 3 (0.07) | 0 (0.00) | 37 (0.84) | 2 (0.05) | 2 (0.05) |
| gold column | 112 | 4 (0.04) | 0 (0.00) | 40 (0.36) | 15 (0.13) | 53 (0.47) |
| rule | 129 | 0 (0.00) | 10 (0.08) | 73 (0.57) | 29 (0.22) | 17 (0.13) |

Items: 60. Correct by the rubric: 47. One model error: 10. Two or more: 3.

Held-out items 281; strict passes 51; no schema 2; failures with a schema 228.
Strict if correct-by-rubric failures passed: 0.82 (95% interval 0.72 to 0.89).
