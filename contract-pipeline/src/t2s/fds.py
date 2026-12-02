"""FDs that a model lists for a design, and the two filters for them (T75, T91, T93).

list_fds   one model call (prompts/fds.txt) lists the FDs inside the tables that do not start
           from the primary key. In the hand labels of T93, 4 of 60 such FDs were true.
named      the name filter of T91: no model call.
gate       the evidence gate of T93: one judge call must answer FORBIDDEN and give a quote,
           and the quote must be in the text word for word.
"""

from pathlib import Path

from t2s.compile import compile_contract
from t2s.errors import LLMError, LLMResponseError
from t2s.extract import Client, parse_json
from t2s.feedback import table_text
from t2s.judge import quoted
from t2s.llm import load_prompt
from t2s.model import FD, Contract, Instance, Schema

PROMPTS = Path("prompts")


def show(s: Schema) -> list[str]:
    """Return one line per table: columns (key columns starred), keys, and foreign keys."""
    out = []
    for t in s.tables:
        pk = {a for k in t.keys if k.primary for a in k.attrs}
        cols = ", ".join(a.name + ("*" if a.name in pk else "") for a in t.attributes)
        ks = "; ".join(f"{'PK' if k.primary else 'UQ'}({','.join(k.attrs)})" for k in t.keys)
        fks = "; ".join(f"{','.join(i.from_attrs)}->{i.to_table}({','.join(i.to_attrs)})"
                        for i in t.inclusions)  # fmt: skip
        out.append(f"  {t.name}({cols})  {ks}  {fks}".rstrip())
    return out


def list_fds(description: str, c: Contract, client: Client,
             prompts: Path = PROMPTS) -> tuple[list[FD], int]:  # fmt: skip
    """Return the FDs that the model lists on columns that the tables have, and the number listed.

    An FD on a column that its table does not have, or with the primary key in its left side,
    is left out. A failed call gives no FD.
    """
    version, template = load_prompt(prompts / "fds.txt")
    prompt = template.format(description=description,
                             tables="\n".join(show(compile_contract(c))))  # fmt: skip
    try:
        got = parse_json(client.complete(prompt, version, "fds").content).get("fds", [])
    except (LLMError, LLMResponseError, ValueError):
        return [], 0
    cols = {
        t: {a.name for a in c.attributes if a.table == t} for t in {a.table for a in c.attributes}
    }
    out, raw = [], [f for f in got if isinstance(f, dict)]
    for f in raw:
        t, lhs, rhs = str(f.get("table")), f.get("lhs") or [], f.get("rhs") or []
        pk = next((set(k.attrs) for k in c.keys if k.table == t and k.primary), set())
        rhs = [x for x in rhs if x not in lhs]
        if t in cols and lhs and rhs and set(lhs) | set(rhs) <= cols[t] and not pk <= set(lhs):
            out.append(FD(table=t, lhs=lhs, rhs=rhs))
    return out, len(raw)


def named(c: Contract, f: FD) -> FD | None:
    """Return f with the right columns that describe what its left side references.

    An FD whose left side is two or more foreign-key columns is left out. When the left side
    is one foreign-key column, a right column stays only when its name starts with the name of
    the referenced thing (customer_id -> customer_name). Other FDs stay as they are.
    """
    refs = {(i.from_attrs[0], i.to_table) for i in c.inclusions
            if i.from_table == f.table and len(i.from_attrs) == 1}  # fmt: skip
    fk = {x for x, _ in refs}
    if set(f.lhs) <= fk and len(f.lhs) > 1:
        return None
    if len(f.lhs) != 1 or f.lhs[0] not in fk:
        return f
    x = f.lhs[0]
    stems = {x.lower().removesuffix("_id")}
    stems |= {t.lower() for y, t in refs if y == x} | {
        t.lower().rstrip("s") for y, t in refs if y == x
    }
    rhs = [a for a in f.rhs if any(a.lower().startswith(f"{s}_") for s in stems)]
    return f.model_copy(update={"rhs": rhs}) if rhs else None


def two_rows(c: Contract, f: FD) -> str:
    """Return two rows of the table of f: equal in the left columns, different in the others."""
    cols = [a.name for a in c.attributes if a.table == f.table]
    two = [{a: 1 if a in f.lhs else n for a in cols} for n in (1, 2)]
    return table_text(Instance(rows={f.table: two}), f.table)


def gate(description: str, c: Contract, f: FD, client: Client,
         prompts: Path = PROMPTS) -> tuple[str, str]:  # fmt: skip
    """Return the verdict of the evidence gate for f, and the quote of the judge.

    The verdict is "confirmed" (FORBIDDEN and the quote is in the text), "no quote"
    (FORBIDDEN and the quote is not in the text) or "not confirmed".
    """
    version, template = load_prompt(prompts / "fd_evidence.txt")
    prompt = template.format(description=description, data=two_rows(c, f))
    try:
        said = parse_json(client.complete(prompt, version, "judge").content)
    except (LLMError, LLMResponseError, ValueError):
        return "not confirmed", ""
    quote = str(said.get("quote", ""))
    if said.get("verdict") != "FORBIDDEN":
        return "not confirmed", quote
    return ("confirmed" if quoted(description, quote) else "no quote"), quote
