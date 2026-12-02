# T78: examples as tests, final-c5-gepa, 30 audited tuning items

Items 30, with examples 30; examples 291, valid 291.

- accept: 144 valid; the design passes 141, fails 3.
- reject: 147 valid; the design passes 137, fails 10.
- Without the added rows the design fails 14 accept examples.

Audit, the 5 items with a label for each example:
- accept: right 20 of 25, wrong 5, not sure 0.
- reject: right 23 of 24, wrong 1, not sure 0.

Audit, the 13 examples that the design fails (all items):
- accept: 2 right (a fault of the design), 0 wrong (a false alarm), 1 not sure.
- reject: 6 right (a fault of the design), 1 wrong (a false alarm), 3 not sure.

Wrong examples that the design fails, by cause:
- the design has no product table, so no product can be missing: 1
