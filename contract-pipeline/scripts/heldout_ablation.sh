#!/usr/bin/env bash
# Held-out ablation: base and the tuning candidates on the 281 held-out items, in parallel.
# Usage: source scripts/env.sh && bash scripts/heldout_ablation.sh
set -u
for t in base t2_hints t3_staged t4_vote5 t5_dispute; do
  (echo "$t $(bash scripts/tune_measure.sh "configs/heldout/$t.yaml" "heldout-${t%%_*}" | tail -1)") &
done
wait
