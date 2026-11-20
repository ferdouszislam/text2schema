"""T93: a pack to label the FDs that the model lists (the input of T91 and T92), and its summary.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t93_fd_pack.py pack
     PYTHONPATH=scripts uv run python scripts/t93_fd_pack.py summary
  pack     The FDs that the model lists (t75.listed; answers are cached) on the gold schema and
           on the stored C5-GEPA schema of each tuning item, one unit for each right column.
           The sample has PER units (seed SEED) from each of four groups: gold or base, kept
           or removed by the name filter of T91. The pack does not show the group, so the
           labels cannot follow it; the groups go to data/audit/t93_key.json. Each unit shows
           the text, the schema, the FD and two rows that break it (equal in the left columns,
           different in all other columns, so each key of the table holds).
  summary  The precision of the FD list in each group, from data/audit/t93_labels.jsonl
           (no LLM calls). An UNCLEAR unit is counted apart and is not in the precision.
Labels, one line per unit: {"unit": ..., "label": ...}
  TRUE     the text (or plain knowledge of the domain) says that the two rows cannot both exist
  FALSE    the two rows can both exist
  UNCLEAR  the text does not decide it
"""

import json
import random
import sys
from collections import Counter
from pathlib import Path

import t75_normal as t75
import t91_normal as t91
from t30_compile_contract import ITEMS
from t50_audit_pack import show
from t58_conventions import contracts

from t2s.compile import compile_contract
from t2s.feedback import table_text
from t2s.model import FD, Contract, Instance

PER, SEED, RUN = 15, 93, "final-c5-gepa"
LABELS, KEY = Path("data/audit/t93_labels.jsonl"), Path("data/audit/t93_key.json")
Unit = tuple[str, str, Contract, FD]  # item, group, contract, FD with one right column


def units() -> list[Unit]:
    """Return each listed FD of the tuning split, one unit for each right column."""
    out: list[Unit] = []
    for iid, k in sorted(contracts(RUN).items()):
        gold = ITEMS[iid].gold_schema.as_contract(source="gold")
        for src, c in (("gold", gold), ("base", k)):
            if c is None:
                continue
            for f in t75.listed(iid, c):
                for a in f.rhs:
                    g = f.model_copy(update={"rhs": [a]})
                    out.append((iid, f"{src}, {'kept' if t91.named(c, g) else 'removed'}", c, g))
    return out


def rows(c: Contract, f: FD) -> str:
    """Return two rows of the table of f: equal in the left columns, different in the others."""
    cols = [a.name for a in c.attributes if a.table == f.table]
    two = [{a: 1 if a in f.lhs else n for a in cols} for n in (1, 2)]
    return table_text(Instance(rows={f.table: two}), f.table)


def pack() -> str:
    rng, pool = random.Random(SEED), units()
    groups = sorted({u[1] for u in pool})
    by = {g: [u for u in pool if u[1] == g] for g in groups}
    picked = [u for g in groups for u in rng.sample(by[g], min(PER, len(by[g])))]
    rng.shuffle(picked)
    out = [f"# T93 pack: {len(picked)} FDs from the tuning split, seed {SEED}", "",
           "Units in the pool: " + ", ".join(f"{g} {sum(u[1] == g for u in pool)}"
                                              for g in groups) + ".", ""]  # fmt: skip
    key = {}
    for n, (iid, g, c, f) in enumerate(picked):
        unit = f"{iid}#{n}"
        key[unit] = g
        out += [f"## {unit}", "", ITEMS[iid].description, "", "Schema:",
                *show(compile_contract(c)), "",
                f"FD in {f.table}: {', '.join(f.lhs)} -> {f.rhs[0]}", "",
                "Can these two rows both exist?", "", "```", rows(c, f), "```", ""]  # fmt: skip
    KEY.write_text(json.dumps(key, indent=0))
    if not LABELS.exists():
        LABELS.write_text("".join(json.dumps({"unit": u, "label": ""}) + "\n" for u in key))
    return "\n".join(out)


def summary() -> str:
    key = json.loads(KEY.read_text())
    got = {r["unit"]: r["label"] for r in map(json.loads, LABELS.read_text().splitlines())}
    lines = [f"# T93 hand labels of the listed FDs ({len(got)} units, tuning split)", "",
             "| group | TRUE | FALSE | UNCLEAR | precision (TRUE / (TRUE + FALSE)) |",
             "|---|---|---|---|---|"]  # fmt: skip
    for g in sorted(set(key.values())):
        c = Counter(got[u] for u in key if key[u] == g)
        n = c["TRUE"] + c["FALSE"]
        lines.append(f"| {g} | {c['TRUE']} | {c['FALSE']} | {c['UNCLEAR']} | "
                     f"{c['TRUE'] / n if n else float('nan'):.2f} |")  # fmt: skip
    return "\n".join([*lines, ""])


if __name__ == "__main__":
    name = sys.argv[1]
    text = pack() if name == "pack" else summary()
    Path(f"results/summaries/t93_fd_{name}.md").write_text(text)
    print(text[:3000])
