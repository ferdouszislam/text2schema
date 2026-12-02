# Mean token consumption per specification

| Pipeline | Model | Graph alias | Specifications | Input tokens | Output tokens | Total tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| <code>One-shot</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b One-shot</code> | 375 | 302.69 | 289.34 | 592.03 |
| <code>One-shot + Bernstein</code> | <code>qwen3.8-27b-q8_0-from-verifier</code> | <code>27b One-shot + Bernstein</code> | 375 | 1,791.71 | 414.03 | 2,205.74 |
| <code>Verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b Verifier</code> | 375 | 25,861.88 | 842.92 | 26,704.81 |
| <code>One-shot</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b One-shot</code> | 375 | 302.69 | 324.32 | 627.01 |
| <code>One-shot + Bernstein</code> | <code>qwen3.5-9b-q4_K_M-from-verifier</code> | <code>9b One-shot + Bernstein</code> | 375 | 1,686.69 | 362.49 | 2,049.18 |
| <code>Verifier</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b Verifier</code> | 375 | 30,946.16 | 1,343.43 | 32,289.58 |
