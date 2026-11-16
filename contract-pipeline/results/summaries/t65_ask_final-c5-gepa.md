# T65 oracle answers on disputed tables: final-c5-gepa, tuning split (100 items)

Questions (disputed tables): 582 over 100 items, mean 5.8, max 15; items with no question: 4; tables in the built schemas: 378.

| variant | strict | no_nn | table_acc (up / low) | attr_acc (up / low) | pk_acc (up / low) | fk_acc (up / low) | strict vs none (lost / gained, p) |
|---|---|---|---|---|---|---|---|
| sample0 | 0.170 | 0.480 | 56.0 / 15.0 | 24.0 / 0.0 | 31.0 / 7.0 | 31.0 / 6.0 | 0 / 0, p = 1.0000 |
| ask | 0.220 | 0.680 | 39.0 / 15.0 | 21.0 / 1.0 | 28.0 / 8.0 | 25.0 / 5.0 | 0 / 5, p = 0.0625 |
| oracle | 0.220 | 0.510 | 57.0 / 15.0 | 25.0 / 0.0 | 34.0 / 7.0 | 34.0 / 6.0 | 0 / 5, p = 0.0625 |
