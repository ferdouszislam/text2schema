# T70 hand audit of the requirement-check judge (12 tuning items, 228 checklist entries)

- entry: OK 217 (0.95), OVER 11 (0.05)
- loc: OK 225 (0.99), MISSED 3 (0.01)
- check: OK 227 (1.00), BAD 1 (0.00)
- relation entries with a number that the text does not state: 1
- requirements of the text that the checklist does not have: 5 (checklist recall 0.98)
- item verdict: metric and auditor agree on 9 of 12; auditor correct 9, metric pass 8

## Item notes

- 67552f0a13602ec03b41a80c#item auditor correct, metric pass: all entries right; link tables for authors and editors are a valid design
- 67552f0a13602ec03b41a8ad#item auditor correct, metric pass: all entries right
- 67552f0b13602ec03b41aab9#item auditor correct, metric fail: false fail: one table with owner columns stores all that the text names; entry #7 over-reaches
- 67552f0a13602ec03b41a95e#item auditor correct, metric pass: all entries right but the number in #11
- 67552f0a13602ec03b41a953#item auditor error, metric pass: false pass: the checklist has no entry for the operation permissions of a role (the T50 audit error) and none for the operation log
- 67552f0a13602ec03b41a814#item auditor correct, metric fail: false fail: entry #21 over-reaches; the checklist also splits one record into two things
- 67552f0a13602ec03b41a8d1#item auditor correct, metric pass: two channel fields not listed; the schema has them
- 67552f0a13602ec03b41a7f9#item auditor error, metric fail: true fail: the level indicators that the text names are not stored
- 67552f0a13602ec03b41a823#item auditor correct, metric pass: all entries right
- 67552f0b13602ec03b41aaa7#item auditor error, metric fail: true fail: the order keeps a username with no foreign key to member (rule R3); the quotes of #24 to #26 are not in the text
- 67552f0a13602ec03b41aa04#item auditor correct, metric pass: all entries right
- 67552f0a13602ec03b41a86f#item auditor correct, metric pass: all entries right
