"""Studio tab "Rubric judge" (the judged pass of T55 and T72), and the page of saved grades.

The judge is frozen: gemma-4-31b, medium, 5 votes, prompts/audit_judge_v2.txt. A program lists
the differences between the generated schema and the gold schema as error units. The judge
reads the text and gives each unit one label. The schema passes when no unit is MISS or WRONG.
The scripts must be on the Python path.
"""

import importlib
from collections import Counter

import streamlit as st

from t2s.dashboard import steps
from t2s.model import Schema

MEANING = {
    "MISS": "the text needs it and the schema has nothing equal (fails)",
    "WRONG": "the rule is against the text, and gold is right (fails)",
    "CONV": "the text allows both designs",
    "SCORER": "the schema has it under another name; the comparison missed it",
    "GOLD": "the text does not support the gold element",
    "NONE": "the judge gave no label",
}


def tab_rubric(key: str, iid: str, schema: Schema, has_gold: bool) -> None:
    """Draw the tab for the schema of one benchmark item."""
    st.caption("Step 8. The headline metric. A program lists each difference from the gold "
               "schema as an error unit; the frozen judge labels each unit from the text. "
               "The schema passes when no unit is MISS or WRONG.")  # fmt: skip
    if not has_gold:
        st.info("This step needs a benchmark item: the error units come from the gold schema.")
        return
    try:
        loop, t55 = importlib.import_module("t72_loop"), importlib.import_module("t55_judge")
    except ImportError:
        st.warning("The scripts are not on the Python path. Start with PYTHONPATH=scripts.")
        return
    us: list[str] = loop.units(schema, loop.ITEMS[iid].gold_schema, v2=True)[0]
    st.metric("Error units", len(us))
    if not us:
        st.success("No difference from gold: the schema passes with no judge call.")
        return
    n = t55.FROZEN[2]
    if st.button(f"Run the rubric judge ({n} votes, one call each)", key=f"b{key}", type="primary"):
        bar = st.progress(0.0, "Judge votes...")
        votes = []
        for k in range(n):
            votes.append(t55.ask(loop.JUDGE, iid, schema, us, k))
            bar.progress((k + 1) / n, f"Vote {k + 1} of {n}")
        st.session_state[f"rubric/{key}"] = votes
    got: list[list[str]] | None = st.session_state.get(f"rubric/{key}")
    if got is None:
        st.dataframe([{"unit": u} for u in us], hide_index=True, use_container_width=True)
        return
    cols = list(zip(*got, strict=True))
    labels = [Counter(col).most_common(1)[0][0] for col in cols]
    bad = sum(x in t55.BAD for x in labels)
    (st.error if bad else st.success)(f"Judged {'FAIL' if bad else 'PASS'}: {bad} failing unit(s).")
    st.dataframe([{"unit": u, "label": x, "votes": " ".join(col), "meaning": MEANING.get(x, "")}
                  for u, x, col in zip(us, labels, cols, strict=True)],
                 hide_index=True, use_container_width=True)  # fmt: skip


def page_grades() -> None:
    st.header("My grades", anchor=False)
    grades = list(steps.load_grades().values())
    if not grades:
        st.info("No grades yet. Open an item, go to the Grade step, and save a grade.")
        return
    for col, v in zip(st.columns(3), ("correct", "one model error", "model errors"), strict=True):
        col.metric(v.capitalize(), sum(g["verdict"] == v for g in grades))
    st.dataframe([{"Item": g["key"], "Verdict": g["verdict"], "Note": g.get("note", ""),
                   "Saved": g["time"]} for g in reversed(grades)],
                 hide_index=True, use_container_width=True)  # fmt: skip
    st.download_button("Download grades (JSONL)", steps.GRADES.read_text(), steps.GRADES.name)
