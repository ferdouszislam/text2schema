"""T100: version 2 of T97 (our contract, the teammate's verifier, a revision loop).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t100_combined_v2.py [N]
Names, FDs and the verifier are those of T97 (their repo is read only). Three changes:
  1. Lossless join per connected group. Tables that a foreign key links (directly or through
     other tables) form one group. Their lossless-join check runs on each group of two or more
     tables, with the FDs inside that group. Tables in different groups do not count as a
     lossless-join failure. Instead, when there are two or more groups, the revision gets a
     note: "these groups have no reference between them; add one if the requirements link
     them, else keep them as they are". 2NF, 3NF and dependency preservation are checked on
     the whole contract, as in T97.
  2. Guard. A revision that removes a column or a foreign key of the contract before it is
     rejected, and the loop stops with the contract before it.
  3. Their loop. The revision prompt holds every earlier contract with its problems, oldest
     first. The loop stops when a revision has the same columns, keys and foreign keys as the
     contract before it (their early stop compares the same things).
At most 3 checks, as in T97. Report: as T97, against base (stored C5-GEPA) and against T97.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

import t72_loop as loop
import t97_combined as t97
from t30_compile_contract import ITEMS, S, mcnemar
from t58_conventions import contracts
from t62_consensus import PROMPT
from t96_teammate import REPO
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.errors import LLMError
from t2s.extract import contract_call
from t2s.llm import LLMResponse
from t2s.model import Contract

OUT = Path("results/summaries/t100_combined_v2")
HEAD = ("Revision. Your earlier answers were the contracts below, oldest first, each with the "
        "problems that a verifier found in it. The verifier checks the tables against the "
        "functional dependencies below. Return the complete revised contract in the same "
        "format. Change only what the latest problems need. Keep every column and every "
        "reference unless a problem asks you to remove it.\n\n"
        "Functional dependencies:\n{fds}")  # fmt: skip
STEP = "\n\nAttempt {k}, contract:\n{contract}\n\nProblems:\n{problems}"


def groups(c: Contract) -> list[list[str]]:
    """Return the tables in groups that foreign keys connect (union-find on table names)."""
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


def problems(c: Contract, extracted: list[tuple[list[str], list[str]]]) -> tuple[list[str], int]:
    """Return the problems of the contract for the revision note, and the FD count."""
    from verifier import verify as their  # type: ignore[import-not-found]

    r, deps = t97.verify(c, extracted)
    kinds = ("2NF", "3NF", "dependency_preservation")
    out = [f"{k.replace('_', ' ')}: {v['message']}" for k in kinds
           for v in r["checks"][k]["violations"]]  # fmt: skip
    n, gs = t97.names(c), groups(c)
    lines = t97.relations(c, n).splitlines()
    for g in [g for g in gs if len(g) > 1]:
        sub = "\n".join(x for x in lines if x.split("(")[0] in g)
        cols = {v for a, v in n.items() if a.split(".")[0] in g}
        mine = [d for d in deps if set(_names(d)) <= cols]
        v = their.verify_schema(sub, mine)["checks"]["lossless_decomposition"]
        out += [f"lossless join: {x['message']}" for x in v["violations"]]
    if len(gs) > 1:
        names = "; ".join("{" + ", ".join(g) + "}" for g in gs)
        out.append(f"These groups of tables have no reference between them: {names}. If the "
                   "requirements link two of them, add the reference. If they do not, keep "
                   "them as they are.")  # fmt: skip
    return out, len(deps)


def _names(dep: str) -> list[str]:
    """Return the column names in an FD line '[A, B] -> [C]'."""
    return [x.strip() for x in dep.replace("[", ",").replace("]", ",").replace("->", ",")
            .split(",") if x.strip()]  # fmt: skip


def shape(c: Contract) -> tuple[frozenset[str], frozenset[str], frozenset[str]]:
    """Return the columns, keys and foreign keys of a contract, as sets of text."""
    return (frozenset(a.qname for a in c.attributes),
            frozenset(f"{k.table}{sorted(k.attrs)}{k.primary}" for k in c.keys),
            frozenset(f"{i.from_table}{i.from_attrs}{i.to_table}{i.to_attrs}"
                      for i in c.inclusions))  # fmt: skip


class _Revise:
    """A client view that adds the revision note to the contract prompt and to its version."""

    def __init__(self, note: str, k: int) -> None:
        self.note, self.k = note, k

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        from t59_coverage import CLIENT

        return CLIENT.complete(f"{prompt}\n\n{self.note}", f"{prompt_version}+nf2rev{self.k}",
                               purpose)  # fmt: skip


def revise(iid: str, history: list[tuple[Contract, list[str]]], fds: list[str]) -> Contract | None:
    """Return the model's revision of the last contract, given all earlier attempts."""
    note = HEAD.format(fds="\n".join(fds)) + "".join(
        STEP.format(k=k + 1, contract=c.model_dump_json(exclude={"source"}), problems="\n".join(p))
        for k, (c, p) in enumerate(history))  # fmt: skip
    try:
        new = contract_call(ITEMS[iid].description, _Revise(note, len(history)), S.prompts_dir,
                            PROMPT).value  # fmt: skip
    except LLMError:
        return None
    return new if new and new.attributes else None


