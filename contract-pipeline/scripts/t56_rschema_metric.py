"""T56: score runs with the RSchema paper metric (src/t2s/eval/rschema_metric.py).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t56_rschema_metric.py \
       RUN [RUN ...]
Matcher: the paper uses WordNet synonyms and all-MiniLM-L6-v2 at cosine 0.6. Here (no
downloads) the embedding is bge-m3 from the gateway at the same 0.6, with no WordNet; a
second table uses exact names and common substring only (a stricter lower bound).
Rows: gold scored against itself (sanity), then each run, on all items, held-out, and tuning.
Values are means over items, in percent.
"""

import json
import math
import random
import sys
from pathlib import Path

from t30_compile_contract import ITEMS

from t2s.config import load_settings
from t2s.eval.rschema_metric import METRICS, SIM, Names, plain, rschema_scores
from t2s.llm import LLMClient
from t2s.model import Schema
from t2s.run import tune_ids

S = load_settings()
NONE = Names(lambda _: set(), lambda a, b: 0.0)


def schemas(run: str) -> dict[str, Schema | None]:
    """Return the final schema of each item of a run; None for an error or no schema."""
    out: dict[str, Schema | None] = {}
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        r = json.loads(line)
        ok = r.get("status") != "error" and r.get("final_schema")
        out[r["item_id"]] = Schema.model_validate(r["final_schema"]) if ok else None
    return out


def bge(runs: dict[str, dict[str, Schema | None]]) -> Names:
    """Return name tests with bge-m3 cosine; embed every table and column name once."""
    names = set()
    for s in [i.gold_schema for i in ITEMS.values()] + [
        x for r in runs.values() for x in r.values() if x
    ]:
        names |= {t.name for t in s.tables} | {a.name for a in s.attributes()}
    texts = sorted({plain(n).replace("_", " ") for n in names} - {""})
    client, vec = LLMClient(S), {}
    for i in range(0, len(texts), 32):
        vec |= dict(zip(texts[i : i + 32], client.embed(texts[i : i + 32]), strict=True))

    def cos(a: str, b: str) -> float:
        u, v = vec.get(a), vec.get(b)
        if not u or not v:
            return 0.0
        dot = sum(x * y for x, y in zip(u, v, strict=True))
        return dot / (math.sqrt(sum(x * x for x in u)) * math.sqrt(sum(y * y for y in v)))

    return Names(lambda _: set(), cos)


def false_rate(n: Names, pairs: int = 300, seed: int = 56) -> str:
    """Return how often two gold column names from different items pass the cosine test."""
    rng, ids, hits, total = random.Random(seed), sorted(ITEMS), 0, 0
    for _ in range(pairs):
        a, b = rng.sample(ids, 2)
        x = plain(rng.choice(ITEMS[a].gold_schema.attributes()).name).replace("_", " ")
        y = plain(rng.choice(ITEMS[b].gold_schema.attributes()).name).replace("_", " ")
        if x != y:
            total, hits = total + 1, hits + (n.cosine(x, y) >= SIM)
    return (f"Calibration: {hits} of {total} random pairs of gold column names from different "
            f"items ({100 * hits / total:.1f}%) have bge-m3 cosine >= {SIM}, so the bge-m3 "
            "table is an upper bound and the substring table a lower bound.")  # fmt: skip


def table(runs: dict[str, dict[str, Schema | None]], n: Names) -> list[str]:
    """Return one Markdown table: a row per run and split, a column per metric."""
    tune = set(tune_ids(list(ITEMS), S.split_size, S.split_seed))
    splits = {"all": set(ITEMS), "held-out": set(ITEMS) - tune, "tuning": tune}
    rows = {"gold (sanity)": {i: x.gold_schema for i, x in ITEMS.items()}, **runs}
    out = ["| run | split | items | " + " | ".join(METRICS) + " |",
           "|---|---|---|" + "---|" * len(METRICS)]  # fmt: skip
    for split, keep in splits.items():
        for name, got in rows.items():
            ids = sorted(keep & set(got))
            sc = [rschema_scores(got[i], ITEMS[i].gold_schema, n) for i in ids]
            means = [100 * sum(s[m] for s in sc) / len(sc) for m in METRICS]
            out.append(f"| {name} | {split} | {len(ids)} | " +
                       " | ".join(f"{v:.2f}" for v in means) + " |")  # fmt: skip
    return out


if __name__ == "__main__":
    runs = {r: schemas(r) for r in sys.argv[1:]}
    names = bge(runs)
    text = "\n".join(["# T56 RSchema paper metric (reimplementation)", "", false_rate(names), "",
                      "## Matcher: bge-m3 cosine >= 0.6, exact names, common substring >= 0.75",
                      "", *table(runs, names), "",
                      "## Matcher: exact names and common substring >= 0.75 only", "",
                      *table(runs, NONE), ""])  # fmt: skip
    Path("results/summaries/t56_rschema_metric.md").write_text(text)
    print(text)
