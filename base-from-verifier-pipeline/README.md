# Baseline from verifier results

This baseline uses the verifier pipeline's first schema proposal for each
specification. Run this command from the repository root.

```bash
python3 base-from-verifier-pipeline/run.py
```

The script reads `verifier-pipeline/results/<model>/results.csv` and writes
`base-from-verifier-pipeline/results/<model>/results.csv`. Each output preserves
the source header, column values, and row order for rows whose `iteration` is `1`.
The derived CSV covers specifications that reached their first proposal.
The script uses only saved CSV data.

Use `--source-dir` and `--output-dir` to choose other directories. Debug runs
are nested under `verifier-pipeline/results/debug/`, which can be selected as
a separate source directory.

See the [cross-pipeline evaluation guide](../cross-pipeline-evaluation/README.md)
to compare the derived results with other runs.
