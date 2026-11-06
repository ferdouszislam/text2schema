# T41 GEPA and few-shot stack (tune, compiled, 100 items)

| contracts | no_nn name | full name | no_nn content | full content | T28 score |
|---|---|---|---|---|---|
| gepa | 0.480 | 0.160 | 0.480 | 0.170 | 0.512 |
| gepa + event keys | 0.420 | 0.130 | 0.410 | 0.140 | 0.488 |
| (gepa: 2 failed) | | | | | |
| gepa + few-shot | 0.430 | 0.130 | 0.380 | 0.160 | 0.509 |
| gepa + few-shot + event keys | 0.450 | 0.160 | 0.380 | 0.180 | 0.523 |
| (gepa + few-shot: 6 failed) | | | | | |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes are read from the table above or copied from other summary files.

Tuning-split reference rows (same scoring): base 0.410 no_nn content, 0.150 strict content, T28 0.499; few-shot 0.420, 0.160, 0.530; few-shot + event keys 0.430, 0.170, 0.550. GEPA alone has the best no_nn (0.480). The event-key rule hurts GEPA (its prompt already asks for event keys) and few-shot hurts it too (more failed calls: 6). Tuning numbers are optimistic for GEPA (trained and selected on this split).
