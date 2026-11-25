"""T97: the teammate's Z3 verifier (T96) as a check on our contracts, with a revision loop.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t97_combined.py [N]
For each tuning item, the stored C5-GEPA contract goes to their verify_schema
(../teammate-text2schema/verifier/verify.py: 2NF, 3NF, lossless join, dependency preservation).
  Names. Their verifier treats one name in two tables as one attribute. A column is named
  Table.column; a foreign-key column takes the name of the key column it references, so that
  the tables join on it (not when that name is already in the table: a self-reference, or two
  references to one table).
  FDs. Each key K of a table gives K -> the other columns of the table. The contract's FDs are
  added. Their extraction call (T96, cached) lists FDs from the text in their own names; an FD
  is added when each of its names matches exactly one column (t2s.align.normalize of the name
  equals that of the column or of table + column).
  Loop. When the verifier rejects the contract, the model gets the contract, the FDs and the
  verifier's feedback, and writes a revised contract (the contract prompt of final-c5-gepa plus
  a revision note). At most 2 revisions (3 checks, as in their pipeline). The last contract is
  the output; a revision with no contract keeps the one before it.
Report: the verifier's results on the stored contracts, then T72's judged pass of the loop's
output against base (stored C5-GEPA). N limits the run to the first N items (no file).
"""

import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

import t72_loop as loop
from t30_compile_contract import ITEMS, S, mcnemar
from t58_conventions import contracts
from t62_consensus import PROMPT
from t96_teammate import REPO, ask
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.align import normalize
from t2s.compile import compile_contract
from t2s.errors import LLMError
from t2s.extract import contract_call
from t2s.llm import LLMResponse
from t2s.model import Contract

OUT = Path("results/summaries/t97_combined")
NOTE = (
    "Revision. Your earlier answer was the contract below. A verifier checked its tables "
    "against the functional dependencies below and found the problems below. Return the "
    "complete revised contract in the same format. Change only what the problems need.\n\n"
    "Contract:\n{contract}\n\nFunctional dependencies:\n{fds}\n\nProblems:\n{feedback}"
)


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


def theirs(iid: str) -> list[tuple[list[str], list[str]]]:
    """Return the FDs that their extraction call (cached in T96) lists, in their names."""
    sys.path.insert(0, str(REPO))
    from pipeline.run import _extract, _messages, load_prompts  # type: ignore[import-not-found]

    msgs = _messages(load_prompts()[0], {"database_specification": ITEMS[iid].description})
    try:
        deps = _extract(ask(msgs))[1]
    except Exception:  # noqa: BLE001 (an extraction error gives no FD)
        return []
    pairs = [re.findall(r"\[([^\]]*)\]", d) for d in deps]
    return [([x.strip() for x in a.split(",") if x.strip()],
             [x.strip() for x in b.split(",") if x.strip()])
            for a, b in pairs]  # fmt: skip


def fds(c: Contract, n: dict[str, str], extracted: list[tuple[list[str], list[str]]]) -> list[str]:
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
        for key in (normalize(a.name), normalize(f"{a.table} {a.name}")):
            index.setdefault(key, set()).add(n[a.qname])
    one = {k: next(iter(v)) for k, v in index.items() if len(v) == 1}
    for lhs, rhs in extracted:
        got = [[one.get(normalize(x)) for x in side] for side in (lhs, rhs)]
        if all(all(side) for side in got) and got[1]:
            out.append(tuple(got))  # type: ignore[arg-type]
    return list(dict.fromkeys(f"[{', '.join(a)}] -> [{', '.join(b)}]" for a, b in out))


def verify(c: Contract, extracted: list[tuple[list[str], list[str]]]) -> tuple[dict, list[str]]:  # type: ignore[type-arg]
    """Return their verifier's result for the contract, and the FDs it used."""
    from verifier.verify import verify_schema  # type: ignore[import-not-found]

    n = names(c)
    deps = fds(c, n, extracted)
    return verify_schema(relations(c, n), deps), deps


class _Revise:
    """A client view that adds the revision note to the contract prompt and to its version."""

    def __init__(self, note: str, k: int) -> None:
        self.note, self.k = note, k

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        from t59_coverage import CLIENT

        return CLIENT.complete(f"{prompt}\n\n{self.note}", f"{prompt_version}+nfrev{self.k}",
                               purpose)  # fmt: skip


