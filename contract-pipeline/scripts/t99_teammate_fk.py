"""T99: the teammate's pipeline (T96) with foreign keys asked for in its table prompt.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t99_teammate_fk.py [N]
Their repo is read only. The one change is the table prompt: prompts/teammate_schema_fk.txt is
their generate_relational_schema_prompt.txt, where the rule "Output only the declarations,
without ... foreign key annotations" becomes: write the declarations, then a line
"References:" and one line per foreign key, Relation.Column -> Relation.Key_Column (their two
examples get such a section). The extraction prompt, the verifier, the loop and the SQL writer
are theirs, unchanged. Their parser reads only declarations, so our model adapter cuts the
References section off each answer before their pipeline reads it, and keeps the section of
the last answer (the final proposal). A reference becomes a foreign key in the final schema
when both columns exist and the target column is in the target table's primary key.
Model, settings and report as in T96 (judged pass against stored C5-GEPA on tuning).
"""

import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import t72_loop as loop
from t30_compile_contract import ITEMS
from t58_conventions import contracts
from t96_teammate import REPO, ask, schema, score
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.model import Inclusion, Schema

PROMPT = Path("prompts/teammate_schema_fk.txt").read_text(encoding="utf-8")
OUT = Path("results/summaries/t99_teammate_fk")
_REF = re.compile(r"^\s*(\w+)\.(\w+)\s*->\s*(\w+)\.(\w+)\s*$")
LAST: list[tuple[str, ...]] = []  # the references of the last answer (one process)


def ask_fk(messages: list[dict[str, str]]) -> str:
    """Answer with our client; cut off and keep the References section of the answer."""
    text = ask(messages)
    parts = re.split(r"(?im)^\s*References:\s*$", text, maxsplit=1)
    if len(parts) == 1:
        return text
    LAST[:] = [m.groups() for x in parts[1].splitlines() if (m := _REF.match(x))]
    return parts[0].rstrip()


def one(iid: str) -> dict[str, Any]:
    """Run their pipeline with the changed table prompt on one item."""
    sys.path.insert(0, str(REPO))
    from pipeline.run import run_pipeline  # type: ignore[import-not-found]

    LAST.clear()
    try:
        r = run_pipeline(ITEMS[iid].description, ask_fk, schema_prompt=PROMPT)
    except Exception as e:  # noqa: BLE001 (their extraction and model errors: no schema)
        return {"status": f"error: {type(e).__name__}", "attempts": 0, "queries": [], "refs": []}
    return {"status": r["status"], "attempts": len(r["attempts"]),
            "schema": r.get("relational_schema"), "queries": r.get("create_queries") or [],
            "refs": [list(x) for x in LAST]}  # fmt: skip


def with_refs(s: Schema | None, refs: list[list[str]]) -> tuple[Schema | None, int]:
    """Return s with the stated references as foreign keys, and how many were kept."""
    if s is None:
        return None, 0
    low = {t.name.lower(): t for t in s.tables}
    add: dict[str, list[Inclusion]] = {}
    for a, x, b, y in refs:
        src, dst = low.get(a.lower()), low.get(b.lower())
        if not src or not dst or src is dst:
            continue
        col = next((c.name for c in src.attributes if c.name.lower() == x.lower()), None)
        key = next((k for k in dst.keys if k.primary and len(k.attrs) == 1
                    and k.attrs[0].lower() == y.lower()), None)  # fmt: skip
        if col and key:
            inc = Inclusion(from_table=src.name, from_attrs=[col], to_table=dst.name,
                            to_attrs=key.attrs)  # fmt: skip
            add.setdefault(src.name, []).append(inc)
    tables = [t.model_copy(update={"inclusions": [*t.inclusions, *add.get(t.name, [])]})
              for t in s.tables]  # fmt: skip
    return Schema(tables=tables), sum(len(v) for v in add.values())


def main(limit: int | None) -> list[str]:
    ids = sorted(contracts(loop.RUN))[:limit]
    with ProcessPoolExecutor(8) as ex:
        runs = dict(zip(ids, tqdm(ex.map(one, ids), total=len(ids), desc="pipeline"), strict=True))
    made, kept = {}, 0
    for i, r in runs.items():
        made[i], k = with_refs(schema(r["queries"]), r["refs"])
        kept += k
    stated = sum(len(r["refs"]) for r in runs.values())
    status: dict[str, int] = {}
    for r in runs.values():
        status[r["status"]] = status.get(r["status"], 0) + 1
    lines = [f"Items {len(ids)}. Pipeline status: {status}. References stated in the final "
             f"answers: {stated}; kept as foreign keys: {kept}.", "",
             "| variant | judged pass | strict | no_nn | foreign keys | lost / gained vs stored "
             "| p |", "|---|---|---|---|---|---|---|"]  # fmt: skip
    row, res = score("prompt-fk", made)
    if limit is None:
        OUT.with_suffix(".json").write_text(json.dumps({"runs": runs, "verdicts": res}, indent=0))
    return [*lines, *row]


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    text = "\n".join(["# T99 the teammate's pipeline with foreign keys in its table prompt, "
                      "tuning split", "", *main(limit)])  # fmt: skip
    if limit is None:
        OUT.with_suffix(".md").write_text(text + "\n")
    print(text)
