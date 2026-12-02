"""T70: a pack to audit the requirement-check judge (T69) by hand, and the audit summary.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t70_judge_pack.py pack
     PYTHONPATH=scripts uv run python scripts/t70_judge_pack.py summary
  pack     N tuning items (seed SEED) of final-c5-gepa with a schema: the text, the schema, and
           each checklist entry with its quote, its location and the verdict of the check; the
           tables that limits() lists with the answer of the judge. Calls come from the cache.
  summary  counts of the labels in data/audit/t70_labels.jsonl (no LLM calls).
Labels, one line per checklist entry ("unit": item#n):
  "entry"  OK the text requires it | OVER the text does not require it (a design choice or an
           invention) | WRONG it states the text wrongly
  "loc"    OK the location (or the empty location) is right | MISSED the schema stores it and
           the judge gave no location | WRONG the location does not store it
  "check"  OK the verdict of the check is right for this schema | BAD it is not
  "num"    BAD (optional) the entry is right but states a number that the text does not
One line per item ("unit": item#item): "missed" lists the requirements of the text that the
checklist does not have; "verdict" is the auditor's verdict of the schema (correct or error,
by the T50 rubric); "metric" is the pass or fail of the requirement check.
"""

import json
import random
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import ITEMS
from t50_audit_pack import RUN, show
from t69_requirements import checklist, locate, repeats

from t2s.config import load_settings
from t2s.eval.requirements import check, describe, limits
from t2s.llm import LLMClient
from t2s.model import Schema
from t2s.run import tune_ids

N, SEED = 12, 70
LABELS = Path("data/audit/t70_labels.jsonl")


def pack() -> str:
    st = load_settings(judge_model="gpt-oss-120b", judge_reasoning="medium", max_tokens=16384)
    client = LLMClient(st)
    tune = set(tune_ids(list(ITEMS), st.split_size, st.split_seed))
    recs = [json.loads(x) for x in Path(f"results/{RUN}.items.jsonl").read_text().splitlines()]
    pool = sorted(r["item_id"] for r in recs if r["item_id"] in tune and r.get("final_schema"))
    by_id = {r["item_id"]: r for r in recs}
    out = [f"# T70 pack: {N} tuning items, seed {SEED}", ""]
    for iid in random.Random(SEED).sample(pool, N):
        s = Schema.model_validate(by_id[iid]["final_schema"])
        reqs = checklist(client, iid)
        where = locate(client, iid, s, reqs) if reqs else None
        if reqs is None or where is None:
            out += [f"## {iid}", "no answer", ""]
            continue
        v = check(reqs, where, s)
        lim = {t: repeats(client, iid, s, t) for t in limits(reqs, where, s)}
        bad = any(v) or any(lim.values())
        out += [f"## {iid} (metric: {'fail' if bad else 'pass'})", "",
                ITEMS[iid].description, "", "Schema:", *show(s), "", "Entries:"]  # fmt: skip
        for n, (r, w, x) in enumerate(zip(reqs, where, v, strict=True)):
            loc = ", ".join(w["at"]) + (" || " + ", ".join(w["to"]) if w["to"] else "")
            out.append(f"- #{n} {describe(r)} \"{r.get('quote', '')}\" @ {loc or '-'} => "
                       f"{x or 'ok'}")  # fmt: skip
        out += [f"- limit {t}: judge says repeat = {a}" for t, a in lim.items()] + [""]
    return "\n".join(out)


def summary() -> str:
    rows = [json.loads(x) for x in LABELS.read_text().splitlines()]
    items = [r for r in rows if r["unit"].endswith("#item")]
    units = [r for r in rows if not r["unit"].endswith("#item")]
    lines = [f"# T70 hand audit of the requirement-check judge ({len(items)} tuning items, "
             f"{len(units)} checklist entries)", ""]  # fmt: skip
    for key in ("entry", "loc", "check"):
        c = Counter(r[key] for r in units)
        lines.append(f"- {key}: " + ", ".join(f"{k} {n} ({n / len(units):.2f})"
                                               for k, n in c.most_common()))  # fmt: skip
    lines.append(
        f"- relation entries with a number that the text does not state: "
        f"{sum(r.get('num') == 'BAD' for r in units)}"
    )
    missed = sum(len(r["missed"]) for r in items)
    ok = sum(r["entry"] == "OK" for r in units)
    agree = sum((r["verdict"] == "correct") == (r["metric"] == "pass") for r in items)
    lines += [f"- requirements of the text that the checklist does not have: {missed} "
              f"(checklist recall {ok / (ok + missed):.2f})",
              f"- item verdict: metric and auditor agree on {agree} of {len(items)}; auditor "
              f"correct {sum(r['verdict'] == 'correct' for r in items)}, metric pass "
              f"{sum(r['metric'] == 'pass' for r in items)}", "", "## Item notes", ""]  # fmt: skip
    lines += [f"- {r['unit']} auditor {r['verdict']}, metric {r['metric']}: {r['note']}"
              for r in items]  # fmt: skip
    return "\n".join([*lines, ""])


if __name__ == "__main__":
    name = sys.argv[1]
    text = pack() if name == "pack" else summary()
    Path(f"results/summaries/t70_judge_{name}.md").write_text(text)
    print(text)