def one(iid: str) -> dict[str, Any]:
    """Run the check and the revision loop on one stored contract."""
    sys.path.insert(0, str(REPO))
    c = contracts(loop.RUN)[iid]
    if c is None:
        return {"rounds": [], "final": None, "stop": "no contract"}
    extracted, stop = t97.theirs(iid), "limit"
    history: list[tuple[Contract, list[str]]] = []
    rounds: list[dict[str, Any]] = []
    for k in range(3):
        try:
            found, nfd = problems(c, extracted)
        except (ValueError, RuntimeError) as e:
            rounds.append({"error": str(e)[:200]})
            stop = "error"
            break
        rounds.append({"problems": len(found), "fds": nfd})
        if not found:
            stop = "verified"
            break
        if k == 2:
            break
        history.append((c, found))
        new = revise(iid, history, t97.fds(c, t97.names(c), extracted))
        if new is None:
            stop = "no revision"
            break
        if not shape(c)[0] <= shape(new)[0] or not shape(c)[2] <= shape(new)[2]:
            stop = "guard"
            break
        if shape(new) == shape(c):
            stop = "same"
            break
        c = new
    return {"rounds": rounds, "final": c.model_dump(mode="json"), "stop": stop}


def compare(res: dict[str, Any], name: str) -> str:
    """Return the paired test of res against the verdicts in a results file."""
    old = json.loads(Path(name).read_text())
    old = old.get("verdicts", old)
    lost = sum(old[i]["judged"] > v["judged"] for i, v in res.items())
    won = sum(v["judged"] > old[i]["judged"] for i, v in res.items())
    return f"lost {lost}, gained {won}, p = {mcnemar(lost, won):.4f}"


def main(limit: int | None) -> list[str]:
    ids = sorted(contracts(loop.RUN))[:limit]
    with ProcessPoolExecutor(8) as ex:
        runs = dict(zip(ids, tqdm(ex.map(one, ids), total=len(ids), desc="verify+revise"),
                        strict=True))  # fmt: skip
    made = {i: compile_contract(Contract.model_validate(r["final"])) if r["final"] else None
            for i, r in runs.items()}  # fmt: skip
    with ThreadPoolExecutor(16) as ex:
        res = dict(zip(ids, tqdm(ex.map(lambda i: loop.verdict(i, made[i]), ids), total=len(ids),
                                 desc="judge"), strict=True))  # fmt: skip
    old = contracts(loop.RUN)
    changed = sum(made[i] != compile_contract(c) for i, c in old.items() if i in made and c)
    stops: dict[str, int] = {}
    for r in runs.values():
        stops[r["stop"]] = stops.get(r["stop"], 0) + 1
    first = [r["rounds"][0] for r in runs.values() if r["rounds"]]
    n = len(ids)
    lines = [f"Items {n}. Stored contracts with no problem at the first check: "
             f"{sum(r.get('problems') == 0 for r in first)} of {len(first)}. How the loop "
             f"ended: {stops}. Contracts changed by the loop: {changed}.", "",
             f"Judged pass {sum(v['judged'] for v in res.values()) / n:.3f}; strict "
             f"{sum(v['strict'] for v in res.values()) / n:.3f}; no_nn "
             f"{sum(v['no_nn'] for v in res.values()) / n:.3f}."]  # fmt: skip
    if limit is None:
        lines += [f"Against stored C5-GEPA (0.750): "
                  f"{compare(res, 'results/summaries/t72_loop_base.json')}.",
                  f"Against T97 (0.770): "
                  f"{compare(res, 'results/summaries/t97_combined.json')}."]  # fmt: skip
        OUT.with_suffix(".json").write_text(json.dumps({"runs": runs, "verdicts": res}, indent=0))
    return lines


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    text = "\n".join(["# T100 version 2: our contract, the teammate's verifier, a guarded "
                      f"revision loop ({loop.RUN}, tuning split)", "", *main(limit)])  # fmt: skip
    if limit is None:
        OUT.with_suffix(".md").write_text(text + "\n")
    print(text)
