"""T100: version 2 of T97 (our contract, the teammate's verifier, a revision loop).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t100_combined_v2.py [N]
The pipeline is t2s.nf_loop (the verifier is in third_party/). Against T97, three changes:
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
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.errors import LLMError
from t2s.extract import contract_call
from t2s.llm import LLMResponse
from t2s.model import Contract
from t2s.nf_loop import History, normalize, note

OUT = Path("results/summaries/t100_combined_v2")


class _Revise:
    """A client view that adds the revision note to the contract prompt and to its version."""

    def __init__(self, note: str, k: int) -> None:
        self.note, self.k = note, k

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        from t59_coverage import CLIENT

        return CLIENT.complete(f"{prompt}\n\n{self.note}", f"{prompt_version}+nf2rev{self.k}",
                               purpose)  # fmt: skip


def one(iid: str) -> dict[str, Any]:
    """Run the check and the revision loop of t2s.nf_loop on one stored contract."""
    c = contracts(loop.RUN)[iid]
    if c is None:
        return {"rounds": [], "final": None, "stop": "no contract"}

    def revise(history: History, deps: list[str]) -> Contract | None:
        try:
            new = contract_call(ITEMS[iid].description, _Revise(note(history, deps), len(history)),
                                S.prompts_dir, PROMPT).value  # fmt: skip
        except LLMError:
            return None
        return new if new and new.attributes else None

    final, rounds, stop = normalize(c, t97.theirs(iid), revise)
    return {"rounds": rounds, "final": final.model_dump(mode="json"), "stop": stop}


def compare(res: dict[str, Any], name: str) -> str:
    """Return the judged pass in a results file and the paired test of res against it."""
    old = json.loads(Path(name).read_text())
    old = old.get("verdicts", old)
    lost = sum(old[i]["judged"] > v["judged"] for i, v in res.items())
    won = sum(v["judged"] > old[i]["judged"] for i, v in res.items())
    rate = sum(old[i]["judged"] for i in res) / len(res)
    return f"({rate:.3f}): lost {lost}, gained {won}, p = {mcnemar(lost, won):.4f}"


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
        lines += [f"Against stored C5-GEPA "
                  f"{compare(res, 'results/summaries/t72_loop_base.json')}.",
                  f"Against T97 "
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
