# T84 C5-base against C5-GEPA on the rubric judge, held-out split

Items 281. Judged pass: base 0.790, gepa 0.758; only base passes 28, only gepa passes 19, p = 0.2430.

| items | run | failed units by kind |
|---|---|---|
| all | final-c5-base | {'MISS C': 25, 'MISS T': 24, 'WRONG R strong': 10, 'WRONG R weak': 9, 'no schema': 5, 'MISS R weak': 3} |
| all | final-c5-gepa | {'WRONG R strong': 29, 'MISS C': 28, 'MISS T': 22, 'WRONG R weak': 15, 'MISS R weak': 5, 'no schema': 2} |
| only base passes | final-c5-base | {} |
| only base passes | final-c5-gepa | {'WRONG R strong': 20, 'MISS C': 7, 'WRONG R weak': 6, 'MISS T': 6, 'MISS R weak': 2} |
| only gepa passes | final-c5-base | {'MISS T': 9, 'MISS C': 7, 'WRONG R strong': 4, 'WRONG R weak': 2, 'no schema': 1, 'MISS R weak': 1} |
| only gepa passes | final-c5-gepa | {} |
