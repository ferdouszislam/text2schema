# Text-to-schema verifier pipeline

The pipeline reads database specifications from JSONL, extracts facts, and revises proposed schemas using verification feedback. It generates SQLite `CREATE TABLE` statements for each proposal it can translate and records model prompts, responses, token usage, and elapsed times in two CSVs. [Pipeline explained](PIPELINE-EXPLAINED.md)

## Run the batch

From the project root, activate `.venv`, install the project requirements, and edit the root `.env`. Copy `.env.example` to `.env` if you need a starting file. The default input is the cleaned RSchema JSONL. The `.env` file is ignored by Git. [Project setup](../README.md) · [Example configuration](../.env.example)

```bash
python run_pipeline.py --pipeline verifier
```

The script prints the batch counts. Exit status `0` means every record verified, `1` means at least one record ended with `exhausted`, `early-stop`, or an error, and `2` means setup or the batch itself failed.

Hosted OpenAI and Gemini use their Batch APIs on their native endpoints. [Provider Batch API jobs](PIPELINE-EXPLAINED.md#provider-batch-api-jobs)

### Override model settings for one run

Each flag overrides its matching `.env` setting for that run. Omitted flags use the values from `.env`.

```bash
python run_pipeline.py --pipeline verifier --backend ollama --model qwen3:8b --timeout-seconds 60 --max-iterations 2
```

Pass `--api-key ""` or `--api-base ""` to clear a configured key or endpoint. Run `python run_pipeline.py --help` to list the available flags.

### Run an inclusive range of records

Set `debug=false` and pass both bounds from the terminal.

```bash
python run_pipeline.py --pipeline verifier --start-index 1 --end-index 94
```

Indices start at 1 and count nonblank JSONL records in input order. The first and last records are included, and both reports retain the source `spec_id` and `input_line`. Both bounds must be within the dataset, and the start must be at or before the end. Omit both flags to run the configured full batch or debug sample.

### Debug with up to three records

Set `debug=true` in the root `.env` and omit the range flags.

```bash
python run_pipeline.py --pipeline verifier
```

Debug mode runs the longest, shortest, and middle valid specifications by word count, in that order, using the configured model and schema proposal limit. If only one or two valid specifications are available, it runs each once. It saves both CSVs under `verifier-pipeline/results/debug/<model-name>/`. [Debug mode details](PIPELINE-EXPLAINED.md#debug-mode)

The input is UTF-8 JSONL with one JSON object per line. The default fields match the cleaned RSchema records. `question` holds the specification and `id` identifies the record in the results.

```json
{"id": "employee-example", "question": "Each employee has a unique integer ID and a full name."}
```

| `.env` setting | Terminal flag | Purpose |
| --- | --- | --- |
| `debug` | | Use `false` for the full batch or `true` for up to three valid specifications selected by word count. Defaults to `false`. |
| `PIPELINE_INPUT_JSONL` | | Input dataset. |
| `PIPELINE_SPEC_FIELD`, `PIPELINE_ID_FIELD` | | Keys for the specification and record ID. The defaults are `question` and `id`. |
| `PIPELINE_BACKEND` | `--backend` | Select `ollama` or `hosted`. |
| `PIPELINE_MODEL` | `--model` | Set an installed Ollama model tag or a LiteLLM `provider/model` name. |
| `PIPELINE_QWEN_THINKING` | | Set `false` to disable thinking for Qwen3 and Qwen3.x models on Ollama, or `true` to enable it. Defaults to `false`. |
| `PIPELINE_API_KEY` | `--api-key` | Supply an API key when needed. |
| `PIPELINE_API_BASE` | `--api-base` | Override the model endpoint. |
| `PIPELINE_TIMEOUT_SECONDS` | `--timeout-seconds` | Set the timeout for each HTTP request in seconds. |
| `PIPELINE_REQUEST_DELAY_SECONDS` | | Set the minimum request pause in seconds. Defaults to `3`. Set `0` to disable the pause. |
| `PIPELINE_HOSTED_503_RETRIES` | `--hosted-503-retries` | Set the number of additional attempts after HTTP 503 on eligible hosted requests. Defaults to `2`. Set `0` to disable these retries. |
| `PIPELINE_MAX_ITERATIONS` | `--max-iterations` | Set the total proposal limit per specification. |
| `PIPELINE_EXTRACTION_PROMPT`, `PIPELINE_SCHEMA_PROMPT` | | Select the editable prompt files. |

Relative paths are resolved from the project root.

The request delay accepts finite, nonnegative seconds, including fractions.

The Qwen thinking setting applies to extraction, initial schema generation, and every schema revision.

Hosted HTTP 503 retries use exponential backoff with jitter. The launcher reports each retry and its wait time in the live progress log. [Hosted HTTP 503 retries](PIPELINE-EXPLAINED.md#hosted-http-503-retries)

For Ollama, start the server and pull the configured model. The default endpoint is `http://127.0.0.1:11434`. Other hosted providers, including Anthropic, use standard LiteLLM requests. For a custom OpenAI-compatible endpoint, use `openai/<model>` and set `PIPELINE_API_BASE` to the endpoint base URL. [Ollama API](https://docs.ollama.com/api/chat) · [LiteLLM providers and credentials](https://docs.litellm.ai/docs/providers) · [OpenAI-compatible endpoints](https://docs.litellm.ai/docs/providers/openai_compatible)

Edit the selected prompt files to change the model instructions. The pipeline fills `{{SUPPORTED_TYPES}}` in the extraction prompt with the generator's supported SQLite type names. [Extraction prompt](prompts/extract_fds_attributes_and_types_prompt.txt) · [Schema prompt](prompts/generate_relational_schema_prompt.txt)

## Read the results

Full runs save both CSVs under `verifier-pipeline/results/<model-name>/`, replacing characters such as `/` and `:` in the selected model name with hyphens. For example, `qwen3:8b` first uses `verifier-pipeline/results/qwen3-8b/`. If that folder exists, the launcher tries `verifier-pipeline/results/qwen3-8b-1/`, `verifier-pipeline/results/qwen3-8b-2/`, and so on until it finds an unused name. Debug runs use their own numbered folders under `verifier-pipeline/results/debug/`.

A Qwen run with `PIPELINE_QWEN_THINKING=true` adds `-te` to its model folder name before any run counter or range suffix. This applies to full, ranged, and debug runs. For example, a full run for `qwen3.5:9b-q4_K_M` saves to `verifier-pipeline/results/qwen3.5-9b-q4_K_M-te/`.

For a model named `debug` in any capitalization, full runs start at suffix `-1` because `verifier-pipeline/results/debug/` holds debug runs.

Range runs end their folder name with the inclusive bounds, such as `verifier-pipeline/results/qwen3-8b-1_94/`. If the folder already exists, the launcher puts the run counter before the bounds, as in `verifier-pipeline/results/qwen3-8b-1-1_94/`.

- `results.csv` records extraction at iteration `0`, schema proposals from iteration `1` onward, and any record-level errors. Schema rows include reported token counts, feedback, and any generated SQL in `create_queries`. Three consecutive rejected proposals trigger `early-stop` when their relation names, attributes per relation, and declared primary keys match, regardless of relation or attribute order.
- `extraction_results.csv` records extraction attempts, including the attribute names, SQLite types, FDs, and reported extraction token counts.

Both reports record elapsed time and LLM request time in seconds. The main report also records time spent validating each schema, generating its `CREATE TABLE` statements, and running the verifier. The last row for each processed specification holds its total pipeline time, including all attempts.

Use `spec_id` and `input_line` to match rows across the reports. Both files record `prompt` as a JSON array of chat messages and `model_response` as raw text. See the detailed guide for field definitions and the Python API. [Pipeline explained](PIPELINE-EXPLAINED.md)

### Baseline and contract folders

Two folders hold baselines made from saved verifier results. They use the same CSV columns.

- The first-proposal baseline keeps iteration `1` from each saved verifier run. [Baseline from verifier results](../base-from-verifier-pipeline/README.md)
- The Bernstein baseline keeps the extraction, then builds the schema with Bernstein's 3NF synthesis from the extracted attributes, types, and FDs (minimal cover, one relation per left side, a key relation if no relation holds a key). The verifier checks it with the same FDs. Its LLM time is the extraction call only. [Bernstein results](../bernstein-pipeline/results/qwen3.8-27b-q8_0/)

The direct baseline asks the model for SQLite `CREATE TABLE` statements in one request per specification. [Base pipeline](../base-pipeline/README.md)

The contract pipeline uses the same model with thinking off. The contract run makes one LLM call for attributes, keys, foreign keys, and rules, then a compiler writes the SQL. The normal-form variant follows compilation with this repository's extraction prompt and verifier, with at most three proposals. Columns the contract runs do not produce are empty. [Contract results](../contract-pipeline/results/) · [thromel/text2schema](https://github.com/thromel/text2schema)
