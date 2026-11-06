# T36 ER-first contracts with code mapping (tuning split, compiled)

Items: 100; ER failures: 0

| contracts | no_nn name | full name | no_nn content | full content | T28 score |
|---|---|---|---|---|---|
| base | 0.450 | 0.130 | 0.410 | 0.150 | 0.499 |
| few-shot | 0.470 | 0.140 | 0.420 | 0.160 | 0.530 |
| ER standard, no time key | 0.240 | 0.060 | 0.220 | 0.070 | 0.405 |
| ER standard + time key | 0.310 | 0.100 | 0.280 | 0.110 | 0.439 |
| ER model, no time key | 0.210 | 0.040 | 0.200 | 0.050 | 0.386 |
| ER model + time key | 0.290 | 0.080 | 0.270 | 0.090 | 0.425 |
| ER all, no time key | 0.210 | 0.020 | 0.200 | 0.030 | 0.360 |
| ER all + time key | 0.290 | 0.040 | 0.270 | 0.040 | 0.398 |

few-shot vs base, full content: only few-shot 4, only base 3

ER standard, no time key vs base, full content: only ER standard, no time key 3, only base 11

ER standard + time key vs base, full content: only ER standard + time key 6, only base 10

ER model, no time key vs base, full content: only ER model, no time key 3, only base 13

ER model + time key vs base, full content: only ER model + time key 6, only base 12

ER all, no time key vs base, full content: only ER all, no time key 2, only base 14

ER all + time key vs base, full content: only ER all + time key 2, only base 13

Gold-check violations (content matching, NotNull left out):

- base: too_strong Inclusion 30, too_strong Key 50, too_weak Inclusion 28, too_weak Key 33
- ER standard, no time key: too_strong Inclusion 31, too_strong Key 118, too_weak Inclusion 46, too_weak Key 46
