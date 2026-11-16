# T54 semantic pass vs audit verdicts (test)

| audit \ semantic | pass | fail |
|---|---|---|
| correct | 28 | 19 |
| model error | 3 | 10 |

Audited items 60; accuracy 0.63; kappa 0.25.
Strict passes 51; semantic pass 49.

## Disagreements

- 67552f0a13602ec03b41a7b5 audit correct: entity: Raw_material; entity: Product
- 67552f0a13602ec03b41a7f4 audit correct: link: Analysis_Report_Table-Property_Table: gold 1
- 67552f0a13602ec03b41a801 audit correct: field: Host_Program_Assignment.Time_Slot; limit: ProgramHost(program_id,host_id)
- 67552f0a13602ec03b41a803 audit correct: entity: Director; entity: Producer
- 67552f0a13602ec03b41a817 audit correct: field: Land_Usage_Status.Record_Personnel
- 67552f0a13602ec03b41a83a audit correct: field: Employee_Monthly_Assessment_Statistics.Month
- 67552f0a13602ec03b41a847 audit correct: link: Claim_Record-Payment_Record: gold 1
- 67552f0a13602ec03b41a849 audit correct: link: Credit_Card-Repayment: gold 1
- 67552f0a13602ec03b41a85a audit correct: entity: Weather_Description
- 67552f0a13602ec03b41a8be audit correct: link: General_User_Information-Team_Information: gold 2
- 67552f0a13602ec03b41a8e7 audit correct: ref: Player.player_id -> Player; ref: Match.match_id -> Match
- 67552f0a13602ec03b41a8fa audit error: semantic pass
- 67552f0a13602ec03b41a918 audit correct: limit: User_Indicator_Association(user_id,indicator_id)
- 67552f0a13602ec03b41a95a audit correct: link: Death_Record-Inspector: gold 2
- 67552f0a13602ec03b41a961 audit error: semantic pass
- 67552f0a13602ec03b41a962 audit correct: link: Customer-Invoice: gold 2; link: Invoice-Terms: gold 2
- 67552f0a13602ec03b41a9ae audit correct: ref: procurement_order.order_id -> sales_order
- 67552f0a13602ec03b41a9c9 audit correct: link: Employee-Warehouse: gold 2; link: Part-Supplier: gold 1
- 67552f0b13602ec03b41aa4b audit correct: link: Seismometer_Calibration_Information-User: gold 1
- 67552f0b13602ec03b41aacb audit correct: link: Directory-File: gold 1
- 67552f0b13602ec03b41aadb audit error: semantic pass
- 67552f0b13602ec03b41ab4d audit correct: link: Quality_Alert-Quality_Inspection: gold 1

## Strict passes that fail semantic

- 67552f0a13602ec03b41a8c3: target: sales_records.salesperson_id -> salespeople
- 67552f0a13602ec03b41a9de: target: tasks.task_status_id -> task_statuses
