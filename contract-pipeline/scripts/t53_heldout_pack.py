"""T53: write the held-out audit pack: 60 strict failures of final-c5-gepa under scorer v2.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t53_heldout_pack.py [OUT]
Same units and format as T50 (scripts/t50_audit_pack.py), but the held-out split, scorer v2,
60 items drawn with seed 53. Labels go to data/audit/t53_labels.jsonl by the T50 rubric
(data/audit/t50_rubric.md, rules R1-R5 included).
"""

import sys
from pathlib import Path

from t50_audit_pack import sample, write_pack

N, SEED = 60, 53

if __name__ == "__main__":
    write_pack(Path(sys.argv[1] if len(sys.argv) > 1 else "results/summaries/t53_heldout_pack.md"),
               sample(N, SEED, held_out=True, v2=True))  # fmt: skip
