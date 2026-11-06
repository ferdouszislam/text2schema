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

Union rules by type (NotNull left out); wrong = not implied by gold:

| rule type | rules | wrong | share wrong |
|---|---|---|---|
| FD | 85 | 8 | 9.4% |
| Inclusion | 1375 | 68 | 4.9% |
| UNIQUE key | 176 | 141 | 80.1% |
| primary key | 1646 | 120 | 7.3% |
