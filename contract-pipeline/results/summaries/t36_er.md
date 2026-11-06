# T36 ER-first contracts with code mapping (tuning split, compiled)

Items: 100; ER failures: 0

| contracts | no_nn name | full name | no_nn content | full content | T28 score |
|---|---|---|---|---|---|
| base | 0.450 | 0.130 | 0.410 | 0.150 | 0.499 |
| few-shot | 0.470 | 0.140 | 0.420 | 0.160 | 0.530 |
| ER standard | 0.240 | 0.060 | 0.220 | 0.070 | 0.405 |
| ER model | 0.210 | 0.040 | 0.200 | 0.050 | 0.386 |
| ER all | 0.210 | 0.020 | 0.200 | 0.030 | 0.360 |

few-shot vs base, full content: only few-shot 4, only base 3

ER standard vs base, full content: only ER standard 3, only base 11

ER model vs base, full content: only ER model 3, only base 13

ER all vs base, full content: only ER all 2, only base 14

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes come from one-off commands run in the session, not from the script above; they are not yet reproducible from the repository.

Why ER-first loses: keys too strong (118 extra-key violations vs 50 for base). Gold keys a relationship or event table by its participants plus its time (Subscription_Record: customer, plan, subscription time); the mapping gave M:N tables (left, right), and the ER model makes events entities with their own id. With the time column added to relationship keys (er_map._is_time): standard 0.280, model 0.270, all 0.270 no_nn content; full content 0.110, 0.090, 0.040. Still below base (0.410, 0.150).
