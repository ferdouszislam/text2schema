| Model | Rule | Specs | Pass all four | Three checks | 2NF | 3NF | Lossless join | Dep. preservation | Errors | Columns matched |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen3.5-9b-q4_K_M | keep | 337 | 4 | 93 | 106 | 103 | 15 | 282 | 0 | 3402/5612 (60.6%) |
| qwen3.5-9b-q4_K_M | drop | 337 | 59 | 191 | 227 | 221 | 81 | 275 | 7 | 3402/5612 (60.6%) |
| qwen3.8-27b-q8_0 | keep | 370 | 6 | 106 | 116 | 114 | 20 | 332 | 0 | 3771/6386 (59.1%) |
| qwen3.8-27b-q8_0 | drop | 370 | 91 | 240 | 266 | 260 | 111 | 327 | 5 | 3771/6386 (59.1%) |
| qwen3.5-35b-a3b-q8_0 | keep | 349 | 7 | 91 | 107 | 104 | 18 | 286 | 0 | 3685/5872 (62.8%) |
| qwen3.5-35b-a3b-q8_0 | drop | 349 | 73 | 203 | 252 | 246 | 100 | 283 | 3 | 3685/5872 (62.8%) |

| Pipeline | Model | Specs | Pass all four | Three checks |
|---|---|---:|---:|---:|
| Verifier | qwen3.5-9b-q4_K_M | 337 | 91 | 202 |
| Bernstein | qwen3.5-9b-q4_K_M | 337 | 337 | 337 |
| Contract | qwen3.5-9b-q4_K_M | 375 | 120 | 270 |
| Verifier | qwen3.8-27b-q8_0 | 370 | 119 | 326 |
| Bernstein | qwen3.8-27b-q8_0 | 370 | 370 | 370 |
| Contract | qwen3.8-27b-q8_0 | 375 | 176 | 341 |
| Verifier | qwen3.5-35b-a3b-q8_0 | 349 | 130 | 265 |
| Bernstein | qwen3.5-35b-a3b-q8_0 | 349 | 349 | 349 |
