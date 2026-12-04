# Cross-pipeline evaluation

Compare saved pipeline runs against the [cleaned RSchema dataset](../dataset/RSchema/preprocessing/results/cleaned.jsonl).
From the repository root, use the [project's Python environment](../README.md).
Build the [baseline from saved verifier results](../base-from-verifier-pipeline/README.md)
before running this comparison.

```bash
python3 base-from-verifier-pipeline/run.py
.venv/bin/python cross-pipeline-evaluation/evaluate.py \
  --run base-from-verifier-pipeline/results/qwen3.8-27b-q8_0 'Qwen First Proposal' 'Base from Verifier' \
  --run bernstein-pipeline/results/qwen3.8-27b-q8_0 'Qwen Bernstein' 'Bernstein' \
  --run contract-pipeline/results/qwen3.8-27b-q8_0-contract 'Qwen Contract' 'Contract' \
  --run verifier-pipeline/results/qwen3.8-27b-q8_0 'Qwen Verifier' 'Verifier' \
  --run base-from-verifier-pipeline/results/qwen3.8-27b-q8_0-te 'Qwen Thinking First Proposal' 'Base from Verifier' \
  --run verifier-pipeline/results/qwen3.8-27b-q8_0-te 'Qwen Thinking Verifier' 'Verifier' \
  --run base-from-verifier-pipeline/results/openai-gpt-4o-mini 'GPT-4o mini First Proposal' 'Base from Verifier' \
  --run verifier-pipeline/results/openai-gpt-4o-mini 'GPT-4o mini Verifier' 'Verifier' \
  --run base-pipeline/results/qwen3.5-35b-a3b-q8_0 '35b One-shot' 'One-shot' \
  --run base-from-verifier-pipeline/results/qwen3.5-35b-a3b-q8_0 '35b First Proposal' 'Base from Verifier' \
  --run bernstein-pipeline/results/qwen3.5-35b-a3b-q8_0-from-verifier '35b One-shot + Bernstein' 'One-shot + Bernstein' \
  --run verifier-pipeline/results/qwen3.5-35b-a3b-q8_0 '35b Verifier' 'Verifier'
```

Repeat `--run FOLDER ALIAS PIPELINE` for each model result folder. `FOLDER`
can be an absolute path or a path relative to your working directory. Its last
component is the model name in the reports. Use a distinct `ALIAS` for each
run so the bars are identifiable in the chart legends. Reuse a `PIPELINE`
name for runs from the same pipeline. The reports follow the command-line order.

Each folder must contain a `results.csv` with the
[verifier pipeline event format](../verifier-pipeline/README.md).
If `extraction_results.csv` is also present, the evaluator uses its extraction
token counts where the main CSV has blanks. Each run is averaged over the
specifications in its own CSV. The Markdown reports show the sample size.

By default, similarity matching follows `EVALUATION_ENABLE_SIMILARITY` in the
project environment. Pass `--similarity` to enable it or `--no-similarity` for
an exact-only run. Similarity uses `EVALUATION_SIMILARITY_MODEL` and
`EVALUATION_OPENAI_API_KEY`. Both evaluation scripts read and write the SQLite
cache at `verifier-pipeline-evaluation/.cache/similarity.sqlite3`.
With similarity disabled, the matching charts show only `Exact match`.

Each evaluation writes a UTC timestamp directory under `cross-pipeline-evaluation/results/`.
Use `--output-root DIRECTORY` to change its parent.

| File | Contents |
| --- | --- |
| `table_matching.png` | Mean percentage of target tables matched per specification |
| `column_matching.png` | Mean percentage of all target columns matched per specification, with comparisons scoped to paired tables |
| `timings.md` | Mean total, local processing, and LLM response seconds per specification |
| `token_consumption.md` | Mean input, output, and total tokens per specification |
| `evaluation_metrics.json` | Values used to render both charts and both Markdown reports, with run summaries in command-line order and the similarity setting |

See [how the cross-pipeline metrics are calculated](EVALUATION-EXPLAINED.md)
for the matching formulas, resource measurements, and treatment of missing data.
