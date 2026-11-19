"""T72: keep-or-discard loop on schema quality; tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t72_loop.py VARIANT [N|test]
A variant is a list of repair steps (STEPS) on the stored C5-GEPA contract of each tuning
item; "base" has no step. The steps:
  coverage   add the fields that the text names and the contract does not store (T59, guarded)
  pair_keys  a primary key made only of foreign keys to two or more tables, on a table with
             other data, allows one row for each pair. When the model says that the text needs
             more (prompts/repeat.txt), the table gets an identifier column as primary key.
  own_ids    as pair_keys, with no model call and a wider rule: a primary key made only of
             foreign-key columns and time columns, on a table with other data and no quantity
             column, when no table refers to it
  links      one model call lists the references between tables that the text needs and the
             contract does not store (prompts/links.txt). A named column gets a foreign key
             to the one-column primary key of the other table; with no named column, the
             table gets a new column with the name of that key.
  ref_ids    as own_ids, only for a key with no time column (a key with a time column allows
             many rows for a pair, and tuning gold uses such keys)
  links2     as links, with a prompt that goes through the tables one at a time
             (prompts/links_v2.txt)
  orphans    as links, asked only for a contract with a table that has no foreign key to or
             from another table; the prompt names those tables (prompts/links_orphan.txt)
  infer      a contract with no table: one more contract call that asks for the tables that
             the system needs, with usual fields (the text names no fields)
  retry      an item with no contract takes the first T62 sample (1 to 4) that has a schema
  retry2     as retry, then the first T68 directed design that has a schema
The loop metric is
the judged pass: the share of the items that the frozen rubric judge passes (T55: gemma-4-31b,
medium, 5 votes; an item with no schema fails). Also reported: strict and no_nn (content
matching), the number of judged units with no label (a judge call that failed gives no label,
and no label does not fail an item), and a paired exact McNemar test against "base" when its
verdicts are stored. Verdicts and failed units go to
results/summaries/t72_loop_VARIANT.json. N limits the run to the first N items
(a smoke test; it writes no file). "test" runs the variant on the held-out split (run once, for
the frozen variant and for base; files end in _test). The last line is the judged pass.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from t30_compile_contract import ITEMS, mcnemar
from t50_audit_pack import show, units
from t55_judge import BAD, FROZEN, judge
from t57_z3_value import S, scores
from t58_conventions import contracts
from t59_coverage import CLIENT, add, ask
from t62_consensus import PROMPT, K, sample
from t68_diverse import DIRECTIVES, directed
from t69_requirements import repeats
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.requirements import _LINE, limits
from t2s.extract import contract_call, parse_json
from t2s.llm import LLMClient, LLMResponse, load_prompt
from t2s.model import Attribute, Contract, Inclusion, Key, Schema

RUN = "final-c5-gepa"
JUDGE = LLMClient(load_settings(judge_model=FROZEN[0], judge_reasoning=FROZEN[1],
                                max_tokens=16384))  # fmt: skip
LINKS = load_prompt(Path("prompts/links.txt"))
LINKS2 = load_prompt(Path("prompts/links_v2.txt"))
ORPHAN = load_prompt(Path("prompts/links_orphan.txt"))
INFER = (
    "The requirements name no fields. Design the tables that this system needs, with the "
    "usual fields of each thing that the requirements name."
)
Made = dict[str, Schema | None]
HELD_OUT = sys.argv[2:] == ["test"]
TAG = "_test" if HELD_OUT else ""


def coverage(iid: str, c: Contract) -> Contract:
    return add(iid, c, ask(iid, c), True)[0]


def pair_keys(iid: str, c: Contract) -> Contract:
    """Return the contract with an identifier key on each table whose key limits a pair."""
    s = compile_contract(c)
    used = {(i.to_table, tuple(i.to_attrs)) for i in c.inclusions}
    attrs, keys = list(c.attributes), list(c.keys)
    for t in limits([], [], s):
        pk = next(k for k in keys if k.table == t and k.primary)
        name = f"{t}_id"
        taken = any(a.table == t and a.name.lower() == name.lower() for a in attrs)
        if (t, tuple(pk.attrs)) in used or taken or not repeats(CLIENT, iid, s, t):
            continue
        attrs.insert(next(n for n, a in enumerate(attrs) if a.table == t),
                     Attribute(table=t, name=name, dtype="int"))  # fmt: skip
        keys = [k for k in keys if k is not pk] + [Key(table=t, attrs=[name], primary=True)]
    return c.model_copy(update={"attributes": attrs, "keys": keys})


def own_ids(iid: str, c: Contract, timed: bool = True) -> Contract:
    """Return the contract with an identifier key on each table keyed only by references.

    Args:
        iid: The item (not used).
        c: The contract.
        timed: False keeps a key that has a time column.
    """
    used = {(i.to_table, tuple(i.to_attrs)) for i in c.inclusions}
    attrs, keys = list(c.attributes), list(c.keys)
    for pk in [k for k in c.keys if k.primary]:
        t, name = pk.table, f"{pk.table}_id"
        cols = [a.name for a in c.attributes if a.table == t]
        fk = {a for i in c.inclusions if i.from_table == t for a in i.from_attrs}
        low = [x.lower() for x in cols]
        time = {x for x in cols if "time" in x.lower() or "date" in x.lower()}
        key = set(pk.attrs)
        by_refs = bool(key & fk) and key <= fk | time and not set(cols) <= fk | time
        line = any(q in x for x in low for q in _LINE)
        keep = (t, tuple(pk.attrs)) in used or (not timed and bool(key & time))
        if not by_refs or line or name.lower() in low or keep:
            continue
        attrs.insert(next(n for n, a in enumerate(attrs) if a.table == t),
                     Attribute(table=t, name=name, dtype="int"))  # fmt: skip
        keys = [k for k in keys if k is not pk] + [Key(table=t, attrs=[name], primary=True)]
    return c.model_copy(update={"attributes": attrs, "keys": keys})


def links(iid: str, c: Contract, v: tuple[str, str] = LINKS) -> Contract:
    """Return the contract with the references that the model lists as missing."""
    tables = {a.table for a in c.attributes}
    alone = tables - {x for i in c.inclusions for x in (i.from_table, i.to_table)}
    if v is ORPHAN and (not alone or len(tables) < 2):
        return c
    prompt = v[1].format(description=ITEMS[iid].description, orphans=", ".join(sorted(alone)),
                         tables="\n".join(show(compile_contract(c))))  # fmt: skip
    try:
        got = parse_json(CLIENT.complete(prompt, v[0], "links").content).get("missing", [])
    except (LLMError, LLMResponseError, ValueError):
        return c
    attrs, incs = list(c.attributes), list(c.inclusions)
    pks = {k.table.lower(): k for k in c.keys if k.primary and len(k.attrs) == 1}
    names = {a.table.lower(): a.table for a in attrs}
    for m in [m for m in got if isinstance(m, dict)]:
        t, pk = names.get(str(m.get("table")).lower()), pks.get(str(m.get("references")).lower())
        if not t or not pk or pk.table == t:
            continue
        col = str(m.get("column") or pk.attrs[0])
        old = next((a for a in attrs if a.table == t and a.name.lower() == col.lower()), None)
        joined = any({i.from_table, i.to_table} == {t, pk.table} for i in incs)
        if any(i.from_table == t and (old.name if old else col) in i.from_attrs for i in incs) or (
            joined and not m.get("column")
        ):
            continue
        dtype = next(a.dtype for a in attrs if a.table == pk.table and a.name == pk.attrs[0])
        new = Attribute(table=t, name=old.name if old else col, dtype=dtype)
        attrs = [new if a is old else a for a in attrs] if old else [*attrs, new]
        incs.append(Inclusion(from_table=t, from_attrs=[new.name], to_table=pk.table,
                              to_attrs=pk.attrs))  # fmt: skip
    return c.model_copy(update={"attributes": attrs, "inclusions": incs})


class _Infer:
    """A client view that adds the INFER directive to the prompt and to its version."""

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        text = f"{prompt}\n\nDesign choice for this answer: {INFER}"
        return CLIENT.complete(text, f"{prompt_version}+infer", purpose)


def infer(iid: str, c: Contract) -> Contract:
    """Return a new contract for a contract with no table; the same contract when not empty."""
    if c.attributes:
        return c
    try:
        new = contract_call(ITEMS[iid].description, _Infer(), S.prompts_dir, PROMPT).value
    except LLMError:
        return c
    return new or c


STEPS = {
    "orphans": lambda i, c: links(i, c, ORPHAN),
    "infer": infer,
    "links": links,
    "links2": lambda i, c: links(i, c, LINKS2),
    "ref_ids": lambda i, c: own_ids(i, c, False),
    "coverage": coverage,
    "pair_keys": pair_keys,
    "own_ids": own_ids,
}
VARIANTS: dict[str, tuple[str, ...]] = {
    "base": (),
    "coverage": ("coverage",),
    "pair_keys": ("pair_keys",),
    "own_ids": ("own_ids",),
    "retry": ("retry",),
    "links": ("links",),
    "ref_ids": ("ref_ids",),
    "stack1": ("retry", "links", "ref_ids"),
    "stack2": ("retry", "links2", "ref_ids"),
    "stack4": ("retry", "links2", "orphans", "ref_ids"),
    "stack5": ("retry", "infer", "links2", "orphans", "ref_ids"),
    "stack3": ("retry2", "links", "links2", "ref_ids"),
}


def make(name: str) -> Made:
    """Return the schema of each tuning item after the steps of the variant."""

    def one(iid: str, c: Contract | None) -> Schema | None:
        if c is None and {"retry", "retry2"} & set(VARIANTS[name]):
            more = DIRECTIVES if "retry2" in VARIANTS[name] else ()
            got = (sample(iid, k) for k in range(1, K))
            return next((s for s in (*got, *(directed(iid, d) for d in more)) if s), None)
        for step in VARIANTS[name]:
            c = STEPS[step](iid, c) if c and step in STEPS else c
        return compile_contract(c) if c else None

    ks = contracts(RUN)
    if HELD_OUT:
        recs = [json.loads(x) for x in Path(f"results/{RUN}.items.jsonl").read_text().splitlines()]
        ks = {r["item_id"]: Contract.model_validate(r["contract"]) if r.get("contract") else None
              for r in recs if r["item_id"] not in ks}  # fmt: skip
    with ThreadPoolExecutor(8) as ex:
        got = tqdm(ex.map(lambda i: one(i, ks[i]), ks), total=len(ks), desc="make")
        return dict(zip(ks, got, strict=True))


def verdict(iid: str, s: Schema | None) -> dict[str, Any]:
    """Return judged pass, strict, no_nn, the units with no label and the failed units."""
    if s is None:
        return {"judged": 0, "strict": 0, "no_nn": 0, "none": 0, "bad": ["no schema"]}
    st = scores(s.model_dump(), iid)
    us = units(s, ITEMS[iid].gold_schema, v2=True)[0]
    got = judge(JUDGE, iid, s, us, FROZEN[2]) if us else []
    return {"judged": float(not set(BAD) & set(got)), "strict": st[0], "no_nn": st[1],
            "none": got.count("NONE"),
            "bad": [f"{g} {u}" for u, g in zip(us, got, strict=True) if g in BAD]}  # fmt: skip


def main(name: str, limit: int | None) -> list[str]:
    made = dict(sorted(make(name).items())[:limit])
    with ThreadPoolExecutor(16) as ex:
        got = tqdm(ex.map(lambda i: verdict(i, made[i]), made), total=len(made), desc="judge")
        res = dict(zip(made, got, strict=True))
    n = len(res)
    mean = {m: sum(v[m] for v in res.values()) / n for m in ("judged", "strict", "no_nn")}
    lines = [f"Items {n}: judged pass {mean['judged']:.3f}, strict {mean['strict']:.3f}, "
             f"no_nn {mean['no_nn']:.3f}; no schema {sum(s is None for s in made.values())}; "
             f"units with no label {sum(int(v['none']) for v in res.values())}."]  # fmt: skip
    ref = Path(f"results/summaries/t72_loop_base{TAG}.json")
    if limit is None and name != "base" and ref.exists():
        old = make("base")
        lines.append(f"Schemas that differ from base: {sum(made[i] != old[i] for i in made)}.")
        b = json.loads(ref.read_text())
        lost = sum(b[i]["judged"] > v["judged"] for i, v in res.items())
        won = sum(v["judged"] > b[i]["judged"] for i, v in res.items())
        lines.append(f"Judged pass against base: lost {lost}, gained {won}, "
                     f"p = {mcnemar(lost, won):.4f}.")  # fmt: skip
    if limit is None:
        Path(f"results/summaries/t72_loop_{name}{TAG}.json").write_text(json.dumps(res, indent=0))
    return [*lines, "", f"{mean['judged']:.3f}"]


if __name__ == "__main__":
    name = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 and not HELD_OUT else None
    split = "held-out" if HELD_OUT else "tuning"
    text = "\n".join([f"# T72 loop, variant {name}: {RUN}, {split} split", "",
                      *main(name, limit)])  # fmt: skip
    if limit is None:
        Path(f"results/summaries/t72_loop_{name}{TAG}.md").write_text(text + "\n")
    print(text)
