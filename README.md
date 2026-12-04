# Does Formal Verification Guide LLM Schema Generation? (CMPUT 664 artifact)

Ferdous Zeaul Islam and Tanzim Hossain Romel, University of Alberta, Fall 2026.

This repository is the software artifact for the report in [`report/report.pdf`](report/report.pdf).
It holds the code for every approach in the report, the Z3 verifier, the cleaned dataset, the saved
LLM runs that the report's numbers come from, and the scripts that rebuild those numbers.

There are two ways to use it:

- **Tier 1, rebuild the report's tables from the saved runs.** No LLM, GPU or API key is needed.
  It takes about 40 seconds on a laptop. Use this tier to check the report.
- **Tier 2, run the LLM pipelines again.** You need Ollama and a GPU. Runs take hours.

## Contents and how they relate to the report

| Folder | What it holds | Report |
|---|---|---|
| `verifier/` | Z3 verifier: closure, 2NF, 3NF, lossless join, dependency preservation | §2.3 |
| `verifier-pipeline/` | Verifier pipeline (extract FDs, propose, Z3 feedback, up to 10 attempts), with saved runs | §2.2, Tables 1–2 |
| `base-pipeline/` | One-shot baseline (one LLM call writes the SQL), with saved runs | §3 (i) |
| `base-from-verifier-pipeline/` | First proposal of each verifier run, before feedback | §3, first vs final |
| `bernstein-pipeline/` | Bernstein 3NF synthesis from the extracted FDs, with saved runs | §3 (iii) |
| `contract-pipeline/` | Contract pipeline: contract language, compiler to SQLite, Z3 translation check, feedback loop (`src/t2s/`), saved runs in `results/` | §2.4, Table 3 |
| `create_query_generator/` | Turns relations and attribute types into SQLite `CREATE TABLE` | §2.2 |
| `verifier-pipeline-evaluation/`, `cross-pipeline-evaluation/` | Evaluators: exact table and column match, tokens, time, pass counts | §3, Tables 3–5 |
| `dataset/RSchema/` | RSchema analysis and preprocessing; `preprocessing/results/cleaned.jsonl` (375 specifications) | §2.1, Fig. 1 |
| `scripts/reproduce.sh`, `Dockerfile` | Tier 1 in one command | all tables |
| `report/` | LaTeX source and PDF of the report | |

## Prerequisites

- A Unix or Linux machine with Python 3.11 or later.
- Python 3.11 or later. Tier 1 needs only `requirements.txt`: `z3-solver==4.15.4.0`
  (Z3 4.15.4), `matplotlib==3.11.2`, `python-dotenv==1.2.4`, `litellm==1.110.1`, `openai==3.56.0`.
