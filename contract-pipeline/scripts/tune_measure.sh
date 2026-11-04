#!/usr/bin/env bash
# Measure one pipeline config on the tuning split (autoresearch Verify step).
# Usage: source scripts/env.sh && bash scripts/tune_measure.sh <config.yaml> <run_id>
# Prints: gold_pass_no_nn gold_pass_full ddl_invalid errors, on the last line.
set -eu
cfg="$1"; run_id="$2"
mkdir -p logs
uv run t2s run --config "$cfg" --run-id "$run_id" 2> "logs/${run_id}.stderr" > /dev/null
uv run t2s score "results/${run_id}.json" 2>> "logs/${run_id}.stderr" > /dev/null
uv run python - "$run_id" <<'PY'
import json, sys
s = json.load(open(f"results/summaries/{sys.argv[1]}.scores.json"))["summary"]
c = s["contract"]
print(f"{c['gold_pass_rate_no_nn']:.4f} {c['gold_pass_rate_full']:.4f} "
      f"{c['ddl_invalid']} {s['status'].get('error', 0)}")
PY
