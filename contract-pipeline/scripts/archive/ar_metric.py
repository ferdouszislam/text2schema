"""Autoresearch metric (T44): strict gold pass of one run on the tuning split.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/ar_metric.py RUN
Prints one line: strict no_nn attr_f1 table_acc. Content table matching; an item with an
error or no schema fails (Q15). Strict is gold_pass_full.
"""

import sys

from t43_final import per_item

if __name__ == "__main__":
    d = per_item(sys.argv[1])
    m = [sum(x[j] for x in d.values()) / len(d) for j in range(4)]
    print(f"{m[1]:.4f} {m[0]:.4f} {m[2]:.4f} {m[3]:.4f}")
