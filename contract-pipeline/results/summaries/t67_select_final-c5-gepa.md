# T67 pick one of 5 designs without gold: final-c5-gepa, tuning split (100 items)

| pick | strict | no_nn | table_f1 | attr_f1 | pk_tab | fk_tab | picks that are not sample 0 | strict lost / gained |
|---|---|---|---|---|---|---|---|---|
| sample 0 | 0.170 | 0.480 | 0.883 | 0.821 | 0.721 | 0.675 |  |  |
| mean of 5 | 0.164 | 0.428 | 0.851 | 0.789 | 0.688 | 0.662 |  |  |
| agree | 0.170 | 0.460 | 0.896 | 0.831 | 0.726 | 0.691 | 40 | 1 / 1 |
| cover | 0.180 | 0.470 | 0.887 | 0.830 | 0.724 | 0.691 | 32 | 0 / 1 |
| ground | 0.170 | 0.470 | 0.891 | 0.825 | 0.721 | 0.680 | 26 | 0 / 0 |
| keys | 0.170 | 0.480 | 0.892 | 0.830 | 0.729 | 0.682 | 1 | 0 / 0 |
| links | 0.190 | 0.470 | 0.892 | 0.831 | 0.731 | 0.692 | 10 | 0 / 2 |
| columns | 0.180 | 0.470 | 0.888 | 0.836 | 0.741 | 0.698 | 37 | 1 / 2 |
| combined | 0.180 | 0.460 | 0.891 | 0.830 | 0.729 | 0.694 | 48 | 1 / 2 |
| best of 5 | 0.220 | 0.570 | 0.911 | 0.860 | 0.774 | 0.745 |  |  |

## Are the scores a measurement? AUC against the audit verdict

| split | audited strict failures | audit correct | AUC cover | AUC ground | AUC keys | AUC links | AUC columns |
|---|---|---|---|---|---|---|---|
| tuning | 30 | 22 | 0.32 | 0.28 | 0.50 | 0.77 | 0.45 |
| held-out | 60 | 47 | 0.42 | 0.40 | 0.54 | 0.55 | 0.35 |
