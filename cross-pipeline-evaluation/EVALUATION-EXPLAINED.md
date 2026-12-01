# Cross-pipeline evaluation metrics

## Inputs and units of comparison

Each `--run FOLDER ALIAS PIPELINE` selects one saved run. The model name comes
from the folder name. The alias identifies that run in both chart legends and
in the Markdown reports, even when several pipelines use the same model.

Within each `results.csv`, the evaluator groups events by `(spec_id, input_line)`.
The last CSV row in each group supplies the final status and `create_queries`.
Earlier events contribute to resource measurements. A run's averages use the
specifications present in that run's CSV. The `Specifications` column reports
that count, including errors. Runs covering different input ranges can therefore
summarize different sets of specifications.

The verifier-derived baseline averages over specifications that reached
iteration `1`. It scores their first proposal's SQL whether verification accepted
or rejected it. Timing and token measurements also cover the first proposal.

## Table and column matching

The evaluator reads the generated table and column names from the final
`create_queries`. It joins `spec_id` to `id` in the cleaned RSchema dataset and
reads the target names from `ddl_schema`. A final `error` status or a final
event without SQL contributes 0% to both matching metrics. If SQL from a final
`generated` event cannot be parsed, the evaluator warns with the record ID and
gives the entire schema 0% for both matching metrics. That record still counts
toward the run's sample size and resource averages. A missing target ID causes
an evaluation error for any final status other than `error`.

Exact matching pairs names one-to-one in three passes. It first pairs identical
names, then pairs remaining names that agree after lowercasing, and finally
pairs remaining names that agree after lowercasing and removing underscores.
Exact column matching takes place within each exact table pair.

With similarity enabled, the evaluator keeps all exact table pairs and asks
the judge about the remaining table names. It then looks for exact and similar
column names within each paired table. Each name can be used once within its
matching scope. The optional judge shares the verifier evaluation's SQLite
cache and submits uncached comparisons in batches. With similarity disabled,
the matching charts show only `Exact match`.

For each specification, the table score is `100 × matched tables / target tables`.
The column score is `100 × matched columns / target columns`, where the
denominator includes columns from every target table. For example, pairing one
of two target tables and matching three of the target schema's eight columns
gives 50% table matching and 37.5% column matching. The charts average the
per-specification percentages with equal weight.

## Token consumption

The evaluator sums recorded input, output, and total tokens across the
extraction and schema events for each specification. For an extraction event,
values in the optional `extraction_results.csv` fill blank token fields using
the same `(spec_id, input_line)` key. If the total is still blank and both input
and output counts are available, the evaluator adds them to get the total.

For each token type, `token_consumption.md` divides the reported sum by the
number of specifications in the run. A specification with only an input-stage
event contributes zero tokens. If a run has no available measurement for a
token type, the table shows `—`. With partial reporting, the mean reflects
recorded consumption.

## Timing

| Column | Per-specification measurement |
| --- | --- |
| Total (s) | `pipeline_total_seconds` from the final event when present, or the sum of event `elapsed_seconds` when every duration is available. Specifications with only schema events use the sum of those events because the cumulative total can include extraction. |
| LLM response (s) | Sum of `llm_seconds` across extraction and schema events when every such event supplies a value. The recorded times can include request delays, retries, and batch waits. |
| Local processing (s) | Total time minus LLM response time when both are available. This includes work such as parsing, SQL generation, verification, and bookkeeping. |

Each column in `timings.md` averages the specifications with a measurement for
that column. The timing columns can therefore have different sample sizes. A
column with no measurements shows `—`.

## Implementation

| Script | Role |
| --- | --- |
| [evaluate.py](evaluate.py) | Reads the run selections, scores the records, and saves the reports in a timestamped directory |
| [render_comparison.py](render_comparison.py) | Renders the two matching charts and the timing and token tables |
| [saved_runs.py](../verifier-pipeline-evaluation/saved_runs.py) | Reads the shared CSV format and aggregates matching and resource measurements |
| [schema_matches.py](../verifier-pipeline-evaluation/schema_matches.py) | Extracts identifiers from SQL and pairs table and column names |
