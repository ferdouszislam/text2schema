"""Normal-form verification of a contract, with a guarded revision loop (T97, T100).

This joins the two halves of the project. Our contract call writes the design (tables, keys,
foreign keys, NOT NULL). The third-party verifier (t2s.nfverify) proves 2NF, 3NF, lossless
join and dependency preservation for it. A contract with a problem goes back to the model.

Names. The verifier treats one name in two tables as one attribute. A column is named
Table.column. A foreign-key column takes the name of the key column that it references, so
that the two tables join on it. It keeps its own name when the target name is already in its
table (a self-reference, or two references to one table).
FDs. Each key K of a table gives K -> the other columns. The FDs of the contract are added.
FDs that a model extracted from the text (in its own names) are added when each name matches
exactly one column.
Checks (problems). 2NF, 3NF and dependency preservation run on the whole contract. Lossless
join runs inside each group of tables that foreign keys connect. Tables in different groups
are not a failure; they give a note that asks the model to link them only when the
requirements do.
Loop (normalize). At most `checks` checks. A revision is refused when it removes a column or
a foreign key (stop "guard"), and the loop ends when a revision changes no column, key or
foreign key (stop "same"). On the tuning split this changes 2 of 98 contracts and loses no
judged pass (T100).
"""

from collections.abc import Callable
from typing import Any

from t2s.align import normalize as norm
from t2s.model import Contract
from t2s.nfverify import Pairs, verify_schema

History = list[tuple[Contract, list[str]]]
Revise = Callable[[History, list[str]], Contract | None]
HEAD = ("Revision. Your earlier answers were the contracts below, oldest first, each with the "
        "problems that a verifier found in it. The verifier checks the tables against the "
        "functional dependencies below. Return the complete revised contract in the same "
        "format. Change only what the latest problems need. Keep every column and every "
        "reference unless a problem asks you to remove it.\n\n"
        "Functional dependencies:\n{fds}")  # fmt: skip
STEP = "\n\nAttempt {k}, contract:\n{contract}\n\nProblems:\n{problems}"


def names(c: Contract) -> dict[str, str]:
    """Return the verifier name of each column (table.column): foreign keys join on the key."""
    out = {a.qname: a.qname for a in c.attributes}
    for i in c.inclusions:
        for x, y in zip(i.from_attrs, i.to_attrs, strict=True):
            target = out.get(f"{i.to_table}.{y}", f"{i.to_table}.{y}")
            mine = {out[a.qname] for a in c.attributes if a.table == i.from_table}
            if target not in mine:
                out[f"{i.from_table}.{x}"] = target
    return out


def relations(c: Contract, n: dict[str, str]) -> str:
    """Return the contract's tables in the verifier's format, primary-key columns in <u>."""
    pk = {(k.table, a) for k in c.keys if k.primary for a in k.attrs}
    rows = []
    for t in dict.fromkeys(a.table for a in c.attributes):
        cols = [f"<u>{n[a.qname]}</u>" if (t, a.name) in pk else n[a.qname]
                for a in c.attributes if a.table == t]  # fmt: skip
        rows.append(f"{t}({', '.join(cols)})")
    return "\n".join(rows)


def fds(c: Contract, n: dict[str, str], extracted: Pairs) -> list[str]:
    """Return the FDs for the verifier: keys, the contract's FDs, the matched extracted FDs."""
    out = []
    for k in c.keys:
        rest = [n[a.qname] for a in c.attributes if a.table == k.table and a.name not in k.attrs]
        if rest:
            out.append((sorted({n[f"{k.table}.{a}"] for a in k.attrs}), rest))
    out += [([n[f"{f.table}.{a}"] for a in f.lhs], [n[f"{f.table}.{a}"] for a in f.rhs])
            for f in c.fds]  # fmt: skip
    index: dict[str, set[str]] = {}
    for a in c.attributes:
        for key in (norm(a.name), norm(f"{a.table} {a.name}")):
            index.setdefault(key, set()).add(n[a.qname])
    one = {k: next(iter(v)) for k, v in index.items() if len(v) == 1}
    for lhs, rhs in extracted:
        got = [[one.get(norm(x)) for x in side] for side in (lhs, rhs)]
        if all(all(side) for side in got) and got[1]:
            out.append(tuple(got))  # type: ignore[arg-type]
    return list(dict.fromkeys(f"[{', '.join(a)}] -> [{', '.join(b)}]" for a, b in out))


def verify(c: Contract, extracted: Pairs) -> tuple[dict[str, Any], list[str]]:
    """Return the verifier's report for the whole contract, and the FDs that it used."""
    n = names(c)
    deps = fds(c, n, extracted)
    return verify_schema(relations(c, n), deps), deps


