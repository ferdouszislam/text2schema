# Autoresearch summary: tuning split, 100 items (seed 664)

Metric: gold pass rate without NotNull, a schema that SQLite cannot build fails. Baseline C2-F2: 0.38.
Seven tries, one change each, all behind settings that are off by default. None kept.

| try | change | pass | gains/losses vs base | p (McNemar) |
|---|---|---|---|---|
| 1 | SQLite build feedback (check_ddl) | 0.38 | 0/0 | 1.0 |
| 2 | DDL fix hints for too-weak (hints) | 0.37 | 1/2 | 1.0 |
| 3 | staged extraction with quotes | 0.38 | 8/8 | 1.0 |
| 4 | staged + 5-sample vote | 0.38 | 7/7 | 1.0 |
| 5 | dispute channel | 0.28 | 2/12 | 0.013 |
| 6 | skip too-strong NOT NULL | 0.37 | 0/1 | 1.0 |
| 7 | 8 revision rounds | 0.38 | 0/0 | 1.0 |

Stopped after 7 of 8 tries: no keep to stack and no untried idea with a clear mechanism.
Readings: extraction changes swap items without a net gain (P/R 0.31/0.67 to 0.33/0.63); the
dispute channel lets the model justify extra restrictions with real quotes; a review of 50
failing items (judge pre-labels, unconfirmed) puts 61 of 108 disagreements as acceptable
alternative designs. With 100 items, only effects of about 10 points or more are detectable.
The held-out 281 items were not used.
