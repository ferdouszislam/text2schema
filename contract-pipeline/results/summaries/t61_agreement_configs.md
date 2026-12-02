# T61 agreement of runs with gold and with each other (configs)

| split | prediction | reference | strict | table_acc | attr_acc | pk_acc | fk_acc |
|---|---|---|---|---|---|---|---|
| tuning | final-c5-gepa | gold | 17.0 | 56.0 | 24.0 | 31.0 | 31.0 |
| tuning | final-c5-gepa | other runs | 26.0 | 77.7 | 34.7 | 37.3 | 54.0 |
| tuning | final-c5-base | gold | 15.0 | 53.0 | 20.0 | 26.0 | 32.0 |
| tuning | final-c5-base | other runs | 29.0 | 77.7 | 41.3 | 54.0 | 57.3 |
| tuning | final-c2_f2 | gold | 15.0 | 52.0 | 19.0 | 21.0 | 35.0 |
| tuning | final-c2_f2 | other runs | 37.3 | 82.7 | 56.7 | 62.0 | 67.0 |
| tuning | full-c1 | gold | 5.0 | 53.0 | 17.0 | 21.0 | 35.0 |
| tuning | full-c1 | other runs | 17.3 | 82.7 | 54.7 | 60.0 | 66.3 |
| held-out | final-c5-gepa | gold | 17.8 | 52.7 | 23.5 | 23.5 | 34.5 |
| held-out | final-c5-gepa | other runs | 25.5 | 75.3 | 35.3 | 39.6 | 58.2 |
| held-out | final-c5-base | gold | 14.6 | 49.5 | 20.6 | 22.1 | 34.5 |
| held-out | final-c5-base | other runs | 34.5 | 75.8 | 48.0 | 56.1 | 62.8 |
| held-out | final-c2_f2 | gold | 14.9 | 49.1 | 17.1 | 21.0 | 33.5 |
| held-out | final-c2_f2 | other runs | 44.4 | 81.0 | 60.5 | 64.2 | 70.5 |
| held-out | full-c1 | gold | 4.6 | 49.5 | 17.4 | 21.4 | 34.2 |
| held-out | full-c1 | other runs | 23.8 | 81.0 | 60.6 | 63.6 | 69.5 |