def groups(c: Contract) -> list[list[str]]:
    """Return the tables in groups that foreign keys connect."""
    up = {t: t for t in dict.fromkeys(a.table for a in c.attributes)}

    def root(t: str) -> str:
        while up[t] != t:
            t = up[t]
        return t

    for i in c.inclusions:
        if i.from_table in up and i.to_table in up:
            up[root(i.from_table)] = root(i.to_table)
    out: dict[str, list[str]] = {}
    for t in up:
        out.setdefault(root(t), []).append(t)
    return list(out.values())


def _fd_names(dep: str) -> list[str]:
    """Return the column names in an FD line '[A, B] -> [C]'."""
    flat = dep.replace("[", ",").replace("]", ",").replace("->", ",")
    return [x.strip() for x in flat.split(",") if x.strip()]


def problems(c: Contract, extracted: Pairs) -> tuple[list[str], int]:
    """Return the problems of the contract as feedback lines, and the number of FDs used.

    Raises:
        ValueError: The verifier cannot read the contract (for example a name it refuses).
        RuntimeError: Z3 gave no answer.
    """
    r, deps = verify(c, extracted)
    kinds = ("2NF", "3NF", "dependency_preservation")
    out = [f"{k.replace('_', ' ')}: {v['message']}" for k in kinds
           for v in r["checks"][k]["violations"]]  # fmt: skip
    n, gs = names(c), groups(c)
    lines = relations(c, n).splitlines()
    for g in [g for g in gs if len(g) > 1]:
        sub = "\n".join(x for x in lines if x.split("(")[0] in g)
        cols = {v for a, v in n.items() if a.split(".")[0] in g}
        mine = [d for d in deps if set(_fd_names(d)) <= cols]
        v = verify_schema(sub, mine)["checks"]["lossless_decomposition"]
        out += [f"lossless join: {x['message']}" for x in v["violations"]]
    if len(gs) > 1:
        listed = "; ".join("{" + ", ".join(g) + "}" for g in gs)
        out.append(f"These groups of tables have no reference between them: {listed}. If the "
                   "requirements link two of them, add the reference. If they do not, keep "
                   "them as they are.")  # fmt: skip
    return out, len(deps)


def shape(c: Contract) -> tuple[frozenset[str], frozenset[str], frozenset[str]]:
    """Return the columns, keys and foreign keys of a contract, as sets of text."""
    return (frozenset(a.qname for a in c.attributes),
            frozenset(f"{k.table}{sorted(k.attrs)}{k.primary}" for k in c.keys),
            frozenset(f"{i.from_table}{i.from_attrs}{i.to_table}{i.to_attrs}"
                      for i in c.inclusions))  # fmt: skip


def note(history: History, deps: list[str]) -> str:
    """Return the revision note: the FDs, then each earlier contract with its problems."""
    return HEAD.format(fds="\n".join(deps)) + "".join(
        STEP.format(k=k + 1, contract=c.model_dump_json(exclude={"source"}), problems="\n".join(p))
        for k, (c, p) in enumerate(history))  # fmt: skip


def normalize(c: Contract, extracted: Pairs, revise: Revise,
              checks: int = 3) -> tuple[Contract, list[dict[str, Any]], str]:  # fmt: skip
    """Check the contract and revise it until it has no problem; return it with the log.

    Args:
        c: The contract.
        extracted: FDs from the text, in the names of the model that listed them.
        revise: Gets the history (contract, problems) and the FDs; returns a revised contract
            or None. This is the model call; a test gives a plain function.
        checks: The largest number of checks.

    Returns:
        The last accepted contract, one record per check, and why the loop ended: verified,
        limit, guard, same, no revision, or error.
    """
    history: History = []
    rounds: list[dict[str, Any]] = []
    for k in range(checks):
        try:
            found, nfd = problems(c, extracted)
        except (ValueError, RuntimeError) as e:
            rounds.append({"error": str(e)[:200]})
            return c, rounds, "error"
        rounds.append({"problems": len(found), "fds": nfd})
        if not found:
            return c, rounds, "verified"
        if k == checks - 1:
            break
        history.append((c, found))
        new = revise(history, fds(c, names(c), extracted))
        if new is None:
            return c, rounds, "no revision"
        if not shape(c)[0] <= shape(new)[0] or not shape(c)[2] <= shape(new)[2]:
            return c, rounds, "guard"
        if shape(new) == shape(c):
            return c, rounds, "same"
        c = new
    return c, rounds, "limit"
