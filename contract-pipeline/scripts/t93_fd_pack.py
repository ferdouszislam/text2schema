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
  judge    For each unit of the pack: the judge of T75 (t75.confirmed) reads the text and two
           rows that Z3 builds, and confirms the FD when it says FORBIDDEN. The table compares
           its answers with the hand labels. This measures a check with no person.
  gate     As judge, with the evidence gate: one call (prompts/fd_evidence.txt, the judge
           model) must answer FORBIDDEN and give a quote, and the quote must be in the text
           word for word (t2s.judge.quoted, no model). Other answers do not confirm the FD.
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
from t74_disputes import ASK
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.errors import LLMError, LLMResponseError
from t2s.extract import parse_json
from t2s.feedback import table_text
from t2s.judge import quoted
from t2s.llm import load_prompt
from t2s.model import FD, Contract, Instance

PER, SEED, RUN = 15, 93, "final-c5-gepa"
GATE = load_prompt(Path("prompts/fd_evidence.txt"))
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


def sample() -> tuple[list[Unit], list[Unit]]:
    """Return the pool and the sampled units, in the order of the pack."""
    rng, pool = random.Random(SEED), units()
    groups = sorted({u[1] for u in pool})
    by = {g: [u for u in pool if u[1] == g] for g in groups}
    picked = [u for g in groups for u in rng.sample(by[g], min(PER, len(by[g])))]
    rng.shuffle(picked)
    return pool, picked


def judged() -> str:
    """Return the labels against the answer of the judge of T75 for each unit (no person)."""
    got = {r["unit"]: r["label"] for r in map(json.loads, LABELS.read_text().splitlines())}
    c: Counter[tuple[bool, str]] = Counter()
    for n, (iid, _, k, f) in enumerate(tqdm(sample()[1], desc="judge")):
        cols = [a.name for a in k.attributes if a.table == f.table]
        known = [FD(table=f.table, lhs=x.attrs, rhs=cols) for x in k.keys if x.table == f.table]
        c[t75.confirmed(iid, cols, known, f), got[f"{iid}#{n}"]] += 1
    lines = ["# T93 the judge of T75 against the hand labels (60 units, tuning split)", "",
             "| judge | label TRUE | label FALSE | label UNCLEAR |",
             "|---|---|---|---|"]  # fmt: skip
    for said, name in ((True, "confirms the FD"), (False, "does not confirm")):
        lines.append(f"| {name} | " + " | ".join(str(c[said, x]) for x in
                                                  ("TRUE", "FALSE", "UNCLEAR")) + " |")  # fmt: skip
    return "\n".join([*lines, ""])


def gated() -> str:
    """Return the labels against the evidence gate: FORBIDDEN with a quote that is in the text."""
    got = {r["unit"]: r["label"] for r in map(json.loads, LABELS.read_text().splitlines())}
    c: Counter[tuple[str, str]] = Counter()
    for n, (iid, _, k, f) in enumerate(tqdm(sample()[1], desc="gate")):
        text = ITEMS[iid].description
        try:
            said = parse_json(ASK.complete(GATE[1].format(description=text, data=rows(k, f)),
                                           GATE[0], "judge").content)  # fmt: skip
        except (LLMError, LLMResponseError, ValueError):
            said = {}
        row = "does not confirm"
        if said.get("verdict") == "FORBIDDEN":
            ok = quoted(text, str(said.get("quote", "")))
            row = "confirms, quote in the text" if ok else "confirms, quote not in the text"
        c[row, got[f"{iid}#{n}"]] += 1
    lines = [
        "# T93 the evidence gate against the hand labels (60 units, tuning split)",
        "",
        "| gate | label TRUE | label FALSE | label UNCLEAR |",
        "|---|---|---|---|",
    ]
    for row in ("confirms, quote in the text", "confirms, quote not in the text",
                "does not confirm"):  # fmt: skip
        lines.append(f"| {row} | " + " | ".join(str(c[row, x]) for x in
                                                 ("TRUE", "FALSE", "UNCLEAR")) + " |")  # fmt: skip
    return "\n".join([*lines, "", "Only the first row passes the gate.", ""])


def pack() -> str:
    pool, picked = sample()
    groups = sorted({u[1] for u in pool})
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
    text = {"pack": pack, "summary": summary, "judge": judged, "gate": gated}[name]()
    Path(f"results/summaries/t93_fd_{name}.md").write_text(text)
    print(text[:3000])
