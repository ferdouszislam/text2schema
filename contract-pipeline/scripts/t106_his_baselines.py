"""T106: baselines from the saved run of Ferdous Islam's pipeline: one-shot and Bernstein.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t106_his_baselines.py
The run is his own (../teammate-text2schema/pipeline/results/qwen3.8-27b-q8_0, read only):
qwen3.8-27b-q8_0 on Ollama, thinking off, all 375 items of the cleaned gold, at most 10
schema proposals. This script makes no pipeline call; it reads his CSV. Each item gives:
  oneshot     his first schema proposal (iteration 1): his extraction call, one schema call,
              his CREATE statements. No verifier feedback.
  oneshot+fk  oneshot, plus a foreign key from each column set that has the name of another
              table's primary key (t96.with_fks; his SQL has no foreign keys).
  bernstein   his extraction call only (attributes, SQLite types, FDs), then Bernstein's 3NF
              synthesis (t2s.baselines.bernstein, no model call). A relation that holds the key
              of another relation gets a foreign key to it. A relation takes the name of the
              oneshot relation with the same primary key, else R<n>_<key>.
  his final   the last proposal of his full loop (verified or not), for reference.
Our side, on the same items: ours (C5-GEPA), the stored designs (qwen35-122b on the Aleph
gateway); and, with his model, the schemas that T104 recorded on Vulcan
(results/summaries/t104_latency_vulcan*.jsonl, qwen3.8:27b-q8_0 on Ollama, thinking off):
  ours 27b     one contract call (the GEPA prompt), compile.
  ours+nf 27b  ours 27b, then the normal-form loop of t2s.nf_loop (his extraction call, his
              verifier, guarded revisions): our best combined pipeline.
Scores, on the cleaned gold: judged pass of the frozen rubric judge (T72), strict, no_nn,
data-type accuracy (RSchema metric, exact names), and a paired McNemar test against our stored
C5-GEPA designs on the same items. Model calls and seconds per item are from his CSV (his
hardware), counted up to the step that gives the variant's schema.
"""

import csv
import json
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import t72_loop as loop
from t30_compile_contract import ITEMS, mcnemar
from t57_z3_value import NONE
from t96_teammate import REPO, schema, with_fks
from t98_cleaned_gold import cleaned
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.baselines.bernstein import synthesize
from t2s.ddl import canonical_type
from t2s.eval.rschema_metric import rschema_scores
from t2s.model import Attribute, Schema

RUN = REPO / "pipeline/results/qwen3.8-27b-q8_0/results.csv"
OUT = Path("results/summaries/t106_his_baselines")
_FD = re.compile(r"^\s*\[([^\]]*)\]\s*->\s*\[([^\]]*)\]\s*$")
_REL = re.compile(r"^\s*(\w+)\s*\((.*)\)\s*$")


def rows() -> dict[str, list[dict[str, str]]]:
    """Return the CSV rows of each item, in file order."""
    csv.field_size_limit(sys.maxsize)
    out: dict[str, list[dict[str, str]]] = {}
    with RUN.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["spec_id"], []).append(r)
    return out


def _names(text: str) -> list[str]:
    return [x.strip() for x in text.split(",") if x.strip()]


def _dtype(t: str) -> str:
    import sqlglot.expressions as exp

    try:
        return canonical_type(exp.DataType.build(t, dialect="sqlite"))
    except (ValueError, TypeError, exp.ParseError):  # type: ignore[attr-defined]
        return "text"


def _keys(relational: str) -> dict[frozenset[str], str]:
    """Return the table name of each primary key in a relational schema of his format."""
    out = {}
    for line in relational.splitlines():
        m = _REL.match(line)
        if m:
            key = re.findall(r"<u>\s*(\w+)\s*</u>", m[2])
            out.setdefault(frozenset(f"r.{k}" for k in key), m[1])
    return out


def bernstein(rs: list[dict[str, str]]) -> Schema | None:
    """Return Bernstein's schema of his extracted attributes, types and FDs."""
    ext = rs[0]
    try:
        types = json.loads(ext["attribute_types"] or "{}")
        deps = json.loads(ext["functional_dependencies"] or "[]")
    except ValueError:
        return None
    if ext["stage"] != "extraction" or not isinstance(types, dict) or not types:
        return None
    attrs = [Attribute(table="r", name=n, dtype=_dtype(str(t))) for n, t in types.items()]
    fds = []
    for d in deps:
        m = _FD.match(str(d))
        if m and set(_names(m[1])) | set(_names(m[2])) <= set(types):
            fds.append((frozenset(f"r.{x}" for x in _names(m[1])),
                        frozenset(f"r.{x}" for x in _names(m[2]))))  # fmt: skip
    first = next((r for r in rs if r["stage"] == "schema"), None)
    return synthesize(attrs, fds, _keys(first["relational_schema"]) if first else None)


def _queries(r: dict[str, str] | None) -> list[str]:
    try:
        return list(json.loads(r["create_queries"])) if r and r["create_queries"] else []
    except ValueError:
        return []


def _cost(rs: list[dict[str, str]], upto: int | None) -> tuple[int, float]:
    """Return the model calls and model seconds of the extraction and the first upto proposals."""
    used = [r for r in rs if r["stage"] == "extraction" or
            (upto is None or int(r["iteration"] or 0) <= upto)]  # fmt: skip
    calls = [r for r in used if r["llm_seconds"]]
    return len(calls), sum(float(r["llm_seconds"]) for r in calls)


