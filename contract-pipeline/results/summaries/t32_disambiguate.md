# T32 counterexample questions with a gold oracle (compiled contracts)

Items: 363 (vote-5 runs, tune and held-out).

| strategy | questions per item | gold pass no_nn | gold pass full |
|---|---|---|---|
| sample0 | 0 | 0.410 | 0.132 |
| majority | 0 | 0.397 | 0.129 |
| no_unique | 0 | 0.457 | 0.143 |
| ask_unique | 0.5 | 0.460 | 0.143 |
| disputed | 0.5 | 0.433 | 0.140 |
| all | 9.0 | 0.567 | 0.157 |

## Notes (hand-written by the developer, not produced by the script)

Numbers in these notes come from one-off commands run in the session, not from the script above; they are not yet reproducible from the repository.

Rule types (union rules, 363 items; wrong = not implied by gold): primary keys 120 of 1646 (7%), inclusions 68 of 1375 (5%), FDs 8 of 85 (9%), non-primary UNIQUE keys 141 of 176 (80%). The UNIQUE finding used held-out items too, so no_unique is a description of the reference convention, not a tuned method.
