"""T35: retrieval few-shot contract extraction, compiled (T30), scored with both table matchers.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t35_fewshot.py
Tuning split only. Each item gets the K most similar other tuning items (bge-m3 cosine of
the descriptions) with their gold contracts as examples (leave one out). Base: the
tune-base contracts, compiled the same way.
"""

import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from t30_compile_contract import EMBED, compile_contract

from t2s.align import align
from t2s.config import load_settings
from t2s.data import rschema
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.contract_score import score_contract
from t2s.eval.metrics import contract_metrics
from t2s.extract import parse_json, validate_contract
from t2s.gold import gold_contract
from t2s.llm import LLMClient, load_prompt
from t2s.model import Contract
from t2s.run import select_items

K = 2
S = load_settings(split="tune")
ITEMS = select_items(rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl"), S)
CLIENT = LLMClient(S)
VERSION, TEMPLATE = load_prompt(Path("prompts/contract_fewshot.txt"))
OUT = Path("results/summaries/t35_fewshot.md")


def example(i: int) -> str:
    c = gold_contract(ITEMS[i].gold_schema).model_dump(exclude={"source"})
    return f"Requirements:\n{ITEMS[i].description}\n\nContract:\n```json\n{json.dumps(c)}\n```"


def neighbours(vecs: list[list[float]], i: int) -> list[int]:
    def cos(u: list[float], v: list[float]) -> float:
        return sum(a * b for a, b in zip(u, v, strict=True)) / (
            math.sqrt(sum(a * a for a in u)) * math.sqrt(sum(b * b for b in v))
        )

    order = sorted((j for j in range(len(vecs)) if j != i), key=lambda j: -cos(vecs[i], vecs[j]))
    return order[:K]


def contract_for(i: int, vecs: list[list[float]]) -> Contract | None:
    ex = "\n\n----\n\n".join(example(j) for j in neighbours(vecs, i))
    prompt = TEMPLATE.format(description=ITEMS[i].description, examples=ex)
    try:
        r = CLIENT.complete(prompt, VERSION, "contract")
        return validate_contract(parse_json(r.content))[0]
    except (LLMError, LLMResponseError, KeyError, TypeError, ValueError):
        return None


def scores(c: Contract | None, i: int) -> list[float]:
    if c is None:
        return [0.0] * 5
    gold, gen = ITEMS[i].gold_schema, compile_contract(c)
    out = []
    for content in (False, True):
        m = contract_metrics(gen, gold, align(gen, gold, EMBED, content=content), 3, 10)
        out += [float(m["gold_pass_no_nn"]), float(m["gold_pass_full"])]
    return [*out, score_contract(c, gold, EMBED).score]


def missing(cs: list[Contract | None]) -> str:
    """Return the missing gold column share and classes (T34 classes, content matching)."""
    import t34_missing_cols as t34

    t34.CONTENT = True
    total: dict[str, int] = {}
    n_gold = 0
    for c, it in zip(cs, ITEMS, strict=True):
        if c is None:
            continue
        n_gold += len(it.gold_schema.attributes())
        for k, v in t34.classify(compile_contract(c), it.gold_schema, it.description).items():
            total[k] = total.get(k, 0) + v
    miss = sum(total.values())
    parts = ", ".join(f"{k} {v}" for k, v in sorted(total.items()))
    return f"missing {miss} of {n_gold} gold columns ({miss / n_gold:.1%}): {parts}"


def main() -> None:
    texts = [it.description for it in ITEMS]
    vecs = [v for k in range(0, len(texts), 32) for v in EMBED(texts[k : k + 32])]
    with ThreadPoolExecutor(4) as ex:
        few = list(ex.map(lambda i: contract_for(i, vecs), range(len(ITEMS))))
    base_recs = {json.loads(ln)["item_id"]: json.loads(ln) for ln in
                 Path("results/tune-base.items.jsonl").read_text().splitlines()}  # fmt: skip
    base = [Contract.model_validate(c) if (c := base_recs.get(it.item_id, {}).get("contract"))
            else None for it in ITEMS]  # fmt: skip
    rows = {"base": [scores(c, i) for i, c in enumerate(base)],
            f"fewshot k={K}": [scores(c, i) for i, c in enumerate(few)]}  # fmt: skip
    lines = ["# T35 retrieval few-shot contracts (tuning split, compiled)", "",
             f"Items: {len(ITEMS)}; few-shot failures: {sum(c is None for c in few)}", "",
             "| contracts | no_nn name | full name | no_nn content | full content | T28 score |",
             "|---|---|---|---|---|---|"]  # fmt: skip
    for k, v in rows.items():
        means = " | ".join(f"{sum(r[j] for r in v) / len(v):.3f}" for j in range(5))
        lines.append(f"| {k} | {means} |")
    b, f = rows["base"], rows[f"fewshot k={K}"]
    for j, name in ((1, "full name"), (3, "full content")):
        only_f = sum(x[j] > y[j] for x, y in zip(f, b, strict=True))
        only_b = sum(y[j] > x[j] for x, y in zip(f, b, strict=True))
        lines.append(f"\n{name}: few-shot only {only_f}, base only {only_b}")
    Path("results/t35_fewshot_contracts.json").write_text(
        json.dumps([c.model_dump() if c else None for c in few])
    )
    lines += [
        "",
        "Missing gold columns (T34 classes, content table matching, items with a contract):",
        "",
    ]
    lines += [f"- base: {missing(base)}", f"- few-shot: {missing(few)}"]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
