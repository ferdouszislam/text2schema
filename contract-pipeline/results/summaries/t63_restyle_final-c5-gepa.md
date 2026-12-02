# T63 restyle to gold style (restyle-v1): final-c5-gepa, tuning split (100 items)

Items: 100; failed calls: 4; schema changed: 74; content kept (name check): 79.

| variant | strict | no_nn | table_acc (up / low) | attr_acc (up / low) | pk_acc (up / low) | fk_acc (up / low) | strict vs none (lost / gained, p) |
|---|---|---|---|---|---|---|---|
| none | 0.170 | 0.480 | 56.0 / 15.0 | 24.0 / 0.0 | 31.0 / 7.0 | 31.0 / 6.0 | 0 / 0, p = 1.0000 |
| restyle | 0.150 | 0.450 | 56.0 / 15.0 | 24.0 / 0.0 | 27.0 / 7.0 | 34.0 / 7.0 | 4 / 2, p = 0.6875 |
| guarded | 0.170 | 0.490 | 56.0 / 15.0 | 24.0 / 0.0 | 30.0 / 7.0 | 32.0 / 6.0 | 1 / 1, p = 1.0000 |
