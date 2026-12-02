"""T33: can an LLM answer the T32 counterexample questions? Gold is the reference answer.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t33_ask_llm.py N
For the first N items of tune-t4-vote5: each non-NotNull rule of the sample union gets one
question, an instance that keeps the other union rules and breaks this one (Z3, k = 3). The
judge answers with judge-v1 (allowed unless ruled out) and judge-v2 (neutral). A rule stays
when the answer is FORBIDDEN. The kept contract is compiled (T30) and scored.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from t27_contract_fv import records, samples, support
from t30_compile_contract import EMBED, ITEMS, compile_contract
from t32_disambiguate import gold_says_forbidden, keep

from t2s.align import align
from t2s.config import load_settings
from t2s.eval.metrics import contract_metrics
from t2s.feedback import table_text, tables_of
from t2s.judge import verdict
from t2s.llm import LLMClient, load_prompt
from t2s.model import Contract, NotNull
from t2s.verify.check import check_contracts

CLIENT = LLMClient(load_settings(judge_model="gpt-oss-120b", judge_reasoning="low"))
PROMPTS = {
    v: load_prompt(Path(f"prompts/{f}.txt")) for v, f in (("v1", "judge"), ("v2", "judge_v2"))
}
OUT = Path("results/summaries/t33_ask_llm.md")


def question(union: Contract, i: int) -> str | None:
    """Return the data that breaks rule i and keeps the others, or None when none exists."""
    rules = union.constraints()
    others = keep(union, [r for j, r in enumerate(rules) if j != i])
    res = check_contracts(others, keep(union, [rules[i]]), 3, 10)
    v = next((v for v in res.violations if v.direction == "too_weak"), None)
    return (
        None
        if v is None
        else "\n\n".join(table_text(v.instance, t) for t in tables_of(v.constraint))
    )


def ask(desc: str, data: str, ver: str) -> str | None:
    version, template = PROMPTS[ver]
    return verdict(
        CLIENT.complete(template.format(description=desc, data=data), version, "judge").content
    )


Answers = list[tuple[bool, str | None, str | None]]


def item(x: dict[str, object]) -> tuple[Answers, dict[str, bool]] | None:
    ss = samples(x)
    if len(ss) < 2:
        return None
    gold = ITEMS[str(x["item_id"])].gold_schema
    desc = ITEMS[str(x["item_id"])].description
    union, count = support(ss)
    rules = union.constraints()
    nn = [r for j, r in enumerate(rules) if isinstance(r, NotNull) and count[j] * 2 > len(ss)]
    out: Answers = []
    kept: dict[str, list[object]] = {"sample0": [], "oracle": [], "v1": [], "v2": []}
    for i, r in enumerate(union.constraints()):
        if isinstance(r, NotNull):
            continue
        data = question(union, i)
        truth = gold_says_forbidden(union, r, gold)
        a1, a2 = (ask(desc, data, "v1"), ask(desc, data, "v2")) if data else ("FORBIDDEN",) * 2
        out.append((truth, a1, a2))
        for k, yes in (("oracle", truth), ("v1", a1 == "FORBIDDEN"), ("v2", a2 == "FORBIDDEN")):
            if yes:
                kept[k].append(r)
    passed = {}
    for k, rs in kept.items():
        c = ss[0] if k == "sample0" else keep(union, [*rs, *nn])
        sch = compile_contract(c)
        passed[k] = bool(
            contract_metrics(sch, gold, align(sch, gold, EMBED), 3, 10)["gold_pass_no_nn"]
        )
    return out, passed


def main(n: int) -> None:
    xs = records("tune-t4-vote5")[:n]
    with ThreadPoolExecutor(4) as ex:
        res = [r for r in ex.map(item, xs) if r is not None]
    ans = [a for r, _ in res for a in r]
    lines = ["# T33 LLM answers to counterexample questions (gold as reference)", "",
             f"Items: {len(res)}; questions: {len(ans)}; gold says forbidden: "
             f"{sum(t for t, _, _ in ans)}", "",
             "| prompt | accuracy | FORBIDDEN answers | forbidden recall | forbidden precision |",
             "|---|---|---|---|---|"]  # fmt: skip
    for ver in ("v1", "v2"):
        said = [(t, (a1 if ver == "v1" else a2) == "FORBIDDEN") for t, a1, a2 in ans]
        tp = sum(t and f for t, f in said)
        nf, nt = sum(f for _, f in said), sum(t for t, _ in said)
        acc = sum(t == f for t, f in said) / len(said)
        lines.append(
            f"| {ver} | {acc:.3f} | {nf} | {tp / max(nt, 1):.3f} | {tp / max(nf, 1):.3f} |"
        )
    lines += ["", "| contract | gold pass no_nn (compiled) |", "|---|---|"]
    for k in ("sample0", "oracle", "v1", "v2"):
        lines.append(f"| {k} | {sum(p[k] for _, p in res) / len(res):.3f} |")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(int(sys.argv[1]))
