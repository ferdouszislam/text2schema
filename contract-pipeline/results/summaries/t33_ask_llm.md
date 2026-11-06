# T33 LLM answers to counterexample questions (gold as reference)

Items: 40; questions: 337; gold says forbidden: 297

| prompt | accuracy | FORBIDDEN answers | forbidden recall | forbidden precision |
|---|---|---|---|---|
| v1 | 0.404 | 116 | 0.357 | 0.914 |
| v2 | 0.893 | 323 | 0.983 | 0.904 |

| contract | gold pass no_nn (compiled) |
|---|---|
| sample0 | 0.375 |
| oracle | 0.500 |
| v1 | 0.100 |
| v2 | 0.350 |
