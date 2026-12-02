# T51 scorer v2 against the audit labels (t50_labels.jsonl)

| label | units | still an error under v2 | removed |
|---|---|---|---|
| CONV | 50 | 47 | 3 |
| GOLD | 18 | 18 | 0 |
| MISS | 5 | 5 | 0 |
| SCORER | 65 | 39 | 26 |
| WRONG | 3 | 3 | 0 |

Units that only v2 finds: 8

- 67552f0b13602ec03b41aa3d: C Observation_record.Record_ID
- 67552f0b13602ec03b41aa3d: R gold rule not enforced: PK mission(probe_id,target_body_id)
- 67552f0b13602ec03b41aab6: R gold rule not enforced: FK OrderItem(book_id) -> Book(isbn)
- 67552f0b13602ec03b41aa5a: R gold rule not enforced: PK DocumentOperation(operator_id,document_id)
- 67552f0b13602ec03b41aa5a: R rule gold forbids: PK DocumentOperation(document_id,operator_id,operation_time)
- 67552f0a13602ec03b41a7ba: R rule gold forbids: FK order_dish(dish_name) -> dish(dish_name)
- 67552f0a13602ec03b41a9bc: R rule gold forbids: FK Drug_List(drug_barcode) -> Drug(barcode)
- 67552f0a13602ec03b41a9fb: R gold rule not enforced: PK User_Recommendation(content_id,user_id)

## Strict under v1 and v2

| run | split | items | v1 | v2 | v2 only | v1 only | p |
|---|---|---|---|---|---|---|---|
| final-c5-gepa | tune | 100 | 0.170 | 0.210 | 4 | 0 | 0.1250 |
| final-c5-gepa | held-out | 281 | 0.178 | 0.181 | 1 | 0 | 1.0000 |
