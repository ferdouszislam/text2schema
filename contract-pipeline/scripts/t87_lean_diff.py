"""T87: differential test of the Lean compiler (lean/T2S/Compile.lean) against compile.py.

Run: (cd lean && lake build) && PYTHONPATH=scripts uv run python scripts/t87_lean_diff.py
The Lean file states the compiler that lean/T2S/Proofs.lean proves things about. This script
runs it on every stored LLM contract in results/*.items.jsonl and checks that its output for
the fixed rule of T87 (an FD gives UNIQUE only when its two sides cover a primary key) is the
same multiset of rules as compile_contract in Python, which uses that rule since T87. It also
counts the contracts whose compiled rules differ under the rule before T87 ("old").
No LLM calls.
"""

import json
import subprocess
from collections import Counter
from pathlib import Path

from t2s.compile import compile_contract
from t2s.model import FD, Contract, Inclusion, Key, NotNull

EXE = Path("lean/.lake/build/bin/t2s-compile")


def rules(c: Contract) -> list[list[object]]:
    """Return the rules of c in the line format of lean/Main.lean."""
    out: list[list[object]] = []
    for r in c.constraints():
        match r:
            case Key():
                out.append(["key", r.table, r.attrs, r.primary])
            case FD():
                out.append(["fd", r.table, r.lhs, r.rhs])
            case Inclusion():
                out.append(["incl", r.from_table, r.from_attrs, r.to_table, r.to_attrs])
            case NotNull():
                out.append(["nn", r.table, r.attr])
    return out


def bag(rs: list[list[object]]) -> Counter[str]:
    return Counter(json.dumps(r) for r in rs)


def main() -> list[str]:
    cs = []
    for f in sorted(Path("results").glob("*.items.jsonl")):
        for line in f.read_text().splitlines():
            raw = json.loads(line).get("contract")
            if raw and raw.get("source") == "llm" and raw.get("attributes"):
                cs.append((f.name, Contract.model_validate(raw)))
    lines = [json.dumps({"attrs": [[a.table, a.name] for a in c.attributes], "rules": rules(c)})
             for _, c in cs]  # fmt: skip
    got = subprocess.run([str(EXE)], input="\n".join(lines) + "\n", capture_output=True,
                         text=True, check=True).stdout.splitlines()  # fmt: skip
    same = changed = 0
    kinds: Counter[str] = Counter()
    for (_, c), g in zip(cs, got, strict=True):
        res = json.loads(g)
        py = rules(compile_contract(c).as_contract())
        same += bag(py) == bag(res["fixed"])
        if bag(res["old"]) != bag(res["fixed"]):
            changed += 1
            diff = (bag(res["old"]) - bag(res["fixed"])) + (bag(res["fixed"]) - bag(res["old"]))
            kinds.update(json.loads(x)[0] for x in diff)
    runs = Counter(name for name, _ in cs)
    return [f"Contracts {len(cs)} from {len(runs)} result files.",
            f"Lean compiler (fixed rule) gives the same rules as compile.py: {same} of {len(cs)}.",
            f"Contracts whose compiled rules differ under the old rule: {changed}; changed rules "
            f"by kind: {dict(kinds)}."]  # fmt: skip


if __name__ == "__main__":
    text = "\n".join(["# T87 Lean compiler against compile.py", "", *main()])
    Path("results/summaries/t87_lean_diff.md").write_text(text + "\n")
    print(text)
