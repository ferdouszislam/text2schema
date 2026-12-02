# T62 consensus pick over 5 samples: final-c5-gepa, tuning split (100 items)

| variant | strict | no_nn | table_acc (up / low) | attr_acc (up / low) | pk_acc (up / low) | fk_acc (up / low) | strict vs none (lost / gained, p) |
|---|---|---|---|---|---|---|---|
| sample0 | 0.170 | 0.480 | 56.0 / 15.0 | 24.0 / 0.0 | 31.0 / 7.0 | 31.0 / 6.0 | 0 / 0, p = 1.0000 |
| sample1 | 0.150 | 0.400 | 54.0 / 14.0 | 24.0 / 1.0 | 27.0 / 7.0 | 32.0 / 6.0 | 3 / 1, p = 0.6250 |
| consensus | 0.170 | 0.460 | 57.0 / 15.0 | 23.0 / 1.0 | 31.0 / 6.0 | 33.0 / 7.0 | 1 / 1, p = 1.0000 |
| oracle | 0.220 | 0.510 | 57.0 / 15.0 | 25.0 / 0.0 | 34.0 / 7.0 | 34.0 / 6.0 | 0 / 5, p = 0.0625 |

## Agreement of the 5 samples as a confidence signal

| items by mean agreement | items | mean agreement | strict of sample 0 | items where a sample passes strict |
|---|---|---|---|---|
| lowest third | 33 | 0.483 | 0.061 | 5 |
| middle third | 33 | 0.787 | 0.212 | 9 |
| highest third | 34 | 0.963 | 0.235 | 8 |

Items by number of samples that pass strict (0 to 5): [78, 4, 2, 1, 4, 11].
