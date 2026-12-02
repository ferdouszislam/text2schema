# T96 the teammate's pipeline (commit 59b2ccc) with our model and judge, tuning split

Items 100; stored C5-GEPA judged pass 0.750. No schema: 1. Pipeline status: {'verified': 37, 'early-stop': 36, 'exhausted': 26, 'error: ExtractionError': 1}; schema proposals per item 2.29.

| variant | judged pass | strict | no_nn | foreign keys | lost / gained vs stored | p |
|---|---|---|---|---|---|---|
| as-is | 0.130 | 0.010 | 0.160 | 0 | 64 / 2 | 0.0000 |
| fk | 0.490 | 0.100 | 0.320 | 245 | 32 / 6 | 0.0000 |
