"""T74: Z3 instances that tell two designs apart, and a judge that decides each one; tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t74_disputes.py VARIANT
The step "disputes" changes the stored contract (design A) of one item:
  1. The other designs B are the T62 samples 1 to 4 and the 4 T68 directed designs (cached).
  2. For each B, the two-sided Z3 check of A against B on the matched columns gives one small
     database per rule that only one of the two designs has: A accepts it and a rule of B
     rejects it (A can be too weak), or B accepts it and a rule of A rejects it (A can be too
     strong). NOT NULL rules are left out.
  3. A judge model that wrote none of the designs (gpt-oss-120b, medium) reads the text and
     the database (prompts/judge_v2.txt), for the LIMIT rules that the most designs dispute.
     FORBIDDEN for a foreign key to a primary key that A does not have: it joins A (a key
     that only B has does not join A: the column matching is not exact). ALLOWED for a rule of A:
     the rule leaves A; a primary key that leaves is replaced by an identifier column.
The variants and the report are those of T72 (judged pass of the frozen rubric judge):
  disputes  the step alone
  stack6    retry, disputes, links2, orphans, ref_ids
Also printed: the rules in dispute, the judge answers, and the rules added and dropped.
"""

import sys
from collections import Counter
from pathlib import Path

import t72_loop as loop
from t30_compile_contract import EMBED, ITEMS
from t62_consensus import K, sample
from t68_diverse import DIRECTIVES, directed

from t2s.align import align, project_with_drops, restrict
from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.feedback import table_text, tables_of
from t2s.judge import verdict
from t2s.llm import LLMClient, load_prompt
from t2s.model import Attribute, Contract, Inclusion, Key, NotNull, Violation
from t2s.verify.check import check_contracts

LIMIT = 8
ASK = LLMClient(load_settings(judge_model="gpt-oss-120b", judge_reasoning="medium",
                              max_tokens=16384))  # fmt: skip
VERSION, TEMPLATE = load_prompt(Path("prompts/judge_v2.txt"))
STATS: Counter[str] = Counter()


def found(iid: str, c: Contract) -> list[Violation]:
    """Return one violation per rule in dispute, the rules that the most designs dispute first."""
    a = compile_contract(c)
    others = [sample(iid, k) for k in range(1, K)] + [directed(iid, d) for d in DIRECTIVES]
    count: Counter[str] = Counter()
    first: dict[str, Violation] = {}
    for b in [s for s in others if s and s.tables]:
        al = align(a, b, EMBED, content=True)
        spec, _ = project_with_drops(b.as_contract(), al, a)
        impl, _ = restrict(a.as_contract(), {p for p, _ in al.pairs})
        for v in check_contracts(impl, spec, 3, 10).violations:
            if not isinstance(v.constraint, NotNull):
                key = f"{v.direction} {v.constraint.model_dump_json()}"
                count[key] += 1
                first.setdefault(key, v)
    return [first[k] for k, _ in count.most_common(LIMIT)]


def answer(iid: str, v: Violation) -> str | None:
    """Return ALLOWED or FORBIDDEN for the database of one violation; None on a failed call."""
    data = "\n\n".join(table_text(v.instance, t) for t in tables_of(v.constraint))
    prompt = TEMPLATE.format(description=ITEMS[iid].description, data=data)
    try:
        return verdict(ASK.complete(prompt, VERSION, "judge").content)
    except (LLMError, LLMResponseError):
        return None


def disputes(iid: str, c: Contract) -> Contract:
    """Return the contract after the judge decided the rules that the other designs dispute."""
    attrs, keys, incs = list(c.attributes), list(c.keys), list(c.inclusions)
    for v in found(iid, c):
        said, r = answer(iid, v), v.constraint
        STATS[f"{v.direction} {type(r).__name__} {said}"] += 1
        if v.direction == "too_weak" and said == "FORBIDDEN":
            pk = any(k.primary and k.table == r.to_table and k.attrs == r.to_attrs
                     for k in keys) if isinstance(r, Inclusion) else False  # fmt: skip
            if isinstance(r, Inclusion) and pk and r not in incs:
                incs.append(r)
        elif v.direction == "too_strong" and said == "ALLOWED":
            incs = [i for i in incs if i != r]
            if isinstance(r, Key) and r in keys:
                keys.remove(r)
                name = f"{r.table}_id"
                if r.primary and not any(a.table == r.table and a.name == name for a in attrs):
                    attrs.insert(next(n for n, a in enumerate(attrs) if a.table == r.table),
                                 Attribute(table=r.table, name=name, dtype="int"))  # fmt: skip
                    keys.append(Key(table=r.table, attrs=[name], primary=True))
    return c.model_copy(update={"attributes": attrs, "keys": keys, "inclusions": incs})


loop.STEPS["disputes"] = disputes
loop.VARIANTS["disputes"] = ("disputes",)
loop.VARIANTS["stack6"] = ("retry", "disputes", "links2", "orphans", "ref_ids")

if __name__ == "__main__":
    name = sys.argv[1]
    lines = loop.main(name, None)
    asked = ", ".join(f"{k}: {n}" for k, n in sorted(STATS.items()))
    text = "\n".join([f"# T74 disputes between designs, variant {name}: {loop.RUN}, "
                      f"{'held-out' if loop.HELD_OUT else 'tuning'} split", "", *lines[:-2],
                      f"Judge answers by direction and rule (counted once per call of the step): "
                      f"{asked}.", "", lines[-1]])  # fmt: skip
    Path(f"results/summaries/t74_disputes_{name}{loop.TAG}.md").write_text(text + "\n")
    print(text)
