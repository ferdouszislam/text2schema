"""T88: the questions of T83 answered without gold: a least-commitment default, and quotes.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t88_grounded.py A|B|C [test]
"test" runs the held-out split (run once); files then end in _test.
The loop is that of T83 (Z3 classes of nine designs, the stored class first, one question per
pair of classes on the first rule that only one of them has); only the answer changes.
  A  the default: the rule is not needed (keep the design without it). No LLM call.
  B  a judge (gpt-oss-120b, medium, prompts/grounded_v1.txt) reads the text and the rule in
     words. The rule is needed only when the judge copies a sentence that states it, the
     sentence is in the text (same words, case and spaces aside), and it names the table or a
     column of the rule. Else the default of A.
  C  as B, but with no accepted quote the question gets no answer: the loop of T83 goes to
     the next rule, and with no answered rule the first design of the pair stays.
Why: in T82 the judge said FORBIDDEN (the rule is needed) 1227 times and ALLOWED 309 times; in
T83, gold needed 74 of 212 answered rules on tuning (196 of 552 on held-out). The model adds
rules that the text does not ask for.
The report is that of T83, with the answers given, and for each question the gold answer of
T83 (recorded only, not used): "gold G said S" counts the questions where gold says G (None:
gold cannot answer) and the variant says S.
"""

import re
import sys
from pathlib import Path

import t72_loop as loop
import t83_oracle as t83
from t30_compile_contract import ITEMS

from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.llm import LLMClient, load_prompt
from t2s.model import FD, Constraint, Inclusion, Key, NotNull, Schema

ASK = LLMClient(load_settings(judge_model="gpt-oss-120b", judge_reasoning="medium",
                              max_tokens=16384))  # fmt: skip
VERSION, TEMPLATE = load_prompt(Path("prompts/grounded_v1.txt"))


def words(r: Constraint) -> str:
    """Return the rule in words."""
    match r:
        case Key():
            return f"In {r.table}, no two rows have the same {', '.join(r.attrs)}."
        case FD():
            return (f"In {r.table}, rows with the same {', '.join(r.lhs)} have the same "
                    f"{', '.join(r.rhs)}.")  # fmt: skip
        case Inclusion():
            return (f"Each {', '.join(r.from_attrs)} in {r.from_table} is a "
                    f"{', '.join(r.to_attrs)} in {r.to_table}.")  # fmt: skip
        case NotNull():
            return f"Each row of {r.table} has a {r.attr}."


def norm(s: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", s.lower()))


def stated(iid: str, r: Constraint, text: str) -> bool:
    """Return True when the last line quotes a sentence of the text that names the rule."""
    last = text.strip().splitlines()[-1] if text.strip() else ""
    if not last.upper().startswith("QUOTE:"):
        return False
    quote = norm(last[6:])
    ids = [x for v in r.model_dump().values() for x in (v if isinstance(v, list) else [v])]
    names = {w for x in ids if isinstance(x, str) for w in norm(x).split() if len(w) > 2}
    return (
        len(quote) > 10
        and quote in norm(ITEMS[iid].description)
        and bool(names & set(quote.split()))
    )


def default(iid: str, x: Schema, r: Constraint) -> bool:
    """A: the rule is not needed."""
    return False


def grounded(iid: str, x: Schema, r: Constraint) -> bool:
    """B: the rule is needed only with a quote from the text that the checks accept."""
    prompt = TEMPLATE.format(description=ITEMS[iid].description, rule=words(r))
    try:
        got = stated(iid, r, ASK.complete(prompt, VERSION, "judge").content)
    except (LLMError, LLMResponseError):
        got = False
    t83.STATS[f"quoted {got}"] += 1
    return got


def abstain(iid: str, x: Schema, r: Constraint) -> bool | None:
    """C: as B, but with no accepted quote the question gets no answer (T83 goes to the next)."""
    return grounded(iid, x, r) or None


GOLD = t83.needed


def watched(f: object) -> object:
    """Return the answer function f that also records the gold answer of each question."""

    def ask(iid: str, x: Schema, r: Constraint) -> bool | None:
        said: bool | None = f(iid, x, r)  # type: ignore[operator]
        t83.STATS[f"gold {GOLD(iid, x, r)} said {said}"] += 1
        return said

    return ask


if __name__ == "__main__":
    variant = sys.argv[1]
    t83.needed = watched({"A": default, "B": grounded, "C": abstain}[variant])  # type: ignore[assignment]
    loop.HELD_OUT = sys.argv[2:] == ["test"]
    tag = ("_test" if loop.HELD_OUT else "") + f"_{variant}"
    split = "held-out" if loop.HELD_OUT else "tuning"
    lines = t83.main()
    title = f"# T88 questions answered without gold, variant {variant}: {loop.RUN}, {split} split"
    text = "\n".join([title, "", *lines, "", f"Answers: {dict(t83.STATS)}."])
    Path(f"results/summaries/t88_grounded{tag}.md").write_text(text + "\n")
    print(text)
