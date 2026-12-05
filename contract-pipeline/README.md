# Contract pipeline

Supplementary code; the report does not describe this pipeline. One LLM call writes a **contract**: tables with typed columns, keys, foreign keys,
NOT NULL columns, and the FDs that no key implies. Plain Python compiles the contract to SQLite
`CREATE TABLE` statements, so no LLM writes SQL. Z3 checks that the SQL states exactly the
contract. With feedback, the Z3 verifier of `../verifier/` (copied in `third_party/`) tests the
contract's tables up to three times and sends violations back to the model.

## Code

| Path | What it does |
|---|---|
| `src/t2s/extract.py` | The contract call (`contract_call`), prompt `prompts/contract_gepa.txt` |
| `src/t2s/compile.py`, `src/t2s/ddl.py` | Compile the contract to SQLite DDL |
| `src/t2s/verify/encode.py`, `check.py` | Z3 translation check: the SQL against the contract, on tables of 3 rows |
| `src/t2s/nf_loop.py`, `nfverify.py` | Feedback loop with the normal-form verifier; FD extraction prompt `prompts/fd_extract_teammate.txt` |
| `scripts/t104_latency.py` | Runs contract and contract with feedback on the 375 cleaned items, one at a time |
| `scripts/t109_collect.py` | `build` turns those records into `results/<model>-contract` and `-contract-nf` in the format of `../verifier-pipeline` |
| `scripts/t109_fir.slurm` | The Slurm job we used (16 chunks, one H100 each) |
| `docs/PIPELINE.md` | One item followed through every step |

The other `scripts/t*.py` files are helper modules that these two scripts import.

## Run

Needs [uv](https://docs.astral.sh/uv/), Python 3.11 or later, and an Ollama server with the model.

```bash
cd contract-pipeline
uv sync
uv run pytest                 # 175 unit tests, no LLM calls, about 15 s
uv run t2s prepare            # downloads RSchema from github.com/hnuGraph/LLM4DBdesign into data/
export ALEPH_BASE_URL=http://127.0.0.1:11434/v1 ALEPH_API_KEY=unused
T104_MODEL=qwen3.8:27b-q8_0 T104_TAG=_t109_qwen3-8-27b-q8_0 T104_PIPES=ours PYTHONPATH=scripts:src \
  uv run --with tqdm python scripts/t104_latency.py run
PYTHONPATH=scripts:src uv run --with tqdm --with z3-solver==4.15.4 python scripts/t109_collect.py build contract contract-nf 27b
```

Split a run into chunks with `T104_SHARE=16 T104_PART=k` (k = 0 to 15).

## Results (375 cleaned items)

Scored with the evaluator of `../verifier-pipeline-evaluation/` (exact name match). Regenerate from
the repository root with `python verifier-pipeline-evaluation/contract_summary.py`.

| Run | Table match (%) | Column match (%) | Pass all four checks | Tokens | Seconds |
|---|---:|---:|---:|---:|---:|
| Qwen-3.5 9B, contract | 33.61 | 26.93 | 111 / 375 | 1,941 | 19.3 |
| Qwen-3.5 9B, contract with feedback | 33.61 | 26.95 | 120 / 375 | 5,438 | 34.8 |
| Qwen-3.8 27B, contract | 54.87 | 43.64 | 152 / 375 | 1,618 | 23.5 |
| Qwen-3.8 27B, contract with feedback | 54.87 | 43.63 | 176 / 375 | 5,418 | 50.1 |
