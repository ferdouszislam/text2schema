"""T27: two formal checks in the contract layer, on cached results (no new LLM calls).

Run: source scripts/env.sh && uv run python scripts/t27_contract_fv.py

B. Implied keys. For each LLM contract (final-c2_f2), the attribute closure under its FDs and
   keys finds left-hand sides that determine every column of their table. Those are keys that
   the model did not list. Report how many of them match a gold key.
A. Entailment support. For each item of the vote-5 runs, the 5 stage-2 samples share the
   stage-1 attributes. Z3 decides, per rule of the union, how many samples imply it (bounded
   check, k=3). Report rule precision against gold by support.
Writes results/summaries/t27_contract_fv.md.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

from t2s.align import align, project_with_drops
from t2s.config import load_settings
from t2s.data import rschema
from t2s.errors import LLMResponseError
from t2s.eval.metrics import _norm
from t2s.extract import parse_json, validate_contract
from t2s.gold import gold_contract
from t2s.llm import LLMClient
from t2s.loop import contract_tables
from t2s.model import FD, Contract, Inclusion, Key, NotNull, Schema
from t2s.verify.check import check_contracts

S = load_settings()
ITEMS = {i.item_id: i for i in rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl")}
EMBED = LLMClient(S).embed
SEP = "\n\n----\n\n"
OUT = Path("results/summaries/t27_contract_fv.md")


def records(run: str) -> list[dict[str, object]]:
    d = json.loads(Path(f"results/{run}.json").read_text())
    return d.get("items") or next(v for v in d.values() if isinstance(v, list))  # type: ignore[no-any-return]


def closure(attrs: set[str], fds: list[tuple[set[str], set[str]]]) -> set[str]:
    """Return the attribute closure of attrs under the FDs."""
    out, grew = set(attrs), True
    while grew:
        grew = False
        for lhs, rhs in fds:
            if lhs <= out and not rhs <= out:
                out |= rhs
                grew = True
    return out


def implied_keys(c: Contract) -> list[Key]:
    """Return minimal keys that the FDs and keys imply and that no declared key is part of."""
    out = []
    for t in {a.table for a in c.attributes}:
        cols = {a.name for a in c.attributes if a.table == t}
        keys = [set(k.attrs) for k in c.keys if k.table == t]
        fds = [(set(f.lhs), set(f.rhs)) for f in c.fds if f.table == t]
        fds += [(k, cols) for k in keys]
        for lhs, _ in fds:
            if closure(lhs, fds) < cols or any(k <= lhs for k in keys):
                continue
            mini = set(lhs)
            for a in sorted(lhs):
                if len(mini) > 1 and closure(mini - {a}, fds) >= cols:
                    mini.discard(a)
            if all(set(k.attrs) != mini for k in out if k.table == t):
                out.append(Key(table=t, attrs=sorted(mini), primary=False))
    return out


def gold_hits(c: Contract, gold: Schema, rules: list[Key | Inclusion | NotNull]) -> list[bool]:
    """Return, per rule, True when the rule equals a gold rule after alignment to gold names."""
    al = align(contract_tables(c), gold, EMBED)
    from t2s.model import Alignment

    flipped = Alignment(pairs=[(g, p) for p, g in al.pairs], extra=al.missing, missing=al.extra)
    gold_c = {_norm(g) for g in gold_contract(gold).constraints()}
    out = []
    for r in rules:
        one = Contract(attributes=c.attributes, source="llm", **_field(r))
        renamed, _ = project_with_drops(one, flipped, gold)
        out.append(any(_norm(x) in gold_c for x in renamed.constraints()))
    return out


def _field(r: Key | FD | Inclusion | NotNull) -> dict[str, list[Key | FD | Inclusion | NotNull]]:
    name = {"Key": "keys", "FD": "fds", "Inclusion": "inclusions", "NotNull": "not_nulls"}
    return {name[type(r).__name__]: [r]}


def part_b() -> list[str]:
    n_items = n_new = n_hit = n_items_new = 0
    for x in records("final-c2_f2"):
        raw = x.get("contract")
        if not raw:
            continue
        c = Contract.model_validate(raw)
        new = implied_keys(c)
        n_items += 1
        if new:
            n_items_new += 1
            n_new += len(new)
            n_hit += sum(gold_hits(c, ITEMS[str(x["item_id"])].gold_schema, list(new)))
    return ["## B. Keys implied by the contract's FDs (final-c2_f2 contracts)", "",
            f"- contracts: {n_items}; with at least one implied, unlisted key: {n_items_new}",
            f"- implied keys: {n_new}; equal to a gold key: {n_hit}", ""]  # fmt: skip


def samples(x: dict[str, object]) -> list[Contract]:
    """Return the parsed stage-2 samples of one vote-5 record, on the stage-1 attributes."""
    parts = str((x.get("extraction") or {}).get("response", "")).split(SEP)  # type: ignore[union-attr]
    try:
        er = parse_json(parts[0])
    except LLMResponseError:
        return []
    out = []
    for p in parts[1:]:
        try:
            out.append(validate_contract({"attributes": er["attributes"], **parse_json(p)})[0])
        except (LLMResponseError, KeyError, TypeError, ValueError):
            continue
    return out


def support(ss: list[Contract]) -> tuple[Contract, Counter[int]]:
    """Return the union contract and, per union rule index, how many samples imply it."""
    uniq: list[Key | FD | Inclusion | NotNull] = []
    for s in ss:
        uniq += [c for c in s.constraints() if c not in uniq]
    union = Contract(attributes=ss[0].attributes, source="llm",
                     **{f: [c for c in uniq if _field(c).keys() == {f}]
                        for f in ("keys", "fds", "inclusions", "not_nulls")})  # fmt: skip
    rules = union.constraints()
    count: Counter[int] = Counter()
    for s in ss:
        weak = {json.dumps(v.constraint.model_dump(), sort_keys=True)
                for v in check_contracts(s, union, 3, S.solver_timeout_s).violations
                if v.direction == "too_weak"}  # fmt: skip
        for i, r in enumerate(rules):
            if json.dumps(r.model_dump(), sort_keys=True) not in weak:
                count[i] += 1
    return union, count


def part_a() -> list[str]:
    table: dict[tuple[str, int], list[int]] = defaultdict(lambda: [0, 0])
    n = 0
    for run in ("tune-t4-vote5", "heldout-t4"):
        for x in records(run):
            ss = samples(x)
            if len(ss) < 2:
                continue
            n += 1
            union, count = support(ss)
            rules = [r for r in union.constraints() if not isinstance(r, FD)]
            idx = [i for i, r in enumerate(union.constraints()) if not isinstance(r, FD)]
            hits = gold_hits(union, ITEMS[str(x["item_id"])].gold_schema, rules)  # type: ignore[arg-type]
            for r, i, h in zip(rules, idx, hits, strict=True):
                cell = table[(type(r).__name__, count[i])]
                cell[0] += 1
                cell[1] += h
    lines = ["## A. Rule precision by entailment support (vote-5 samples, Z3, k=3)", "",
             f"Items: {n}. Support = samples (of up to 5) that imply the rule.", "",
             "| type | support | rules | in gold | precision |",
             "|---|---|---|---|---|"]  # fmt: skip
    for (t, k), (m, h) in sorted(table.items()):
        lines.append(f"| {t} | {k} | {m} | {h} | {h / m:.2f} |")
    return [*lines, ""]


if __name__ == "__main__":
    text = "\n".join(["# T27 contract-layer formal checks", "", *part_b(), *part_a()])
    OUT.write_text(text)
    print(text)
