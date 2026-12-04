# One-shot + Bernstein baseline

This baseline replaces the LLM's schema with Bernstein's 3NF synthesis (Bernstein, 1976) of
the attributes, SQL types and functional dependencies that the extraction call listed. It
makes no LLM call: it reads a saved verifier run. Run this command from the repository root.

```bash
python3 bernstein-pipeline/run.py qwen3.5-35b-a3b-q8_0
```

The script reads `verifier-pipeline/results/<model>/results.csv` and writes
`bernstein-pipeline/results/<model>-from-verifier/`. With no model, it builds every run folder.

For each specification:

1. The run is cut at its first schema proposal.
2. [bernstein.py](bernstein.py) synthesizes relations from the extraction row: a minimal cover
   of the FDs, one relation per left side (its primary key), a relation that holds a key of
   all attributes when no relation does, and no relation contained in another. A relation that
   holds the key of another relation gets a foreign key to it. FDs that name an attribute the
   extraction did not list are left out.
3. A relation takes the name of the first proposal's table with the same primary key, else
   `R<n>_<key>`. Column types become SQLite types (INTEGER, REAL or TEXT).
4. The verifier checks the relations with the extracted FDs. Bernstein's relations pass by
   construction, so `status` is `verified`; it is `error` when the extraction gave no usable
   attributes.

The output keeps the verifier run's columns. `relational_schema`, `create_queries` and
`verification` hold the synthesized schema, its CREATE TABLE statements and the verifier's
report.

| Folder | Source | Verified | Error |
| --- | --- | --- | --- |
| `qwen3.8-27b-q8_0-from-verifier` | `verifier-pipeline/results/qwen3.8-27b-q8_0` | 370 | 5 |
| `qwen3.5-9b-q4_K_M-from-verifier` | `verifier-pipeline/results/qwen3.5-9b-q4_K_M` | 337 | 38 |
| `qwen3.5-35b-a3b-q8_0-from-verifier` | `verifier-pipeline/results/qwen3.5-35b-a3b-q8_0` | 349 | 26 |
| `qwen3.8-27b-q8_0` | a separate Fir run of the pipeline with one proposal | 370 | 5 |

The `-from-verifier` folders are rebuilt exactly by `run.py` (same schemas, statements and
reports; only the timing columns differ). The code is ported from
[text2schema](https://github.com/thromel/text2schema) (`src/t2s/baselines/bernstein.py`).

See the [cross-pipeline evaluation guide](../cross-pipeline-evaluation/README.md) to score the
results.
