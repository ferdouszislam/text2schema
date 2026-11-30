# Text-to-schema baseline pipeline

The baseline sends one user message per database specification. The message
contains instructions to write SQLite `CREATE TABLE` statements followed by
the original specification.
[SQL prompt](prompts/generate_create_queries_prompt.txt)

## Run the batch

From the repository root, activate the project environment and configure the
root `.env` using `.env.example` as a starting point. The baseline shares the
verifier pipeline's model settings, CLI overrides, and provider Batch API support.
[Project setup](../README.md) · [Model configuration](../verifier-pipeline/README.md)

```bash
python run_pipeline.py --pipeline base
```

To run an inclusive range of nonblank JSONL records, use `debug=false` and pass
both 1-based bounds with `--start-index` and `--end-index`. With `debug=true`,
omit the bounds to select up to three specifications by word count.

Edit the default SQL prompt or set `PIPELINE_BASE_PROMPT` to your prompt file.
Relative paths resolve from the project root. The launcher appends the original
database specification to the prompt in the same user message.

## Input

The baseline uses the database specification from each JSONL record. The default
input is the cleaned RSchema dataset. `question` contains the specification and
`id` identifies the record in the results. [Cleaned dataset](../dataset/RSchema/preprocessing/results/cleaned.jsonl)

## Results

The launcher writes one `results.csv` under `base-pipeline/results/<model>/`.
Debug runs use `base-pipeline/results/debug/<model>/`. The run directory follows
the verifier pipeline's naming rules for repeated runs, record ranges, and the
`-te` suffix when Ollama Qwen thinking is enabled.
[Run directory naming](../verifier-pipeline/README.md#read-the-results)

Each valid specification has one `schema` row at iteration `1`. The
`generated` status means the reply matched the requested `CREATE TABLE` format.
The SQL is saved without being executed or verified. Request and response
format errors are `error` rows, and invalid input records use the `input` stage.
The launcher exits with `0` when all records are generated, `1` when any record
has an error, and `2` on a setup or batch failure.

Each row records the original `prompt` as a JSON array of chat messages,
`model_response` as returned by the model, and `create_queries` as a JSON array
of SQL statements when output is available. It also records reported token
counts, elapsed times, and error details. Per-record times are blank for
provider Batch API runs. Pass the run directory to `--run` to compare the saved
SQL against other pipeline runs. [Cross-pipeline evaluation](../cross-pipeline-evaluation/README.md)
