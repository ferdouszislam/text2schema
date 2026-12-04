# Mean time per specification

| Pipeline | Model | Graph alias | Specifications | Total (s) | Local processing (s) | LLM response (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| <code>one-shot</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>qwen3.5-9b-one-shot</code> | 375 | 18.78 | 0.00 | 18.78 |
| <code>one-shot</code> | <code>qwen3.8-27b-q8_0</code> | <code>qwen3.8-27b-one-shot</code> | 375 | 20.35 | 0.00 | 20.35 |
| <code>one-shot</code> | <code>qwen3.5-35b-a3b-q8_0</code> | <code>qwen3.5-35b-one-shot</code> | 375 | 19.37 | 0.00 | 19.37 |
| <code>bernstein</code> | <code>qwen3.5-9b-q4_K_M-from-verifier</code> | <code>qwen3.5-9b-bernstein</code> | 375 | 25.04 | 0.20 | 24.84 |
| <code>bernstein</code> | <code>qwen3.8-27b-q8_0-from-verifier</code> | <code>qwen3.8-27b-bernstein</code> | 375 | 33.09 | 0.43 | 32.66 |
| <code>bernstein</code> | <code>qwen3.5-35b-a3b-q8_0-from-verifier</code> | <code>qwen3.5-35b-bernstein</code> | 375 | 28.70 | 0.37 | 28.33 |
| <code>verifier</code> | <code>qwen3.5-9b-q4_K_M</code> | <code>qwen3.5-9b-verifier</code> | 375 | 90.71 | 1.50 | 89.22 |
| <code>verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>qwen3.8-27b-verifier</code> | 375 | 75.66 | 2.08 | 73.58 |
| <code>verifier</code> | <code>qwen3.5-35b-a3b-q8_0</code> | <code>qwen3.5-35b-verifier</code> | 375 | 96.76 | 2.46 | 94.30 |
