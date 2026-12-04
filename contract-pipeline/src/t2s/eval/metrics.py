"""Per-item metrics against the gold item (brief section 4.11, paper section 4).

Match to gold: table F1, attribute F1, exact match, PK and FK accuracy, type accuracy, after
the Text2Schema rules (paper section 5.3): attribute F1, PK, and FK scores are per gold table,
0 for a gold table with no match, and averaged over gold tables. FK accuracy compares FK
contents, as the paper states, not only the FK count, as the released evaluate.py does.

Contract satisfaction: the two-sided check of the final schema against the gold contract.
A schema that SQLite cannot build fails. The full pass also needs every gold attribute
matched, so that a schema cannot pass by leaving out tables or columns.
Extraction: precision and recall of LLM constraints against the gold contract.
"""

from collections import Counter
from typing import Any

from t2s.align import Embed, align, project_with_drops, restrict
from t2s.data.rschema import Item
from t2s.eval.sqlite_check import as_schema, ddl_error, sqlite_check
from t2s.gold import gold_contract
from t2s.loop import contract_tables
from t2s.model import FD, Alignment, Constraint, Contract, Inclusion, ItemRecord, Key, Schema
from t2s.verify.check import check_contracts

TYPES = ("Key", "FD", "Inclusion", "NotNull")


def _f1(p: float, r: float) -> float:
    return 2 * p * r / (p + r) if p + r else 0.0


def _prf(n_match: int, n_pred: int, n_gold: int) -> tuple[float, float, float]:
    p = n_match / n_pred if n_pred else 0.0
    r = n_match / n_gold if n_gold else 0.0
    return p, r, _f1(p, r)


def match_metrics(gen: Schema, gold: Schema, al: Alignment) -> dict[str, float]:
    """Return the Text2Schema match metrics of a generated schema against the gold schema.

    Args:
        gen: The generated schema.
        gold: The gold schema.
        al: The attribute alignment from align(gen, gold).

    Returns:
        table_f1, table_acc, attr_f1, attr_acc, pk_acc, fk_acc, type_acc, and coverage:
        matched gold attributes over all gold attributes. Only matched ones are checked.
    """
    to_gen = {g: p for p, g in al.pairs}
    tmap = {g.split(".")[0]: p.split(".")[0] for p, g in al.pairs}
    _, _, table_f1 = _prf(len(tmap), len(gen.tables), len(gold.tables))
    gen_t = {t.name: t for t in gen.tables}
    attr_f1s, pk, fk = [], [], []
    for gt in gold.tables:
        pt = gen_t.get(tmap.get(gt.name, ""))
        if pt is None:
            attr_f1s.append(0.0)
            pk.append(0.0)
            fk.append(0.0)
            continue
        n = sum(1 for a in gt.attributes if a.qname in to_gen)
        attr_f1s.append(_prf(n, len(pt.attributes), len(gt.attributes))[2])
        pk.append(float(_pk(gt.keys, to_gen) == _pk(pt.keys, None)))
        fk.append(float(_fks(gt.inclusions, to_gen) == _fks(pt.inclusions, None)))
    gold_attrs = gold.attributes()
    by_q = {a.qname: a for a in gen.attributes()}
    typed = sum(
        1 for a in gold_attrs if a.qname in to_gen and by_q[to_gen[a.qname]].dtype == a.dtype
    )
    n_gold = max(len(gold.tables), 1)
    return {
        "table_f1": table_f1,
        "table_acc": float(table_f1 == 1.0),
        "attr_f1": sum(attr_f1s) / n_gold,
        "attr_acc": sum(f == 1.0 for f in attr_f1s) / n_gold,
        "pk_acc": sum(pk) / n_gold,
        "fk_acc": sum(fk) / n_gold,
        "type_acc": typed / max(len(gold_attrs), 1),
        "coverage": len(al.pairs) / max(len(gold_attrs), 1),
    }


def _pk(keys: list[Key], rename: dict[str, str] | None) -> frozenset[str]:
    attrs = next((k for k in keys if k.primary), None)
    if attrs is None:
        return frozenset()
    names = [f"{attrs.table}.{a}" for a in attrs.attrs]
    return frozenset(rename.get(n, f"?{n}") if rename else n for n in names)


def _fks(incs: list[Inclusion], rename: dict[str, str] | None) -> frozenset[tuple[str, ...]]:
    out = set()
    for i in incs:
        names = [f"{i.from_table}.{a}" for a in i.from_attrs] + [
            f"{i.to_table}.{a}" for a in i.to_attrs
        ]
        out.add(tuple(rename.get(n, f"?{n}") if rename else n for n in names))
    return frozenset(out)


