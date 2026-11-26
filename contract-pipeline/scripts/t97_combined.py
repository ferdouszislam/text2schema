"""T97: the teammate's Z3 verifier (T96) as a check on our contracts, with a revision loop.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t97_combined.py [N]
For each tuning item, the stored C5-GEPA contract goes to their verify_schema
(third_party/ferdous_text2schema, through t2s.nfverify): 2NF, 3NF, lossless join and
dependency preservation.
  Names. Their verifier treats one name in two tables as one attribute. A column is named
  Table.column; a foreign-key column takes the name of the key column it references, so that
  the tables join on it (not when that name is already in the table: a self-reference, or two
  references to one table).
  The names and the FDs are those of t2s.nf_loop:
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
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

import t72_loop as loop
from t30_compile_contract import ITEMS, S, mcnemar
from t58_conventions import contracts
from t62_consensus import PROMPT
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.errors import LLMError
from t2s.extract import contract_call
from t2s.llm import LLMResponse, load_prompt
from t2s.model import Contract
from t2s.nf_loop import verify
from t2s.nfverify import Pairs, extracted_fds

OUT = Path("results/summaries/t97_combined")
NOTE = (
    "Revision. Your earlier answer was the contract below. A verifier checked its tables "
    "against the functional dependencies below and found the problems below. Return the "
    "complete revised contract in the same format. Change only what the problems need.\n\n"
    "Contract:\n{contract}\n\nFunctional dependencies:\n{fds}\n\nProblems:\n{feedback}"
)


def theirs(iid: str) -> Pairs:
    """Return the FDs that the extraction call lists for the item (cached in T96)."""
    from t59_coverage import CLIENT

    version, body = load_prompt(Path("prompts/fd_extract_teammate.txt"))
    spec = json.dumps({"database_specification": ITEMS[iid].description}, ensure_ascii=False)
    try:
        return extracted_fds(CLIENT.complete(f"{body.strip()}\n\n{spec}", version,
                                             "teammate").content)  # fmt: skip
    except LLMError:
        return []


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
