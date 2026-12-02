# T69 requirement check vs audit verdicts (dev; requirements-v2, locate-v1, repeat-v1, gpt-oss-120b, reasoning medium)

| audit \ requirement check | pass | fail |
|---|---|---|
| correct | 19 | 3 |
| model error | 1 | 7 |

Audited items 30: accuracy 0.87, kappa 0.68.
Strict passes 17: requirement pass 15.
All items with a schema 98: no answer 1; pass rate 0.711; entries per item 21.3; satisfied entries 0.980; mean grounding 0.926.
Failed entries by reason: {'not stored': 34, 'stored without a foreign key': 5, 'key limits a pair': 3}.

## Disagreements with the audit

- 67552f0a13602ec03b41a877 audit correct: Seat has the field status. [not stored]
- 67552f0a13602ec03b41a91d audit correct: One Meeting can have many Speaker, and one Speaker many Meeting. [stored without a foreign key]; One Workshop can have many Speaker, and one Speaker many Workshop. [stored without a foreign key]
- 67552f0a13602ec03b41a953 audit error: requirement pass
- 67552f0a13602ec03b41a9fb audit correct: One User can have many Book, and one Book many User. The same pair can occur more than once. [not stored]; One User can have many Article, and one Article many User. The same pair can occur more than once. [not stored]; User and VideoInterview are related. [not stored]

## Strict passes that fail the requirement check

- 67552f0a13602ec03b41a7ad: One MaintenanceRecord can have many IrrigationSystem, and one IrrigationSystem many MaintenanceRecord. [not stored]
- 67552f0b13602ec03b41aaee: CreditCardApplication has the field card type. [not stored]; Each CreditCardApplication has one Customer. [not stored]; Each CreditCard has one CreditCardApplication. [not stored]