def made() -> tuple[dict[str, dict[str, Schema | None]], dict[str, dict[str, tuple[int, float]]]]:
    by = rows()
    schemas: dict[str, dict[str, Schema | None]] = {k: {} for k in
                                                    ("oneshot", "oneshot+fk", "bernstein",
                                                     "his final")}  # fmt: skip
    cost: dict[str, dict[str, tuple[int, float]]] = {k: {} for k in schemas}
    for iid, rs in tqdm(by.items(), desc="schemas"):
        props = [r for r in rs if r["stage"] == "schema"]
        one = schema(_queries(props[0] if props else None))
        schemas["oneshot"][iid], schemas["oneshot+fk"][iid] = one, with_fks(one)
        schemas["bernstein"][iid] = bernstein(rs)
        schemas["his final"][iid] = schema(_queries(props[-1] if props else None))
        for k, upto in (("oneshot", 1), ("oneshot+fk", 1), ("bernstein", 0), ("his final", None)):
            cost[k][iid] = _cost(rs, upto)
    return schemas, cost


def t104() -> tuple[dict[str, dict[str, Schema | None]], dict[str, dict[str, tuple[int, float]]]]:
    """Return the schemas and the model cost of ours and ours+nf in the T104 Vulcan run."""
    schemas: dict[str, dict[str, Schema | None]] = {}
    cost: dict[str, dict[str, tuple[int, float]]] = {}
    for f in sorted(Path("results/summaries").glob("t104_latency_vulcan*.jsonl")):
        for r in map(json.loads, f.read_text().splitlines()):
            if r["pipeline"] not in ("ours", "ours+nf"):
                continue
            k, iid = f"{r['pipeline']} 27b", r["unit"].split("#")[0]
            schemas.setdefault(k, {})[iid] = schema(r["ddl"].split(";\n\n")) if r["ddl"] else None
            llm = [x for x in r["stages"] if x["kind"] == "llm"]
            cost.setdefault(k, {})[iid] = (len(llm), sum(x.get("call_s", 0.0) for x in llm))
    return schemas, cost


def ours(ids: list[str]) -> dict[str, Schema | None]:
    """Return our stored C5-GEPA designs (tuning and held-out) for the items."""
    got: dict[str, Schema | None] = {}
    for held in (False, True):
        loop.HELD_OUT = held
        got |= loop.make("base")
    return {i: got.get(i) for i in ids}


def judge(m: dict[str, Schema | None], desc: str) -> dict[str, dict[str, Any]]:
    with ThreadPoolExecutor(16) as ex:
        got = tqdm(ex.map(lambda i: loop.verdict(i, m[i]), m), total=len(m), desc=desc)
        return dict(zip(m, got, strict=True))


def main() -> list[str]:
    new = cleaned()
    ITEMS.update({i: new[i] for i in new if new[i].gold_schema != ITEMS[i].gold_schema})
    schemas, cost = made()
    s27, c27 = t104()
    schemas, cost = s27 | schemas, c27 | cost
    ids = sorted(i for i in schemas["oneshot"] if i in new)
    assert all(set(ids) <= set(v) for v in schemas.values())
    res = {"ours (C5-GEPA)": judge(ours(ids), "ours")}
    res |= {k: judge({i: v[i] for i in ids}, k) for k, v in schemas.items()}
    every = {"ours (C5-GEPA)": ours(ids), **schemas}
    base = res["ours (C5-GEPA)"]
    lines = [f"His run: {RUN.relative_to(REPO)} (commit in the title). Items {len(ids)}.", "",
             "| pipeline | no schema | judged pass | strict | no_nn | data-type accuracy | "
             "foreign keys | lost / gained vs ours | p | model calls per item | model s per "
             "item (his run) |", "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for k, r in res.items():
        n = len(ids)
        mean = {m: sum(r[i][m] for i in ids) / n for m in ("judged", "strict", "no_nn")}
        sch = every[k]
        dt = [rschema_scores(sch[i], ITEMS[i].gold_schema, NONE)["dt_acc"] for i in ids if sch[i]]
        fks = sum(len(t.inclusions) for i in ids if sch[i] for t in sch[i].tables)  # type: ignore[union-attr]
        lost = sum(base[i]["judged"] > r[i]["judged"] for i in ids)
        won = sum(r[i]["judged"] > base[i]["judged"] for i in ids)
        c = cost.get(k)
        calls = f"{sum(c[i][0] for i in ids) / n:.2f}" if c else "1.00"
        secs = f"{sum(c[i][1] for i in ids) / n:.1f}" if c else "n/a"
        lines.append(f"| {k} | {sum(sch[i] is None for i in ids)} | {mean['judged']:.3f} | "
                     f"{mean['strict']:.3f} | {mean['no_nn']:.3f} | {sum(dt) / len(dt):.3f} | "
                     f"{fks} | {lost} / {won} | {mcnemar(lost, won):.4f} | {calls} | "
                     f"{secs} |")  # fmt: skip
    status = Counter(rs[-1]["status"] for rs in rows().values())
    lines += ["", f"His final status: {dict(status.most_common())}.",
              "Model seconds: his rows are his run's llm_seconds (his hardware); the 27b rows "
              "of ours are T104 on Vulcan (one L40S); C5-GEPA is the stored run (shared "
              "gateway, no time).",
              ""]  # fmt: skip
    OUT.with_suffix(".json").write_text(json.dumps(res, indent=0))
    return lines


if __name__ == "__main__":
    import subprocess

    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    text = "\n".join([f"# T106 baselines from his saved run (commit {head}): one-shot and "
                      "Bernstein, cleaned gold, 375 items", "", *main()])  # fmt: skip
    OUT.with_suffix(".md").write_text(text + "\n")
    print(text)