def contract_metrics(
    gen: Schema, gold: Schema, al: Alignment, k: int, timeout_s: float
) -> dict[str, Any]:
    """Check the generated schema against the gold contract on matched attributes.

    Rates are violated constraints over checked constraints, per direction and per type.

    Args:
        gen: The generated schema.
        gold: The gold schema.
        al: The alignment.
        k: The bound.
        timeout_s: The solver timeout per query.

    Returns:
        Rates, counts, the SQLite check counts, and the dropped-constraint count.
    """
    spec, dropped = project_with_drops(gold_contract(gold), al, gen)
    impl, dropped_impl = restrict(gen.as_contract(), {p for p, _ in al.pairs})
    res = check_contracts(impl, spec, k, timeout_s)
    weak = Counter(type(v.constraint).__name__ for v in res.violations if v.direction == "too_weak")
    strong = Counter(
        type(v.constraint).__name__ for v in res.violations if v.direction == "too_strong"
    )
    n_spec = Counter(type(c).__name__ for c in spec.constraints())
    n_impl = Counter(type(c).__name__ for c in impl.constraints())
    accepted_invalid, rejected_valid = sqlite_check(as_schema(impl), res.violations)
    error = ddl_error(gen)
    no_nn = not any(type(v.constraint).__name__ != "NotNull" for v in res.violations)
    no_nn = no_nn and res.timeouts == 0 and error is None
    out: dict[str, Any] = {
        "ddl_error": error,
        "gold_pass": res.passed and error is None,
        "gold_pass_no_nn": no_nn,
        "gold_pass_full": no_nn and not al.missing,
        "too_weak_rate_no_nn": _rate(weak, n_spec),
        "too_strong_rate_no_nn": _rate(strong, n_impl),
        "too_weak_rate": sum(weak.values()) / max(sum(n_spec.values()), 1),
        "too_strong_rate": sum(strong.values()) / max(sum(n_impl.values()), 1),
        "too_weak": dict(weak), "too_strong": dict(strong),
        "n_gold_checked": dict(n_spec), "n_schema_checked": dict(n_impl),
        "gold_dropped": len(dropped), "schema_dropped": len(dropped_impl),
        "accepted_invalid": accepted_invalid, "rejected_valid": rejected_valid,
        "gold_solver_time_s": res.solver_time_s,
    }  # fmt: skip
    return out


def _rate(hits: Counter[str], totals: Counter[str]) -> float:
    """Return violated over checked constraints, leaving out NotNull (gold NOT NULL is partial)."""
    n = sum(v for t, v in totals.items() if t != "NotNull")
    return sum(v for t, v in hits.items() if t != "NotNull") / n if n else 0.0


def _norm(c: Constraint) -> tuple[str, ...]:
    match c:
        case Key():
            return ("Key", c.table, *sorted(c.attrs))
        case FD():
            return ("FD", c.table, *sorted(c.lhs), "->", *sorted(c.rhs))
        case Inclusion():
            return ("Inclusion", c.from_table, *c.from_attrs, c.to_table, *c.to_attrs)
    return ("NotNull", c.table, c.attr)


def extraction_metrics(contract: Contract, gold: Schema, embed: Embed | None) -> dict[str, Any]:
    """Return precision and recall of LLM constraints against the gold contract, per type.

    The LLM contract is aligned to the gold schema and renamed to gold names. A constraint
    counts as correct when it equals a gold constraint after renaming. Gold has no FDs, so FD
    precision is not defined; the FD count is reported.

    Args:
        contract: The LLM contract.
        gold: The gold schema.
        embed: The embedding function for alignment.

    Returns:
        precision, recall, and per-type precision and recall.
    """
    al = align(contract_tables(contract), gold, embed)
    flipped = Alignment(pairs=[(g, p) for p, g in al.pairs], extra=al.missing, missing=al.extra)
    renamed, _ = project_with_drops(contract, flipped, gold)
    pred = {_norm(c) for c in renamed.constraints()}
    gold_c = {_norm(c) for c in gold_contract(gold).constraints()}
    n_llm = Counter(type(c).__name__ for c in contract.constraints())
    out: dict[str, Any] = {"n_llm": dict(n_llm), "llm_fds": n_llm.get("FD", 0)}
    for t in ("Key", "Inclusion", "NotNull"):
        hit = {c for c in pred if c[0] == t} & {c for c in gold_c if c[0] == t}
        p, r, f = _prf(len(hit), n_llm.get(t, 0), sum(c[0] == t for c in gold_c))
        out[t] = {"precision": p, "recall": r, "f1": f}
    hits = len(pred & gold_c)
    n_pred = sum(n for t, n in n_llm.items() if t != "FD")
    out["precision"], out["recall"], out["f1"] = _prf(hits, n_pred, len(gold_c))
    return out


def metrics(record: ItemRecord, gold: Item, k: int = 3, timeout_s: float = 10.0,
            embed: Embed | None = None) -> dict[str, Any]:  # fmt: skip
    """Return all metrics of one item record against its gold item.

    Args:
        record: The item record.
        gold: The gold item.
        k: The bound for the gold-contract check.
        timeout_s: The solver timeout per query.
        embed: The embedding function for alignment. None uses lexical stages only.

    Returns:
        A JSON-safe dict with match, contract, extraction, and cost groups.
    """
    calls = [*record.rounds, *([record.extraction] if record.extraction else [])]
    out: dict[str, Any] = {
        "status": record.status,
        "cost": {"rounds": len(record.rounds), "tokens_in": sum(c.tokens_in for c in calls),
                 "tokens_out": sum(c.tokens_out for c in calls), "time_s": record.duration_s},
    }  # fmt: skip
    gen = record.final_schema
    if gen is not None:
        al = align(gen, gold.gold_schema, embed)
        out["match"] = match_metrics(gen, gold.gold_schema, al)
        out["contract"] = contract_metrics(gen, gold.gold_schema, al, k, timeout_s)
    if record.contract is not None and record.contract.source == "llm":
        out["extraction"] = extraction_metrics(record.contract, gold.gold_schema, embed)
    return out
