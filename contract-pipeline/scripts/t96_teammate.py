"""T96: the teammate's pipeline (github.com/ferdouszislam/text2schema) scored with our judge.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t96_teammate.py [N]
The teammate's code is the repository root, .. (run from contract-pipeline/). Their pipeline:
one call extracts attributes, SQLite types and FDs; one call proposes relations with primary
keys; Python writes CREATE TABLE; their Z3 verifier checks 2NF, 3NF, lossless join and
dependency preservation; rejected proposals go back to the model with the feedback, at most
3 proposals (their default). Their prompts and code run unchanged.
Our side: the model is ours (the client of the contract calls, same model and settings as
final-c5-gepa), so the comparison is about the pipeline, not the model. Their system and user
messages are joined into one user message, because our client sends one message.
The final proposal's CREATE statements (verified or not) are the output; no statements or an
error give no schema (a fail). The report is that of T72 on the tuning split: judged pass of
the frozen rubric judge, strict, no_nn, and a paired exact McNemar test against base
(stored C5-GEPA). Two variants: as-is (their output) and fk (as-is, plus a foreign key
from each column set that has the name of another table's primary key; their SQL has no
foreign keys, and the judge counts each missing reference as WRONG).
N limits the run to the first N items (a smoke test; it writes no file).
"""

import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

import t72_loop as loop
from t30_compile_contract import ITEMS, mcnemar
from t58_conventions import contracts
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.ddl import parse_ddl
from t2s.errors import T2SError
from t2s.model import Inclusion, Schema

REPO = Path("..").resolve()  # the repository root (his code); read only: nothing is written there
sys.dont_write_bytecode = True  # no __pycache__ in the teammate's repo
OUT = Path("results/summaries/t96_teammate")


def ask(messages: list[dict[str, str]]) -> str:
    """Answer their pipeline's chat messages with our cached client (one user message)."""
    from t59_coverage import CLIENT

    prompt = "\n\n".join(m["content"] for m in messages)
    return CLIENT.complete(prompt, "teammate-59b2ccc", "teammate").content


def one(iid: str) -> dict[str, Any]:
    """Run their pipeline on one item; return its status, attempts and final statements."""
    sys.path.insert(0, str(REPO))
    from pipeline.run import run_pipeline  # type: ignore[import-not-found]

    try:
        r = run_pipeline(ITEMS[iid].description, ask)
    except Exception as e:  # noqa: BLE001 (their extraction and model errors: no schema)
        return {"status": f"error: {type(e).__name__}", "attempts": 0, "queries": []}
    return {"status": r["status"], "attempts": len(r["attempts"]),
            "schema": r.get("relational_schema"),
            "queries": r.get("create_queries") or []}  # fmt: skip


def schema(queries: list[str]) -> Schema | None:
    """Return our schema of their CREATE statements; None when there are none."""
    if not queries:
        return None
    try:
        s = parse_ddl(";\n\n".join(q.rstrip(";") for q in queries) + ";")
    except T2SError:
        return None
    return s if s.tables else None


def with_fks(s: Schema | None) -> Schema | None:
    """Return s with a foreign key from each column set that has the name of another table's
    primary key (variant fk: their rule that one name is one attribute, applied to references)."""
    if s is None:
        return None
    pks = {t.name: k.attrs for t in s.tables for k in t.keys if k.primary}
    tables = []
    for t in s.tables:
        cols = {a.name for a in t.attributes}
        incs = [Inclusion(from_table=t.name, from_attrs=ks, to_table=u, to_attrs=ks)
                for u, ks in pks.items() if u != t.name and set(ks) <= cols]  # fmt: skip
        tables.append(t.model_copy(update={"inclusions": [*t.inclusions, *incs]}))
    return Schema(tables=tables)


def score(name: str, made: dict[str, Schema | None]) -> tuple[list[str], dict[str, Any]]:
    """Return the report lines of one variant and its verdicts (judge calls are cached)."""
    ids = list(made)
    with ThreadPoolExecutor(16) as ex:
        got = tqdm(ex.map(lambda i: loop.verdict(i, made[i]), ids), total=len(ids), desc=name)
        res = dict(zip(ids, got, strict=True))
    n = len(res)
    mean = {m: sum(v[m] for v in res.values()) / n for m in ("judged", "strict", "no_nn")}
    fks = sum(len(t.inclusions) for s in made.values() if s for t in s.tables)
    base = json.loads(Path("results/summaries/t72_loop_base.json").read_text())
    lost = sum(base[i]["judged"] > v["judged"] for i, v in res.items())
    won = sum(v["judged"] > base[i]["judged"] for i, v in res.items())
    return [f"| {name} | {mean['judged']:.3f} | {mean['strict']:.3f} | {mean['no_nn']:.3f} | "
            f"{fks} | {lost} / {won} | {mcnemar(lost, won):.4f} |"], res  # fmt: skip


def main(limit: int | None) -> list[str]:
    ids = sorted(contracts(loop.RUN))[:limit]
    with ProcessPoolExecutor(8) as ex:
        runs = dict(zip(ids, tqdm(ex.map(one, ids), total=len(ids), desc="pipeline"), strict=True))
    raw = {i: schema(r["queries"]) for i, r in runs.items()}
    base = json.loads(Path("results/summaries/t72_loop_base.json").read_text())
    n, st = len(ids), Counter(r["status"] for r in runs.values())
    lines = [f"Items {n}; stored C5-GEPA judged pass {sum(base[i]['judged'] for i in ids) / n:.3f}."
             f" No schema: {sum(s is None for s in raw.values())}. Pipeline status: "
             f"{dict(st.most_common())}; schema proposals per item "
             f"{sum(r['attempts'] for r in runs.values()) / n:.2f}.", "",
             "| variant | judged pass | strict | no_nn | foreign keys | lost / gained vs stored "
             "| p |", "|---|---|---|---|---|---|---|"]  # fmt: skip
    out: dict[str, Any] = {"runs": runs}
    for name, made in (("as-is", raw), ("fk", {i: with_fks(s) for i, s in raw.items()})):
        row, out[name] = score(name, made)
        lines += row
    if limit is None:
        OUT.with_suffix(".json").write_text(json.dumps(out, indent=0))
    return lines


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    text = "\n".join([f"# T96 the teammate's pipeline (commit {head}) with our model and judge, "
                      "tuning split", "", *main(limit)])  # fmt: skip
    if limit is None:
        OUT.with_suffix(".md").write_text(text + "\n")
    print(text)
