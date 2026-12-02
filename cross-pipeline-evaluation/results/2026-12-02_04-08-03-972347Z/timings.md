# Mean time per specification

| Pipeline | Model | Graph alias | Specifications | Total (s) | Local processing (s) | LLM response (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| <code>One-shot</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b One-shot</code> | 375 | 20.35 | 0.00 | 20.35 |
| <code>One-shot + Bernstein</code> | <code>qwen3.8-27b-q8_0-from-verifier</code> | <code>27b One-shot + Bernstein</code> | 375 | 33.09 | 0.43 | 32.66 |
| <code>Verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>27b Verifier</code> | 375 | 75.66 | 2.08 | 73.58 |
| <code>One-shot</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b One-shot</code> | 375 | 18.78 | 0.00 | 18.78 |
| <code>One-shot + Bernstein</code> | <code>qwen3.5-9b-q4_K_M-from-verifier</code> | <code>9b One-shot + Bernstein</code> | 375 | 25.04 | 0.20 | 24.84 |
| <code>Verifier</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>9b Verifier</code> | 375 | 90.71 | 1.50 | 89.22 |
