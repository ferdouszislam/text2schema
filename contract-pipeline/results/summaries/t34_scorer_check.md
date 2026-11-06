# T34 scorer check: table matching by name only vs by content

| run | schema | items | no_nn name | no_nn content | full name | full content |
|---|---|---|---|---|---|---|
| final-c2_f2 | loop | 381 | 0.396 | 0.349 | 0.136 | 0.150 |
| final-c2_f2 | compiled | 374 | 0.452 | 0.393 | 0.131 | 0.150 |
| final-c3 | loop | 381 | 0.787 | 0.785 | 0.722 | 0.722 |
| full-c1 | loop | 381 | 0.134 | 0.121 | 0.042 | 0.047 |
| full-c4 | loop | 388 | 0.451 | 0.348 | 0.101 | 0.129 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes are read from the table above or copied from other summary files.

Content matching checks gold rules that name matching drops with an unmatched table, so gold_pass_no_nn falls for generated schemas (C3 is stable): no_nn rewards leaving tables out. C4 falls most (0.451 to 0.348). Compiled stays above the loop (0.393 vs 0.349). Strict rises a little everywhere.
