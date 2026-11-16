# T61 agreement of runs with gold and with each other (models)

| split | prediction | reference | strict | table_acc | attr_acc | pk_acc | fk_acc |
|---|---|---|---|---|---|---|---|
| tuning | final-c2_f2 | gold | 15.0 | 52.0 | 19.0 | 21.0 | 35.0 |
| tuning | final-c2_f2 | other runs | 22.5 | 61.5 | 34.5 | 42.0 | 52.5 |
| tuning | size-qwen27_c2_f2 | gold | 9.0 | 49.0 | 14.0 | 16.0 | 32.0 |
| tuning | size-qwen27_c2_f2 | other runs | 23.0 | 64.5 | 34.0 | 41.5 | 54.0 |
| tuning | size-gptoss_c2_f2 | gold | 9.0 | 43.0 | 16.0 | 20.0 | 28.0 |
| tuning | size-gptoss_c2_f2 | other runs | 18.5 | 58.0 | 32.5 | 36.5 | 48.5 |
| held-out | final-c2_f2 | gold | 14.9 | 49.1 | 17.1 | 21.0 | 33.5 |
| held-out | final-c2_f2 | other runs | 30.2 | 69.8 | 39.5 | 54.3 | 55.9 |
| held-out | size-qwen27_c2_f2 | gold | 12.8 | 49.8 | 15.7 | 18.9 | 35.2 |
| held-out | size-qwen27_c2_f2 | other runs | 30.2 | 68.9 | 38.6 | 53.4 | 56.0 |
| held-out | size-gptoss_c2_f2 | gold | 11.0 | 48.0 | 14.6 | 18.5 | 31.3 |
| held-out | size-gptoss_c2_f2 | other runs | 27.6 | 63.9 | 32.9 | 47.5 | 50.7 |
