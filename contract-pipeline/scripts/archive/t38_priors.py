"""T38: attribute P/R/F1 per contract set, and convention priors (columns added by rule).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t38_priors.py
Priors: a person-like table (user, customer, employee, ...) gets phone, email, gender, and
address when missing; every table gets create_time when it has no time or date column.
Extra columns do not lower gold pass, so the table reports attribute precision next to it.
"""

import json
from pathlib import Path

from attr_prf import attr_prf
from t30_compile_contract import EMBED, compile_contract
from t35_fewshot import ITEMS, scores

from t2s.model import Attribute, Contract

PERSON = ("user", "customer", "employee", "staff", "member", "student", "teacher", "patient")
PERSON += ("doctor", "person", "reader", "client", "worker", "manager", "admin", "tenant")
CONTACT = (("phone", "text"), ("email", "text"), ("gender", "text"), ("address", "text"))


def priors(c: Contract) -> Contract:
    attrs = list(c.attributes)
    for t in dict.fromkeys(a.table for a in c.attributes):
        names = {a.name.lower() for a in attrs if a.table == t}
        add = [(n, d) for n, d in CONTACT if any(p in t.lower() for p in PERSON)
               and not any(n in x for x in names)]  # fmt: skip
        if not any("time" in x or "date" in x for x in names):
            add.append(("create_time", "date"))
        attrs += [Attribute(table=t, name=n, dtype=d) for n, d in add]  # type: ignore[arg-type]
    return c.model_copy(update={"attributes": attrs})


def sets() -> dict[str, list[Contract | None]]:
    recs = {json.loads(ln)["item_id"]: json.loads(ln) for ln in
            Path("results/tune-base.items.jsonl").read_text().splitlines()}  # fmt: skip
    base = [Contract.model_validate(c) if (c := recs.get(it.item_id, {}).get("contract")) else None
            for it in ITEMS]  # fmt: skip
    few = [Contract.model_validate(c) if c else None
           for c in json.loads(Path("results/t35_fewshot_contracts.json").read_text())]  # fmt: skip
    return {"base": base, "base + priors": [priors(c) if c else None for c in base],
            "few-shot": few}  # fmt: skip


def report(rows: dict[str, list[Contract | None]], title: str) -> str:
    lines = [f"# {title}", "",
             "| contracts | attr P | attr R | attr F1 | table acc | full content | no_nn content |",
             "|---|---|---|---|---|---|---|"]  # fmt: skip
    for k, cs in rows.items():
        m = [list(attr_prf(compile_contract(c), it.gold_schema, EMBED)) if c else [0.0] * 4
             for c, it in zip(cs, ITEMS, strict=True)]  # fmt: skip
        s = [scores(c, i) for i, c in enumerate(cs)]
        cols = [sum(r[j] for r in m) / len(m) for j in range(4)]
        cols += [sum(r[3] for r in s) / len(s), sum(r[2] for r in s) / len(s)]
        lines.append(f"| {k} | " + " | ".join(f"{x:.3f}" for x in cols) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    text = report(sets(), "T38 attribute P/R/F1 and convention priors (tuning split, compiled)")
    Path("results/summaries/t38_priors.md").write_text(text)
    print(text)
