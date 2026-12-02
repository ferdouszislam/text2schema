"""T108: names from the words of the text, with his type list; qwen38-27b, tuning split.

Run: source scripts/env.sh && PYTHONPATH=scripts:src uv run python scripts/t108_names.py
T107 found that most of the gold tables that ours does not match (his table match) have most
of their columns in our schema under another table name (256 of 401). RSchema's gold names
come from the words of the requirements. Three prompts, one contract call each, on the 100
tuning items, with qwen38-27b on the Aleph gateway (the model of T104 and T107; cache
cache/t108):
  base   prompts/contract_gepa.txt (C5-GEPA)
  types  prompts/contract_gepa_types.txt (his SQLite type list, T105)
  names  prompts/contract_gepa_names.txt: types, and guideline 5 asks for the words of the
         requirements as names, in their order, with no shortening.
  tnames base, and guideline 5 asks for the words of the requirements as table names only;
         attributes as before, with every ID and key column kept.
  types_tnames  types, with the guideline 5 of tnames.
SQLite types are mapped to our five types (t105._sql_type). Scores per variant:
  his metrics: table and column match, exact and with similarity (his schema_matches.py and
  his gpt-6-luna judge, as in T107), with a paired sign test against base;
  ours: judged pass of the frozen rubric judge (T72), strict, no_nn, data-type accuracy, with
  McNemar against base; output tokens per item.
A change counts only if judged pass and strict do not fall.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from math import comb
from pathlib import Path
from typing import Any

import t72_loop as loop
from t30_compile_contract import ITEMS, mcnemar
from t57_z3_value import NONE
from t58_conventions import contracts
from t105_from_his import _sql_type
from t107_his_metrics import CLEAN, REPO, judge
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.ddl import to_ddl
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.rschema_metric import rschema_scores
from t2s.extract import parse_json, validate_contract
from t2s.llm import LLMClient, load_prompt
from t2s.model import Schema

MODEL = "qwen38-27b"
CLIENT = LLMClient(load_settings(model=MODEL, cache_dir=Path("cache/t108")))
OUT = Path("results/summaries/t108_names")
PROMPTS = {
    "base": "contract_gepa",
    "types": "contract_gepa_types",
    "names": "contract_gepa_names",
    "tnames": "contract_gepa_tnames",
    "types_tnames": "contract_gepa_types_tnames",
}


def make(iid: str, variant: str) -> tuple[Schema | None, int]:
    """Return the schema of one contract call and its output tokens."""
    version, template = load_prompt(Path(f"prompts/{PROMPTS[variant]}.txt"))
    try:
        r = CLIENT.complete(template.format(description=ITEMS[iid].description), version,
                            "contract")  # fmt: skip
        data = parse_json(r.content)
        for a in data.get("attributes", []):
            if isinstance(a, dict):
                a["dtype"] = _sql_type(a.get("dtype"))
        c = validate_contract(data)[0]
    except (LLMError, LLMResponseError, ValueError, KeyError, TypeError):
        return None, 0
    return (compile_contract(c) if c.attributes else None), r.tokens_out


def sign(w: int, b: int) -> float:
    n, k = w + b, min(w, b)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0


def main() -> list[str]:
    sys.dont_write_bytecode = True  # nothing is written in his repo
    sys.path[:0] = [str(REPO), str(REPO / "pipeline-evaluation")]
    from schema_matches import extract_schema, score_schema_pairs  # type: ignore[import-not-found]

    ids = sorted(contracts(loop.RUN))
    rows = map(json.loads, CLEAN.read_text(encoding="utf-8").splitlines())
    gold = {r["id"]: extract_schema(r["ddl_schema"]) for r in rows if r["id"] in ids}
    j = judge()
    got: dict[str, dict[str, Any]] = {}
    for v in PROMPTS:
        with ThreadPoolExecutor(16) as ex:
            made = dict(zip(ids, tqdm(ex.map(lambda i, v=v: make(i, v), ids), total=len(ids),
                                      desc=f"{v} contracts"), strict=True))  # fmt: skip
            ver = dict(zip(ids, tqdm(ex.map(lambda i, m=made: loop.verdict(i, m[i][0]), ids),
                                     total=len(ids), desc=f"{v} judge"), strict=True))  # fmt: skip
            his = dict(zip(ids, ex.map(lambda i, m=made: score_schema_pairs(
                [(extract_schema(to_ddl(m[i][0], native=True)) if m[i][0] else {},
                  gold[i])], j)[0], ids), strict=True))  # fmt: skip
        got[v] = {i: {**ver[i], "tokens_out": made[i][1],
                      "dt": rschema_scores(made[i][0], ITEMS[i].gold_schema, NONE)["dt_acc"]
                      if made[i][0] else None,
                      **{f"{k}_{m}": his[i][k][f"{m}_pct"] or 0.0 for k in ("tables", "columns")
                         for m in ("exact", "similarity")}} for i in ids}  # fmt: skip
    OUT.with_suffix(".json").write_text(json.dumps(got, indent=0))
    n, base = len(ids), got["base"]
    his_m = ("tables_exact", "tables_similarity", "columns_exact", "columns_similarity")
    lines = [f"Items {n} (tuning). Model {MODEL}. His metrics in %, mean per item; in brackets "
             "the items better / worse than base and the sign-test p.", "",
             "| variant | table exact | table similar | column exact | column similar | judged "
             "pass | lost / gained, p | strict | no_nn | data-type accuracy | output tokens |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for v, r in got.items():
        cells = []
        for m in his_m:
            w = sum(r[i][m] > base[i][m] for i in ids)
            b = sum(r[i][m] < base[i][m] for i in ids)
            mean = sum(r[i][m] for i in ids) / n
            cells.append(f"{mean:.1f}" + (f" ({w}/{b}, {sign(w, b):.2g})" if v != "base" else ""))
        lost = sum(base[i]["judged"] > r[i]["judged"] for i in ids)
        won = sum(r[i]["judged"] > base[i]["judged"] for i in ids)
        dts = [r[i]["dt"] for i in ids if r[i]["dt"] is not None]
        lines.append(f"| {v} | {' | '.join(cells)} | "
                     f"{sum(r[i]['judged'] for i in ids) / n:.3f} | {lost} / {won}, "
                     f"{mcnemar(lost, won):.2g} | {sum(r[i]['strict'] for i in ids) / n:.3f} | "
                     f"{sum(r[i]['no_nn'] for i in ids) / n:.3f} | {sum(dts) / len(dts):.3f} | "
                     f"{sum(r[i]['tokens_out'] for i in ids) / n:.0f} |")  # fmt: skip
    return lines


if __name__ == "__main__":
    text = "\n".join(["# T108 names from the words of the text (qwen38-27b, tuning)", "", *main(),
                      ""])  # fmt: skip
    OUT.with_suffix(".md").write_text(text)
    print(text)
