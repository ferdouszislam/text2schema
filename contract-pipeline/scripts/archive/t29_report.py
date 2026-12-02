"""T29 report: re-score every GEPA candidate on the 50 validation items with the T28 metric.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run --group opt python \\
     scripts/archive/t29_report.py
Reads results/gepa/candidates.json. The model answers come from the LLM cache (same prompt
text, version, and purpose as the GEPA run), so the scores do not depend on the GEPA log.
Also states which candidate equals the exported prompt (prompts/contract_gepa.txt).
"""

import json
from pathlib import Path

import t29_gepa as g

from t2s.config import load_settings
from t2s.errors import LLMError
from t2s.llm import LLMClient, load_prompt

OUT = Path("results/summaries/t29_gepa.md")


def score(client: LLMClient, instruction: str, val: list[object]) -> tuple[float, int]:
    total, failed = 0.0, 0
    for ex in val:
        try:
            r = client.complete(g.render(instruction, ex.description), "dspy-v1", "contract")  # type: ignore[attr-defined]
        except LLMError:
            failed += 1
            continue
        total += g.metric(ex, type("P", (), {"contract_json": r.content})()).score
    return total / len(val), failed


def main() -> None:
    client = LLMClient(load_settings())
    g.EMBED = client.embed
    _, val = g.examples()
    cands = [c["self"] for c in json.loads(Path("results/gepa/candidates.json").read_text())]
    _, exported = load_prompt(Path("prompts/contract_gepa.txt"))
    exported_instr = exported.split("\n\nRequirements:\n")[0].replace("{{", "{").replace("}}", "}")
    lines = ["# T29 GEPA candidates re-scored on the 50 validation items (T28 score)", "",
             "| candidate | validation score | failed calls | exported |",
             "|---|---|---|---|"]  # fmt: skip
    for i, c in enumerate(cands):
        s, f = score(client, c, val)
        lines.append(
            f"| {i} | {s:.3f} | {f} | {'yes' if c.strip() == exported_instr.strip() else ''} |"
        )
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