- Or Docker, in place of a local Python.
- Tier 2 also needs [Ollama](https://ollama.com) 0.40 or later, the models below, and
  [uv](https://docs.astral.sh/uv/) for the contract pipeline.

## Tier 1: rebuild the report's tables (no LLM)

With Python:

```bash
git clone https://github.com/ferdouszislam/text2schema.git && cd text2schema
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
PY=python bash scripts/reproduce.sh
```

With Docker:

```bash
docker build -t text2schema-artifact .
docker run --rm -v "$PWD/reproduced:/artifact/reproduced" text2schema-artifact
```

Expected output (about 40 seconds, any CPU, under 1 GB of memory):

| Output | Report |
|---|---|
| `verifier-pipeline-evaluation/results/<timestamp>/` (charts, `required_iterations`, criteria failures) | Tables 1–2, Fig. 3 |
| `reproduced/cross-pipeline/<timestamp>/evaluation_metrics.json`, `table_matching.png`, `column_matching.png`, `token_consumption.md`, `timings.md` | Tables 3 and 5 |
| `reproduced/first_vs_final.md` | §3, first proposal against final schema (27B: 55.52 → 54.47 tables) |
| `reproduced/contract_summary.md` | §2.4 and §3, contract pass counts (27B: 152 without feedback, 176 with), match (54.87 / 43.64), tokens and time |
| `reproduced/reference_check.md` | Reference schemas under the model's FDs |

The scripts score with exact name matching only. The optional LLM similarity judge
(`--similarity`) needs an OpenAI key and is not used in the report.

## Tier 2: run the pipelines again (LLM, GPU)

All runs use local Ollama models with thinking off, one specification at a time:
`qwen3.5:9b-q4_K_M` (6.6 GB), `qwen3.8:27b-q8_0` (29 GB) and `qwen3.5:35b-a3b-q8_0` (38 GB).
The report's runs used one NVIDIA H100 (80 GB) per chunk of 23 or 24 specifications,
on the Digital Research Alliance of Canada clusters (Fir, Killarney).

```bash
ollama pull qwen3.8:27b-q8_0
ollama serve &
cp .env.example .env   # set the dataset path and model settings described in verifier-pipeline/README.md
python run_pipeline.py --pipeline base     --backend ollama --model qwen3.8:27b-q8_0 --api-base http://127.0.0.1:11434 --api-key ""
python run_pipeline.py --pipeline verifier --backend ollama --model qwen3.8:27b-q8_0 --api-base http://127.0.0.1:11434 --api-key "" --max-iterations 10
python base-from-verifier-pipeline/run.py
python bernstein-pipeline/run.py qwen3.8-27b-q8_0
```

Contract pipeline: see [`contract-pipeline/README.md`](contract-pipeline/README.md) for the
commands (uv, unit tests, dataset download, run and collect).

`--start-index` and `--end-index` (verifier and base) and `T104_SHARE`/`T104_PART` (contract) split
a run into chunks. `fir_slurm_shared.sh` and `contract-pipeline/scripts/t109_fir.slurm` are the
Slurm jobs we used. Mean time per specification on one H100 at 27B, from the saved runs
(`timings.md` of Tier 1): one-shot 20 s, verifier pipeline 76 s, Bernstein 33 s, contract 24 s,
contract with feedback 50 s. All 375 specifications on one GPU therefore take about 2 h (one-shot),
8 h (verifier pipeline), 2.5 h (contract) and 5 h (contract with feedback). The 9B and 35B models
take 19 to 97 s per specification. Splitting into 16 chunks on 16 GPUs cuts each run below 1 h.
LLM outputs vary between runs, so new numbers will be close to the report's but not identical.
Point the evaluators at the new result folders to score them (see `scripts/reproduce.sh`).

## Dataset

The RSchema source files (`dataset/RSchema/annotation.jsonl`, `annotation_ddl.jsonl`) and the
cleaned set `dataset/RSchema/preprocessing/results/cleaned.jsonl` (375 specifications) are included.
Tier 1 needs no download. Tier 2 of the contract pipeline downloads RSchema once with `uv run t2s prepare`. To rebuild the cleaned set:
`python dataset/RSchema/preprocessing/scripts/preprocess_rschema.py`.

## Module guides

Use one virtual environment and dependency file at the project root (Python 3.11 or later):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The environment is ignored by Git; `requirements.txt` records the project dependencies.

The launcher requires `--pipeline` with either `verifier` or `base`.

Run `python run_pipeline.py --pipeline verifier` to process the database specifications
in the JSONL file set in `.env`. The verifier pipeline guide covers model settings,
prompt files, and CSV results. [Verifier pipeline guide](verifier-pipeline/README.md)

Run `python run_pipeline.py --pipeline base` to generate SQLite `CREATE TABLE`
statements directly from each specification with one model prompt. [Base pipeline guide](base-pipeline/README.md)

The [verifier pipeline evaluation guide](verifier-pipeline-evaluation/README.md) shows how to turn
saved runs into verification charts and schema matching, token, and timing tables.

The [cross-pipeline evaluation guide](cross-pipeline-evaluation/README.md) shows how to compare
schema matching, tokens, and timing across selected pipeline and model runs.
The [baseline from verifier results](base-from-verifier-pipeline/README.md) uses
each saved verifier run's iteration `1` proposals for comparison.

The [Z3 verifier guide](verifier/README.md) shows how to verify a proposed relational
schema and use the feedback to refine it.

The [CREATE query generator guide](create_query_generator/README.md) shows how to turn a
proposed schema and its attribute types into SQLite `CREATE TABLE` statements.

The [RSchema dataset analysis](dataset/RSchema/analysis/report.md) covers file structure,
specification lengths, schema sizes, keys, types, reference quality, and project
implications. See [reproduction instructions](dataset/RSchema/analysis/README.md).
The [SQL execution error report](dataset/RSchema/analysis/results/sql_execution/errors.md)
lists exact errors for every failing schema and CREATE statement.

```bash
python3 dataset/RSchema/analysis/scripts/analyze_rschema.py
python3 dataset/RSchema/analysis/scripts/verify_rschema_analysis.py
python3 dataset/RSchema/analysis/scripts/inspect_sql_execution.py
```

The [RSchema preprocessing script and guide](dataset/RSchema/preprocessing/README.md)
merge the DDL-backed examples, repair identifier syntax errors, and drop rows that
still fail after three retries. The [cleaned dataset](dataset/RSchema/preprocessing/results/cleaned.jsonl)
contains 375 examples.

```bash
python3 dataset/RSchema/preprocessing/scripts/preprocess_rschema.py
python3 dataset/RSchema/preprocessing/scripts/plot_preprocessed_counts.py
```


## Acknowledgments

The results in `bernstein-pipeline/` and `contract-pipeline/`
come from `thromel/text2schema`. Thanks to its contributors for sharing their work.
[Source repository](https://github.com/thromel/text2schema)
