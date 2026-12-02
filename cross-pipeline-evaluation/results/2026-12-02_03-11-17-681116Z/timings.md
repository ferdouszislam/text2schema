# Mean time per specification

| Pipeline | Model | Graph alias | Specifications | Total (s) | Local processing (s) | LLM response (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| <code>One-shot</code> | <code>qwen3.8-27b-q8_0-fir</code> | <code>27b One-shot (Fir)</code> | 375 | 14.67 | 0.00 | 14.67 |
| <code>One-shot + Bernstein</code> | <code>qwen3.8-27b-q8_0-fir</code> | <code>27b One-shot + Bernstein (Fir)</code> | 375 | 22.42 | 0.31 | 22.11 |
| <code>Verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b Verifier</code> | 375 | 75.66 | 2.08 | 73.58 |
| <code>One-shot</code> | <code>qwen3.5-9b-q4_K_M-fir</code> | <code>9b One-shot (Fir)</code> | 375 | 9.58 | 0.00 | 9.58 |
| <code>One-shot + Bernstein</code> | <code>qwen3.5-9b-q4_K_M-from-verifier</code> | <code>9b One-shot + Bernstein</code> | 375 | 25.04 | 0.20 | 24.84 |
| <code>Verifier</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b Verifier</code> | 375 | 90.71 | 1.50 | 89.22 |
