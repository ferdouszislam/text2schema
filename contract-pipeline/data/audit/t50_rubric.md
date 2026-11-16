# T50 audit rubric

Judge: Claude (the experiment agent), 2026-11-06. One judge, no second rater.
Input: the pack from `scripts/t50_audit_pack.py` (30 strict failures of final-c5-gepa,
tuning split). The judge reads the requirements text, the gold schema, and the generated
schema, and gives each error unit exactly one label. The text is the authority, not gold.

## Labels

| Label | Meaning | Who is at fault |
|---|---|---|
| MISS | The text states or clearly implies the gold table, column, or rule, and the generated schema has nothing equivalent. | model |
| WRONG | The generated rule contradicts the text, or omits a rule that the text forces, and gold is right. | model |
| CONV | The text allows both designs. Gold made one design choice and the generated schema made another valid one. Examples: an order line table vs product and quantity in the order; a surrogate ID vs a natural key; time in an event key or not; one contact column vs separate phone and email; a lookup table vs a text column. | nobody |
| SCORER | The generated schema has an equivalent, but the matcher did not pair it, or the rule error comes only from a bad or dropped match. | metric |
| GOLD | The gold element is not supported by the text: an invented table or column, or a rule that the text contradicts. | gold |

## Decision order

Apply the first label that fits:
1. SCORER if an equivalent exists in the generated schema in the matching table under another
   name (a matcher miss), or the rule error follows only from a bad or dropped match. A column
   that the generated schema puts in another table, or tables it merges or splits, is not
   SCORER: go to step 3.
2. GOLD if nothing in the text supports the gold element.
3. CONV if the text supports the gold element but does not force it over the generated design.
4. MISS for a missing table or column the text names; WRONG for a rule.

A missing ID column counts as CONV when the generated table uses another valid key, and as MISS
when the generated table has no key for the entity. A unit for a gold table counts as one unit.

## Item verdict (derived, not labelled)

- correct by the rubric: no MISS and no WRONG unit
- one model error: exactly one MISS or WRONG unit
- model errors: two or more MISS or WRONG units

## Decision rules (added 2026-11-06 after the T52 judge check; they make the T50 labels explicit)

- R1 A natural key on an entity (a name, code, or barcode) instead of a surrogate ID is CONV,
  also when the text does not state that the value is unique.
- R2 A key on an event or relationship table that allows only one row per pair of entities is
  WRONG when the text does not state that limit (for example one comment per user per post).
- R3 A reference to another entity kept as a plain column with no foreign key (for example an
  order that stores the member username) is MISS for the column unit and WRONG for the rule
  unit, when the text names the link.
- R4 When a record clearly involves an entity that the text lists (a consultation and a doctor,
  a treatment and a patient), and the generated schema leaves that entity linked to nothing,
  the missing link is MISS.
- R5 A field that the name of the record requires (the time of a schedule) is MISS. Other
  details that the text does not name are GOLD.
