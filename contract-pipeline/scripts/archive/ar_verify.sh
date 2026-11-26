#!/usr/bin/env bash
# Autoresearch Verify (T44): run C5 on the tuning split with the current scope, print the metric.
# Usage: source scripts/env.sh && bash scripts/archive/ar_verify.sh [config]
# Prints: strict no_nn attr_f1 table_acc
set -eu
cfg="${1:-configs/ar/tune.yaml}"
run_id="ar-$(git rev-parse --short HEAD)"
mkdir -p logs
uv run t2s run --config "$cfg" --run-id "$run_id" 2> "logs/${run_id}.stderr" > /dev/null
PYTHONPATH=scripts uv run python scripts/archive/ar_metric.py "$run_id" 2>> "logs/${run_id}.stderr" | tail -1
