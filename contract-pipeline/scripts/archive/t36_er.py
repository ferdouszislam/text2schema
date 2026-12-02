"""T36: ER-first contracts: the LLM writes entities and relationships, code maps them.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t36_er.py
Tuning split. One call per item (prompts/contract_er2.txt), then each mapping policy of
er_map is compiled (T30) and scored with name and content table matching. Rows for the
base and few-shot (T35) contracts use the same scoring.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from er_map import to_contract
from t30_compile_contract import EMBED, compile_contract
from t35_fewshot import ITEMS, scores

from t2s.align import align
from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.metrics import contract_metrics
from t2s.extract import parse_json
from t2s.llm import LLMClient, load_prompt
from t2s.model import Contract

CLIENT = LLMClient(load_settings())
VERSION, TEMPLATE = load_prompt(Path("prompts/contract_er2.txt"))
RAW = Path("results/t36_er_models.json")
OUT = Path("results/summaries/t36_er.md")
HEAD = "| contracts | no_nn name | full name | no_nn content | full content | T28 score |"


def model_for(i: int) -> dict[str, Any] | None:
    try:
        r = CLIENT.complete(TEMPLATE.format(description=ITEMS[i].description), VERSION, "contract")
        return parse_json(r.content)
    except (LLMError, LLMResponseError):
        return None


def contract(er: dict[str, Any] | None, policy: str, time_key: bool = True) -> Contract | None:
    try:
        return to_contract(er, policy, time_key) if er else None
    except (KeyError, TypeError, ValueError):
        return None


def violations(cs: list[Contract | None]) -> str:
    """Return the gold-check violation counts (NotNull left out) of the compiled contracts."""
    out: dict[str, int] = {}
    for c, it in zip(cs, ITEMS, strict=True):
        if c is None:
            continue
        gen, gold = compile_contract(c), it.gold_schema
        m = contract_metrics(gen, gold, align(gen, gold, EMBED, content=True), 3, 10)
        for d in ("too_weak", "too_strong"):
            for k, v in m[d].items():
                if k != "NotNull":
                    out[f"{d} {k}"] = out.get(f"{d} {k}", 0) + v
    return ", ".join(f"{k} {v}" for k, v in sorted(out.items()))


def row(name: str, cs: list[Contract | None]) -> tuple[str, list[list[float]]]:
    s = [scores(c, i) for i, c in enumerate(cs)]
    means = " | ".join(f"{sum(r[j] for r in s) / len(s):.3f}" for j in range(5))
    return f"| {name} | {means} |", s


def main() -> None:
    with ThreadPoolExecutor(4) as ex:
        ers = list(ex.map(model_for, range(len(ITEMS))))
    RAW.write_text(json.dumps(ers))
    base_recs = {json.loads(ln)["item_id"]: json.loads(ln) for ln in
                 Path("results/tune-base.items.jsonl").read_text().splitlines()}  # fmt: skip
    rows = {"base": [Contract.model_validate(c) if (c := base_recs.get(it.item_id, {}).get(
        "contract")) else None for it in ITEMS]}  # fmt: skip
    few = json.loads(Path("results/t35_fewshot_contracts.json").read_text())
    rows["few-shot"] = [Contract.model_validate(c) if c else None for c in few]
    for p in ("standard", "model", "all"):
        rows[f"ER {p}, no time key"] = [contract(er, p, False) for er in ers]
        rows[f"ER {p} + time key"] = [contract(er, p) for er in ers]
    lines = ["# T36 ER-first contracts with code mapping (tuning split, compiled)", "",
             f"Items: {len(ITEMS)}; ER failures: {sum(e is None for e in ers)}", "",
             HEAD, "|---|---|---|---|---|---|"]  # fmt: skip
    per = {}
    for k, cs in rows.items():
        line, per[k] = row(k, cs)
        lines.append(line)
    for k in per:
        if k == "base":
            continue
        f, b = per[k], per["base"]
        a = sum(x[3] > y[3] for x, y in zip(f, b, strict=True))
        c = sum(y[3] > x[3] for x, y in zip(f, b, strict=True))
        lines.append(f"\n{k} vs base, full content: only {k} {a}, only base {c}")
    lines += ["", "Gold-check violations (content matching, NotNull left out):", ""]
    lines += [f"- {k}: {violations(rows[k])}" for k in ("base", "ER standard, no time key")]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
