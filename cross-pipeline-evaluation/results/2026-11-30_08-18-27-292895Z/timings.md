# Mean time per specification

| Pipeline | Model | Graph alias | Specifications | Total (s) | Local processing (s) | LLM response (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| <code>Base from Verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>Qwen First Proposal</code> | 370 | 10.35 | 0.42 | 9.93 |
| <code>Bernstein</code> | <code>qwen3.8-27b-q8_0</code> | <code>Qwen Bernstein</code> | 375 | 22.88 | 0.02 | 22.85 |
| <code>Contract</code> | <code>qwen3.8-27b-q8_0-contract</code> | <code>Qwen Contract</code> | 375 | 53.25 | 0.63 | 52.62 |
| <code>Verifier</code> | <code>qwen3.8-27b-q8_0</code> | <code>Qwen Verifier</code> | 375 | 75.66 | 2.08 | 73.58 |
| <code>Base from Verifier</code> | <code>qwen3.8-27b-q8_0-te</code> | <code>Qwen Thinking First Proposal</code> | 302 | 44.92 | 0.45 | 44.47 |
| <code>Verifier</code> | <code>qwen3.8-27b-q8_0-te</code> | <code>Qwen Thinking Verifier</code> | 375 | 616.31 | 1.03 | 615.28 |
| <code>Base from Verifier</code> | <code>openai-gpt-4o-mini</code> | <code>GPT-4o mini First Proposal</code> | 364 | 218.71 | 0.02 | 218.69 |
| <code>Verifier</code> | <code>openai-gpt-4o-mini</code> | <code>GPT-4o mini Verifier</code> | 375 | 897.08 | 0.07 | 897.01 |
