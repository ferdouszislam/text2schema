#!/usr/bin/env bash
# Rebuild the report's tables from the saved runs. No LLM, GPU or API key is needed.
# Run from the repository root:  bash scripts/reproduce.sh
set -euo pipefail
PY=${PY:-python3}
export EVALUATION_ENABLE_SIMILARITY=false
mkdir -p reproduced

echo "== Tables 1 and 2: verifier pipeline outcomes and failing checks"
$PY verifier-pipeline-evaluation/evaluate.py

echo "== Tables 3 and 5: exact match, tokens and time for every approach and model"
runs=()
for m in qwen3.5-9b-q4_K_M qwen3.8-27b-q8_0 qwen3.5-35b-a3b-q8_0; do
  runs+=(--run "base-pipeline/results/$m" "$m one-shot" "One-shot")
  runs+=(--run "bernstein-pipeline/results/$m-from-verifier" "$m Bernstein" "Bernstein")
  runs+=(--run "verifier-pipeline/results/$m" "$m verifier" "Verifier")
  for c in contract contract-nf; do
    [ -d "contract-pipeline/results/$m-$c" ] && runs+=(--run "contract-pipeline/results/$m-$c" "$m $c" "$([ $c = contract ] && echo Contract || echo "Contract with feedback")")
  done
done
$PY cross-pipeline-evaluation/evaluate.py --no-similarity --output-root reproduced/cross-pipeline "${runs[@]}"

echo "== Section 3: first proposal against final schema"
$PY verifier-pipeline-evaluation/first_vs_final.py | tee reproduced/first_vs_final.md
echo "== Section 2.4 and 3: contract pipeline pass counts, match, tokens and time"
$PY verifier-pipeline-evaluation/contract_summary.py | tee reproduced/contract_summary.md
echo "== Reference schemas under each model's extracted FDs"
$PY verifier-pipeline-evaluation/reference_check.py | tee reproduced/reference_check.md
echo "Done. Outputs are in reproduced/ and verifier-pipeline-evaluation/results/."