def one(iid: str) -> dict[str, Any]:
    """Run the check and the revision loop on one stored contract."""
    sys.path.insert(0, str(REPO))
    c = contracts(loop.RUN)[iid]
    if c is None:
        return {"first": None, "rounds": [], "final": None}
    extracted, rounds = theirs(iid), []
    for k in range(3):
        try:
            r, deps = verify(c, extracted)
        except (ValueError, RuntimeError) as e:
            rounds.append({"error": str(e)[:200]})
            break
        rounds.append({k2: v["passed"] for k2, v in r["checks"].items()} | {"fds": len(deps)})
        if r["verified"] or k == 2:
            break
        note = NOTE.format(contract=c.model_dump_json(exclude={"source"}), fds="\n".join(deps),
                           feedback=r["feedback"])  # fmt: skip
        try:
            new = contract_call(ITEMS[iid].description, _Revise(note, k + 1), S.prompts_dir,
                                PROMPT).value  # fmt: skip
        except LLMError:
            new = None
        if new is None or not new.attributes:
            break
        c = new
    return {"rounds": rounds, "final": c.model_dump(mode="json")}


def main(limit: int | None) -> list[str]:
    ids = sorted(contracts(loop.RUN))[:limit]
    with ProcessPoolExecutor(8) as ex:
        runs = dict(zip(ids, tqdm(ex.map(one, ids), total=len(ids), desc="verify+revise"),
                        strict=True))  # fmt: skip
    first = [r["rounds"][0] for r in runs.values() if r["rounds"]]
    checks = ("2NF", "3NF", "lossless_decomposition", "dependency_preservation")
    made = {i: compile_contract(Contract.model_validate(r["final"])) if r["final"] else None
            for i, r in runs.items()}  # fmt: skip
    with ThreadPoolExecutor(16) as ex:
        res = dict(zip(ids, tqdm(ex.map(lambda i: loop.verdict(i, made[i]), ids), total=len(ids),
                                 desc="judge"), strict=True))  # fmt: skip
    base = json.loads(Path("results/summaries/t72_loop_base.json").read_text())
    n = len(ids)
    lost = sum(base[i]["judged"] > v["judged"] for i, v in res.items())
    won = sum(v["judged"] > base[i]["judged"] for i, v in res.items())
    ok = [r["rounds"][-1] for r in runs.values() if r["rounds"]]
    old = contracts(loop.RUN)
    changed = sum(made[i] != compile_contract(c) for i, c in old.items() if i in made and c)
    stored = sum(base[i]["judged"] for i in ids) / n
    lines = [f"Items {n}; stored C5-GEPA judged pass {stored:.3f}.",
             "", "Their verifier on the stored contracts (first check):", "",
             "| check | contracts that pass |", "|---|---|"]  # fmt: skip
    lines += [f"| {k} | {sum(bool(r.get(k)) for r in first)} of {len(first)} |" for k in checks]
    lines += ["", f"Errors in the verifier: {sum('error' in r for r in first)}. Mean FDs per "
              f"contract: {sum(r.get('fds', 0) for r in first) / max(len(first), 1):.1f}. "
              f"Revisions per item: {sum(len(r['rounds']) - 1 for r in runs.values()) / n:.2f}. "
              f"Verified after the loop: {sum(all(r.get(k) for k in checks) for r in ok)} of "
              f"{len(ok)}. Contracts changed by the loop: {changed}.",
              "", f"Judged pass after the loop {sum(v['judged'] for v in res.values()) / n:.3f}:"
              f" lost {lost}, gained {won} against stored,"
              f" p = {mcnemar(lost, won):.4f}."]  # fmt: skip
    if limit is None:
        OUT.with_suffix(".json").write_text(json.dumps({"runs": runs, "verdicts": res}, indent=0))
    return lines


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    text = "\n".join(["# T97 the teammate's verifier on our contracts, with a revision loop "
                      f"({loop.RUN}, tuning split)", "", *main(limit)])  # fmt: skip
    if limit is None:
        OUT.with_suffix(".md").write_text(text + "\n")
    print(text)
