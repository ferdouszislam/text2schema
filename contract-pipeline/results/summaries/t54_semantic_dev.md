# T54 semantic pass vs audit verdicts (dev)

| audit \ semantic | pass | fail |
|---|---|---|
| correct | 16 | 6 |
| model error | 0 | 8 |

Audited items 30; accuracy 0.80; kappa 0.59.
Strict passes 17; semantic pass 17.

## Disagreements

- 67552f0a13602ec03b41a877 audit correct: field: Seat.flag; field: Seat_Template_Layout.occasion
- 67552f0a13602ec03b41a8a6 audit correct: link: Company-User: gold 1
- 67552f0a13602ec03b41a91d audit correct: link: Meeting-Speaker: gold 1; link: Speaker-Workshop: gold 1; ref: MeetingSpeaker.meeting_name -> Meeting; ref: MeetingSpeaker.speaker_name -> Speaker; ref: WorkshopSpeaker.speaker_name -> Speaker; ref: WorkshopSpeaker.workshop_name -> Workshop
- 67552f0a13602ec03b41a93d audit correct: link: Purchase_from_Supplier-Staff: gold 1
- 67552f0a13602ec03b41a9fb audit correct: link: Article-User: gold 1; link: Book-User: gold 1
- 67552f0b13602ec03b41aa5a audit correct: link: System_Configuration-User: gold 1

## Strict passes that fail semantic

