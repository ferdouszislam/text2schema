# Mean token consumption per specification

| Pipeline | Model | Graph alias | Specifications | Input tokens | Output tokens | Total tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| <code>One-shot</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b One-shot</code> | 375 | 302.69 | 289.34 | 592.03 |
| <code>One-shot + Bernstein</code> | <code>qwen3.8-27b-q8_0-from-verifier</code> | <code>27b One-shot + Bernstein</code> | 375 | 1,791.71 | 414.03 | 2,205.74 |
| <code>Verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b Verifier</code> | 375 | 25,861.88 | 842.92 | 26,704.81 |
| <code>Contract</code> | <code>qwen3.8-27b-q8_0-contract</code> | <code>27b Contract</code> | 375 | 631.69 | 986.26 | 1,617.94 |
| <code>Contract + NF</code> | <code>qwen3.8-27b-q8_0-contract-nf</code> | <code>27b Contract + NF</code> | 375 | 3,409.26 | 2,009.19 | 5,418.45 |
| <code>One-shot</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b One-shot</code> | 375 | 302.69 | 324.32 | 627.01 |
| <code>One-shot + Bernstein</code> | <code>qwen3.5-9b-q4_K_M-from-verifier</code> | <code>9b One-shot + Bernstein</code> | 375 | 1,686.69 | 362.49 | 2,049.18 |
| <code>Verifier</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b Verifier</code> | 375 | 30,946.16 | 1,343.43 | 32,289.58 |
| <code>Contract</code> | <code>qwen3.5-9b-q4_K_M-contract</code> | <code>9b Contract</code> | 375 | 631.69 | 1,309.65 | 1,941.33 |
| <code>Contract + NF</code> | <code>qwen3.5-9b-q4_K_M-contract-nf</code> | <code>9b Contract + NF</code> | 375 | 3,221.71 | 2,216.70 | 5,438.41 |
