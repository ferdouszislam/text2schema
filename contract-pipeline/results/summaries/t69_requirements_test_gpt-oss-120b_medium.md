# T69 requirement check vs audit verdicts (test; requirements-v2, locate-v1, repeat-v1, gpt-oss-120b, reasoning medium)

| audit \ requirement check | pass | fail |
|---|---|---|
| correct | 35 | 12 |
| model error | 4 | 9 |

Audited items 60: accuracy 0.73, kappa 0.36.
Strict passes 51: requirement pass 47.
All items with a schema 279: no answer 0; pass rate 0.749; entries per item 21.4; satisfied entries 0.982; mean grounding 0.916.
Failed entries by reason: {'not stored': 88, 'stored without a foreign key': 14, 'key limits a pair': 4}.

## Disagreements with the audit

- 67552f0a13602ec03b41a7ac audit correct: subscription: a key allows one row for each pair
- 67552f0a13602ec03b41a7b5 audit correct: One ProcessingRecord can have many RawMaterial, and one RawMaterial many ProcessingRecord. The same pair can occur more than once. [not stored]
- 67552f0a13602ec03b41a7bb audit correct: Each Purchase has one Restaurant. [not stored]; One Restaurant can have many Supplier, and one Supplier many Restaurant. The same pair can occur more than once. [not stored]; One Restaurant can have many Ingredient, and one Ingredient many Restaurant. The same pair can occur more than once. [not stored]
- 67552f0a13602ec03b41a7f4 audit correct: Each Report has one Property. [not stored]
- 67552f0a13602ec03b41a801 audit correct: Program has the field broadcast time. [not stored]
- 67552f0a13602ec03b41a85a audit correct: Each WeatherForecast has one WeatherType. [not stored]
- 67552f0a13602ec03b41a875 audit correct: One State can have many City, and one City many State. [not stored]
- 67552f0a13602ec03b41a8be audit correct: Membership has the field services. [not stored]; Membership has the field activities. [not stored]
- 67552f0a13602ec03b41a8f8 audit error: requirement pass
- 67552f0a13602ec03b41a961 audit error: requirement pass
- 67552f0b13602ec03b41aa40 audit correct: Administrator and Product are related. [not stored]
- 67552f0b13602ec03b41aa4b audit correct: Calibration has the field mechanical period. [not stored]; Calibration has the field equivalent pendulum length. [not stored]; Calibration has the field moment of inertia. [not stored]; Calibration has the field calibration coil sensitivity. [not stored]
- 67552f0b13602ec03b41aa5f audit error: requirement pass
- 67552f0b13602ec03b41aaa4 audit correct: Alert and VitalSignLog are related. [not stored]
- 67552f0b13602ec03b41aadb audit error: requirement pass
- 67552f0b13602ec03b41ab4d audit correct: Quality inspection model and Quality inspection are related. [not stored]

## Strict passes that fail the requirement check

- 67552f0a13602ec03b41a83b: Each Mine has one Personnel. [stored without a foreign key]
- 67552f0a13602ec03b41a980: Teaching: a key allows one row for each pair
- 67552f0b13602ec03b41aaa6: Each ProcurementList has one StockOutNotification. [not stored]
- 67552f0b13602ec03b41aaf9: Administrator and Publication are related. [not stored]
