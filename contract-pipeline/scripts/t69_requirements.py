"""T69: validate the requirement check (t2s.eval.requirements) against the audit verdicts.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t69_requirements.py \
       dev|test [MODEL REASONING]
  dev   tuning split: the 30 T50 audit items and all other items (develop here only)
  test  held-out split: the 60 T53 audit items and all other items (run once, frozen)
The schemas are the stored final-c5-gepa schemas. Two calls per item with the judge model, not
the model that wrote the schema: the checklist of the text (prompts/requirements.txt, no schema
and no gold in the prompt; repeated entries are dropped), then the location of each entry in the
schema (prompts/locate.txt). The check itself has no LLM call. A third call (prompts/repeat.txt)
is made only for a table whose key allows one row for each pair of records (rule R2): does the
text need more? An item passes when no entry fails and no such key limits.
Truth: an audited strict failure is correct when it has no MISS or WRONG unit. Reports the
confusion matrix, accuracy and Cohen's kappa on the audited items, the pass rate of the strict
passes (they must pass) and of all items, and each disagreement with its failed entries.
"""

import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from t30_compile_contract import ITEMS
from t50_audit_pack import RUN, population, show
from t54_semantic import SPLITS, kappa, truth

from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.requirements import KINDS, Req, Where, check, dedupe, describe, grounding, limits
from t2s.extract import parse_json
from t2s.llm import LLMClient, load_prompt
from t2s.model import Schema
from t2s.run import tune_ids

REQ_V, REQ_T = load_prompt(Path("prompts/requirements.txt"))
LOC_V, LOC_T = load_prompt(Path("prompts/locate.txt"))
REP_V, REP_T = load_prompt(Path("prompts/repeat.txt"))


def _entries(client: LLMClient, prompt: str, version: str) -> list[Req] | None:
    try:
        got = parse_json(client.complete(prompt, version, "judge").content).get("requirements")
    except (LLMError, LLMResponseError):
        return None
    return [r for r in got or [] if isinstance(r, dict) and r.get("kind") in KINDS
            and "thing" in r]  # fmt: skip


def checklist(client: LLMClient, iid: str) -> list[Req] | None:
    """Return the checklist entries of one text, without repeats; None on a failed call."""
    return dedupe(_entries(client, REQ_T.format(description=ITEMS[iid].description), REQ_V) or
                  []) or None  # fmt: skip


def locate(client: LLMClient, iid: str, s: Schema, reqs: list[Req]) -> list[Where] | None:
    """Return the location of each entry in the schema; None on a failed call."""
    lines = "\n".join(f"r{n}: {describe(r)}" for n, r in enumerate(reqs))
    prompt = LOC_T.format(description=ITEMS[iid].description, schema="\n".join(show(s)),
                          requirements=lines)  # fmt: skip
    try:
        got = parse_json(client.complete(prompt, LOC_V, "judge").content)
    except (LLMError, LLMResponseError):
        return None
    out = []
    for n in range(len(reqs)):
        w = got.get(f"r{n}") or {}
        w = {"at": w} if isinstance(w, list) else w if isinstance(w, dict) else {}
        out.append({k: [str(x) for x in w.get(k) or []] for k in ("at", "to")})
    return out


def repeats(client: LLMClient, iid: str, s: Schema, table: str) -> bool:
    """Return True when the judge says that the text needs more than one row for a pair."""
    line = next(x for t, x in zip(s.tables, show(s), strict=True) if t.name == table)
    prompt = REP_T.format(description=ITEMS[iid].description, table=line)
    try:
        return parse_json(client.complete(prompt, REP_V, "judge").content).get("repeat") is True
    except (LLMError, LLMResponseError):
        return False


def judge(client: LLMClient, iid: str, s: Schema) -> tuple[list[str], float] | None:
    """Return the failed entries (as text) and the grounding of one schema; None on no answer."""
    reqs = checklist(client, iid)
    where = locate(client, iid, s, reqs) if reqs else None
    if reqs is None or where is None:
        return None
    v = check(reqs, where, s)
    bad = [f"{describe(r)} [{x}]" for r, x in zip(reqs, v, strict=True) if x]
    lim = [f"{t}: a key allows one row for each pair" for t in limits(reqs, where, s)
           if repeats(client, iid, s, t)]  # fmt: skip
    return [f"{len(reqs)}", *bad, *lim], grounding(where, v, s)


