#!/usr/bin/env python3
"""Plot this comparison's saved exact-match percentages by model."""

import json
from pathlib import Path
import sys


RESULTS_DIR = Path(__file__).resolve().parent
ROOT = RESULTS_DIR.parents[2]
sys.path.insert(0, str(ROOT / "verifier-pipeline-evaluation"))

from render_reports import MATCH_REPORTS, plot_grouped_bars


PIPELINES = {"one-shot": "One-shot", "bernstein": "Bernstein", "verifier": "Verifier"}


def main():
    metrics = json.loads((RESULTS_DIR / "evaluation_metrics.json").read_text(encoding="utf-8"))
    runs = {}
    for run in metrics["runs"]:
        pipeline = run["pipeline"]
        model = run["alias"].removesuffix(f"-{pipeline}")
        runs[model, pipeline] = run
    models = list(dict.fromkeys(model for model, _ in runs))

    for filename, title, metric in MATCH_REPORTS:
        values = [
            (label, [runs[model, pipeline][metric]["exact"] for model in models])
            for pipeline, label in PIPELINES.items()
        ]
        path = RESULTS_DIR / f"{Path(filename).stem}_by_model.png"
        plot_grouped_bars(
            path, models, values, xlabel="Model", title=f"{title} by model (exact match)", percentages=True,
        )
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
