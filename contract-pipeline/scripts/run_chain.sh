#!/usr/bin/env bash
# Run configs one after another on the full dataset, then score each.
# Usage: source scripts/env.sh && bash scripts/run_chain.sh <prefix> <config>...
set -u
prefix="$1"; shift
for cfg in "$@"; do
  name="$(basename "$cfg" .yaml)"
  run_id="${prefix}-${name}"
  echo "=== $run_id: start $(date +%H:%M:%S)"
  uv run t2s run --config "$cfg" --run-id "$run_id" 2> "logs/${run_id}.stderr" | tail -3
  uv run t2s score "results/${run_id}.json" 2>> "logs/${run_id}.stderr"
  grep '\] done\|\] stopped' "logs/${run_id}.stderr" | tail -1
  echo "=== $run_id: end $(date +%H:%M:%S)"
done
