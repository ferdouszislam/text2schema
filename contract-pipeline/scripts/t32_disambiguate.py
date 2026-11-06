"""T32: ask about rules with Z3 counterexamples, gold as the oracle (upper bound of asking).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t32_disambiguate.py
Candidates: the union of the 5 stage-2 samples of the vote-5 runs, with Z3 support counts
(T27). For a rule r, the question is a small instance that breaks r; the oracle answers
"forbidden" when gold implies r. NotNull rules follow the majority and are not asked.
Each contract is compiled (T30) and scored. Strategies:
  sample0   the first sample, no questions
  majority  rules that at least 3 of the samples imply, no questions
  no_unique majority without non-primary keys (UNIQUE), no questions
  ask_unique majority without UNIQUE, plus the UNIQUE keys that the oracle keeps
  disputed  unanimous rules, plus disputed rules that the oracle keeps
  all       every union rule that the oracle keeps
"""

from pathlib import Path

from t27_contract_fv import _field, records, samples, support
from t30_compile_contract import EMBED, ITEMS, compile_contract

from t2s.align import align
from t2s.eval.contract_score import score_contract
from t2s.eval.metrics import contract_metrics
from t2s.model import Contract, Key, NotNull, Schema

OUT = Path("results/summaries/t32_disambiguate.md")
NAMES = ("sample0", "majority", "no_unique", "ask_unique", "disputed", "all")


def keep(c: Contract, rules: list[object]) -> Contract:
    out = Contract(attributes=c.attributes, source="llm")
    for r in rules:
        f = next(iter(_field(r)))  # type: ignore[arg-type]
        setattr(out, f, [*getattr(out, f), r])
    return out


def gold_says_forbidden(c: Contract, r: object, gold: Schema) -> bool:
    s = score_contract(keep(c, [r]), gold, EMBED)
    return not s.extra and s.coverage > 0


Counts = dict[str, int]


def strategies(ss: list[Contract], gold: Schema) -> tuple[dict[str, Contract], Counts, Counts]:
    union, count = support(ss)
    rules = union.constraints()
    n = len(ss)
    nn = [r for i, r in enumerate(rules) if isinstance(r, NotNull) and count[i] * 2 > n]
    ask = [(i, r) for i, r in enumerate(rules) if not isinstance(r, NotNull)]
    disputed = [(i, r) for i, r in ask if 0 < count[i] < n]
    ok = {i for i, r in ask if gold_says_forbidden(union, r, gold)}
    out = {
        "sample0": ss[0],
        "majority": keep(union, [r for i, r in ask if count[i] * 2 > n] + nn),
        "no_unique": keep(union, [r for i, r in ask if count[i] * 2 > n and not _unique(r)] + nn),
        "ask_unique": keep(union, [r for i, r in ask if _keep_unique(r, i, ok, count[i], n)] + nn),
        "disputed": keep(union, [r for i, r in ask if count[i] == n or i in ok] + nn),
        "all": keep(union, [r for i, r in ask if i in ok] + nn),
    }  # fmt: skip
    n_unique = sum(_unique(r) for _, r in ask)
    kinds: Counts = {}
    for i, r in ask:
        k = _kind(r)
        kinds[f"{k} total"] = kinds.get(f"{k} total", 0) + 1
        kinds[f"{k} wrong"] = kinds.get(f"{k} wrong", 0) + (i not in ok)
    return out, {"ask_unique": n_unique, "disputed": len(disputed), "all": len(ask)}, kinds


def _kind(r: object) -> str:
    if isinstance(r, Key):
        return "primary key" if r.primary else "UNIQUE key"
    return type(r).__name__


def _keep_unique(r: object, i: int, ok: set[int], support: int, n: int) -> bool:
    """Ask the oracle about a UNIQUE key; keep any other rule by majority."""
    return i in ok if _unique(r) else support * 2 > n


def _unique(r: object) -> bool:
    return isinstance(r, Key) and not r.primary


def main() -> None:
    hits = {k: [0, 0] for k in NAMES}
    asked = {"ask_unique": 0, "disputed": 0, "all": 0}
    kinds: dict[str, int] = {}
    n = 0
    for run in ("tune-t4-vote5", "heldout-t4"):
        for x in records(run):
            ss = samples(x)
            if len(ss) < 2:
                continue
            gold = ITEMS[str(x["item_id"])].gold_schema
            cs, q, ks = strategies(ss, gold)
            for k, v in ks.items():
                kinds[k] = kinds.get(k, 0) + v
            n += 1
            for k in q:
                asked[k] += q[k]
            for k, c in cs.items():
                sch = compile_contract(c)
                m = contract_metrics(sch, gold, align(sch, gold, EMBED), 3, 10)
                hits[k][0] += m["gold_pass_no_nn"]
                hits[k][1] += m["gold_pass_full"]
    lines = ["# T32 counterexample questions with a gold oracle (compiled contracts)", "",
             f"Items: {n} (vote-5 runs, tune and held-out).", "",
             "| strategy | questions per item | gold pass no_nn | gold pass full |",
             "|---|---|---|---|"]  # fmt: skip
    for k in NAMES:
        qs = f"{asked[k] / n:.1f}" if k in asked else "0"
        lines.append(f"| {k} | {qs} | {hits[k][0] / n:.3f} | {hits[k][1] / n:.3f} |")
    lines += ["", "Union rules by type (NotNull left out); wrong = not implied by gold:", "",
              "| rule type | rules | wrong | share wrong |", "|---|---|---|---|"]  # fmt: skip
    for k in sorted({k.rsplit(" ", 1)[0] for k in kinds}):
        tot, bad = kinds[f"{k} total"], kinds[f"{k} wrong"]
        lines.append(f"| {k} | {tot} | {bad} | {bad / tot:.1%} |")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
