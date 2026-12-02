# Mean token consumption per specification

| Pipeline | Model | Graph alias | Specifications | Input tokens | Output tokens | Total tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| <code>One-shot</code> | <code>qwen3.8-27b-q8_0-fir</code> | <code>27b One-shot (Fir)</code> | 375 | 302.69 | 293.93 | 596.62 |
| <code>One-shot + Bernstein</code> | <code>qwen3.8-27b-q8_0-fir</code> | <code>27b One-shot + Bernstein (Fir)</code> | 375 | 1,795.50 | 418.53 | 2,214.02 |
| <code>Verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b Verifier</code> | 375 | 25,861.88 | 842.92 | 26,704.81 |
| <code>One-shot</code> | <code>qwen3.5-9b-q4_K_M-fir</code> | <code>9b One-shot (Fir)</code> | 375 | 302.69 | 330.92 | 633.61 |
| <code>One-shot + Bernstein</code> | <code>qwen3.5-9b-q4_K_M-from-verifier</code> | <code>9b One-shot + Bernstein</code> | 375 | 1,686.69 | 362.49 | 2,049.18 |
| <code>Verifier</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b Verifier</code> | 375 | 30,946.16 | 1,343.43 | 32,289.58 |