def run(split: str, model: str, reasoning: str) -> list[str]:
    labels, held_out, v2 = SPLITS[split]
    client = LLMClient(load_settings(judge_model=model, judge_reasoning=reasoning,
                                     max_tokens=16384))  # fmt: skip
    want = truth(labels)
    failed = {r["item_id"] for r, _, _ in population(held_out, v2)[1]}
    st = load_settings()
    tune = set(tune_ids(list(ITEMS), st.split_size, st.split_seed))
    recs = [json.loads(x) for x in Path(f"results/{RUN}.items.jsonl").read_text().splitlines()]
    todo = {r["item_id"]: Schema.model_validate(r["final_schema"]) for r in recs
            if (r["item_id"] in tune) != held_out and r.get("final_schema")}  # fmt: skip
    with ThreadPoolExecutor(8) as ex:
        res = dict(zip(todo, ex.map(lambda i: judge(client, i, todo[i]), todo), strict=True))
    got = {i: r for i, r in res.items() if r is not None}
    ok = {i: len(r[0]) == 1 for i, r in got.items()}
    pairs = [(want[i], ok[i]) for i in want if i in ok]
    c, passes = Counter(pairs), [i for i in ok if i not in failed]
    n = sum(int(r[0][0]) for r in got.values())
    bad = sum(len(r[0]) - 1 for r in got.values())
    why = Counter(x.rsplit("[", 1)[1].rstrip("]") if x.endswith("]") else "key limits a pair"
                  for r in got.values() for x in r[0][1:])  # fmt: skip
    used = ", ".join([REQ_V, LOC_V, REP_V])
    lines = [f"# T69 requirement check vs audit verdicts ({split}; {used}, {model}, "
             f"reasoning {reasoning})", "",
             "| audit \\ requirement check | pass | fail |", "|---|---|---|",
             f"| correct | {c[(True, True)]} | {c[(True, False)]} |",
             f"| model error | {c[(False, True)]} | {c[(False, False)]} |", "",
             f"Audited items {len(pairs)}: accuracy "
             f"{sum(a == b for a, b in pairs) / len(pairs):.2f}, kappa {kappa(pairs):.2f}.",
             f"Strict passes {len(passes)}: requirement pass {sum(ok[i] for i in passes)}.",
             f"All items with a schema {len(todo)}: no answer {len(todo) - len(got)}; pass rate "
             f"{sum(ok.values()) / len(got):.3f}; entries per item {n / len(got):.1f}; "
             f"satisfied entries {1 - bad / n:.3f}; mean grounding "
             f"{sum(r[1] for r in got.values()) / len(got):.3f}.",
             f"Failed entries by reason: {dict(why.most_common())}.", "",
             "## Disagreements with the audit", ""]  # fmt: skip
    lines += [f"- {i} audit {'correct' if want[i] else 'error'}: "
              f"{'; '.join(got[i][0][1:]) or 'requirement pass'}"
              for i in sorted(want) if i in ok and want[i] != ok[i]]  # fmt: skip
    lines += ["", "## Strict passes that fail the requirement check", ""]
    return lines + [f"- {i}: {'; '.join(got[i][0][1:])}" for i in sorted(passes) if not ok[i]]


if __name__ == "__main__":
    split = sys.argv[1]
    model, reasoning = sys.argv[2:4] if len(sys.argv) > 3 else ("gemma-4-31b", "medium")
    text = "\n".join([*run(split, model, reasoning), ""])
    Path(f"results/summaries/t69_requirements_{split}_{model}_{reasoning}.md").write_text(text)
    print(text)

# Tried on the tuning audit and not kept (accuracy, kappa on the 30 audited items; kept: 0.87,
# 0.68): a checklist prompt with more rules against over-reach and for recall (0.67, 0.26), and
# that prompt with a second call that lists what the first list lacks (0.63, 0.31).
