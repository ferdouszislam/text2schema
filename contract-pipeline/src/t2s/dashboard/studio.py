"""Pipeline studio: see each step of configuration C5 on one item, try a text, and grade.

Start: source scripts/env.sh && uv run t2s studio
Steps: requirements text -> contract (one LLM call) -> compiled SQL -> Z3 check -> compare
with gold -> your grade. Grades go to data/audit/studio_grades.jsonl (steps.GRADES).
"""

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import streamlit as st

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.dashboard import steps
from t2s.dashboard.designs_tab import tab_designs
from t2s.dashboard.normal_tab import tab_normal
from t2s.dashboard.rubric_tab import page_grades, tab_rubric
from t2s.data import rschema
from t2s.ddl import to_ddl
from t2s.errors import T2SError
from t2s.extract import contract_call
from t2s.llm import LLMClient
from t2s.model import CheckResult, Contract, Schema
from t2s.run import tune_ids
from t2s.verify.check import check_contracts

S = load_settings(Path("configs/c5_gepa.yaml"))
RUNS = ("final-c5-gepa", "final-c5-base", "final-c5-stack")


@dataclass
class Case:
    """One text and what the contract call gave for it."""

    key: str
    title: str
    description: str
    prompt: str = ""
    response: str = ""
    contract: Contract | None = None
    dropped: list[str] = field(default_factory=list)
    error: str | None = None
    gold: Schema | None = None


@st.cache_resource
def client() -> LLMClient | None:
    return LLMClient(S) if S.api_key is not None else None


@st.cache_resource
def items() -> dict[str, rschema.Item]:
    path = S.data_dir / "processed" / "rschema.jsonl"
    return {i.item_id: i for i in rschema.read_processed(path)}


@st.cache_resource
def records(run: str) -> dict[str, dict[str, Any]]:
    lines = Path(f"results/{run}.items.jsonl").read_text().splitlines()
    return {r["item_id"]: r for r in map(json.loads, lines)}


@st.cache_resource(show_spinner="Z3 is checking the schema against the contract...")
def checked(schema_json: str, contract_json: str) -> CheckResult:
    impl = Schema.model_validate_json(schema_json).as_contract()
    spec = Contract.model_validate_json(contract_json)
    return check_contracts(impl, spec, S.bound_k, S.solver_timeout_s)


@st.cache_resource(show_spinner="Scoring against gold...")
def compared(schema_json: str, item_id: str) -> steps.Compare:
    cl = client()
    return steps.compare(Schema.model_validate_json(schema_json), items()[item_id].gold_schema,
                         cl.embed if cl else None)  # fmt: skip


def stored(run: str, item_id: str) -> Case:
    r, it = records(run)[item_id], items()[item_id]
    ex = r.get("extraction") or {}
    return Case(f"{run}/{item_id}", item_id, it.description, ex.get("prompt", ""),
                ex.get("response", ""),
                Contract.model_validate(r["contract"]) if r.get("contract") else None,
                ex.get("dropped", []), r.get("error"), it.gold_schema)  # fmt: skip


def generate(text: str, case: Case | None = None, sample: int = 0) -> Case:
    case = case or Case("own/" + hashlib.sha1(text.encode()).hexdigest()[:10],
                        "Your description", text)  # fmt: skip
    cl = client()
    if cl is None:
        case.error = "No API key. Start with: source scripts/env.sh && uv run t2s studio"
        return case
    try:
        ask = SimpleNamespace(complete=lambda p, v, why: cl.complete(p, v, why, sample))
        call = contract_call(text, ask, S.prompts_dir, S.contract_prompt)
    except T2SError as e:
        case.error = f"{type(e).__name__}: {e}"
        return case
    case.prompt, case.response, case.dropped = call.prompt, call.response.content, call.dropped
    case.contract, case.error = call.value, call.error
    return case


def tab_text(case: Case) -> None:
    st.caption("Step 1. The input: requirements in plain language. Nothing else is given.")
    with st.container(border=True):
        st.write(case.description)
    st.caption(f"{len(case.description.split())} words")


def tab_contract(case: Case, c: Contract) -> None:
    st.caption(
        "Step 2. One LLM call reads the text and writes a contract: the data and the "
        "rules. Every design decision is made here; later steps only follow it."
    )
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Rules that the model stated", anchor=False)
        for name, rules in (("Keys", c.keys), ("References", c.inclusions),
                            ("Dependencies", c.fds), ("Not null", c.not_nulls)):  # fmt: skip
            with st.expander(f"{name} ({len(rules)})", expanded=name in ("Keys", "References")):
                st.markdown("\n".join(f"- {steps.rule_text(r)}" for r in rules) or "None.")
    with right:
        st.subheader("Data that the model listed", anchor=False)
        st.graphviz_chart(steps.diagram(compile_contract(c)), use_container_width=True)
    if case.dropped:
        st.warning("Rules removed because they name a column that is not listed:\n"
                   + "\n".join(f"- {d}" for d in case.dropped))  # fmt: skip
    with st.expander("Prompt sent to the model"):
        st.code(case.prompt, language=None, wrap_lines=True)
    with st.expander("Raw answer of the model"):
        st.code(case.response, language="json", wrap_lines=True)


def tab_compile(c: Contract, schema: Schema) -> None:
    st.caption("Step 3. Code, not an LLM, turns each contract rule into one SQL clause. "
               "The same contract always gives the same SQL.")  # fmt: skip
    rows = [{"Contract rule": steps.rule_text(r), "SQL clause": steps.clause(r, schema)}
            for r in c.constraints()]  # fmt: skip
    lost = sum(r["SQL clause"].startswith("No SQL") for r in rows)
    if lost:
        st.warning(f"{lost} rule(s) have no SQL clause. Z3 reports them in step 4.")
    left, right = st.columns(2)
    left.dataframe(rows, hide_index=True, use_container_width=True, height=480)
    right.code(to_ddl(schema, native=True), language="sql")


def show_instance(q: steps.Query) -> None:
    if q.instance is None:
        st.success("Proved. Z3 searched every database of this size and found none that "
                   "breaks the rule (result: unsat).")  # fmt: skip
        return
    side = ("obeys every SQL rule but breaks this contract rule" if q.direction == "too_weak"
            else "obeys the contract but the SQL rejects it")  # fmt: skip
    st.error(f"Counterexample. This small database {side} (result: sat).")
    for t in steps.tables_of(q.rule):
        st.markdown(f"**{t}**")
        st.dataframe([{k: "NULL" if v == -1 else v for k, v in row.items()}
                      for row in q.instance.rows.get(t, [])], hide_index=True)  # fmt: skip


def show_queries(qs: list[steps.Query], key: str) -> None:
    """Show the query table; the selected row shows its formula and its outcome."""
    if not qs:
        st.info("Z3 found no counterexample: another rule already implies the removed one.")
        return
    rows = [{"Result": "Proved" if q.instance is None else "Counterexample",
             "Question": steps.ASKS[q.direction], "Rule": steps.rule_text(q.rule)}
            for q in qs]  # fmt: skip
    ev = st.dataframe(rows, hide_index=True, use_container_width=True, key=key,
                      on_select="rerun", selection_mode="single-row", height=300)  # fmt: skip
    first = next((n for n, q in enumerate(qs) if q.instance is not None), 0)
    q = qs[(ev.selection.rows or [first])[0]]
    with st.container(border=True):
        st.markdown(f"**{steps.ASKS[q.direction]}**  \n{steps.rule_text(q.rule)}")
        show_instance(q)
        with st.expander("The formula that Z3 gets for this rule"):
            st.caption(f"Each table has {S.bound_k} rows. Each cell is an integer; -1 is NULL. "
                       "Z3 looks for cell values that make all rules of one side true and this "
                       "formula false.")  # fmt: skip
            st.code(steps.smt(q.rule, S.bound_k), language=None, wrap_lines=True)


def tab_z3(c: Contract, schema: Schema, result: CheckResult) -> None:
    st.caption("Step 4. Z3 checks that the SQL says the same as the contract, in two directions. "
               "For each rule it searches for a small database that one side accepts and the "
               "other rejects. No such database: the rule is proved for that size.")  # fmt: skip
    qs = steps.queries(schema.as_contract(), c, result)
    bad = sum(q.instance is not None for q in qs)
    a, b, d, e = st.columns(4)
    a.metric("Questions to Z3", len(qs))
    b.metric("Proved", len(qs) - bad)
    d.metric("Counterexamples", bad)
    e.metric("Solver time", f"{result.solver_time_s:.2f} s")
    if qs:
        st.caption("Select a row to see the formula and the outcome.")
        show_queries(qs, "z3-main")
    st.divider()
    st.subheader("Experiment: remove a rule from the SQL", anchor=False)
    st.caption("Z3 must then find a database that the weaker SQL accepts and the contract rejects.")
    rules = [r for r in schema.as_contract().constraints() if r in c.constraints()]
    pick = st.selectbox("Rule to remove", rules, index=None, format_func=steps.rule_text,
                        placeholder="Choose a rule")  # fmt: skip
    if pick is not None:
        weak = steps.without(schema, pick)
        res = checked(weak.model_dump_json(), c.model_dump_json())
        show_queries([q for q in steps.queries(weak.as_contract(), c, res)
                      if q.instance is not None], "z3-exp")  # fmt: skip


def tab_gold(case: Case, schema: Schema, cmp: steps.Compare | None) -> None:
    st.caption("Step 5. The benchmark score: names are matched to the gold schema, then Z3 "
               "checks the generated rules against the gold rules.")  # fmt: skip
    if cmp is None or case.gold is None:
        st.info("Your own text has no gold schema, so there is no score. Grade it in step 6.")
        return
    m, al = cmp.metrics, cmp.alignment
    a, b, d, e = st.columns(4)
    a.metric("Strict pass", "Yes" if m["gold_pass_full"] else "No",
             help="No rule violation and every gold column matched.")  # fmt: skip
    b.metric("Rules pass (no_nn)", "Yes" if m["gold_pass_no_nn"] else "No",
             help="No key or foreign-key violation; NOT NULL is ignored.")  # fmt: skip
    d.metric("Gold columns matched", f"{len(al.pairs)} of {len(al.pairs) + len(al.missing)}")
    e.metric("Error units", len(cmp.units))
    left, right = st.columns(2)
    left.subheader("Generated", anchor=False)
    left.graphviz_chart(steps.diagram(schema), use_container_width=True)
    right.subheader("Gold", anchor=False)
    right.graphviz_chart(steps.diagram(case.gold), use_container_width=True)
    if cmp.units:
        st.subheader("Error units", anchor=False)
        st.caption("T: a gold table with no match. C: a missing gold column. R: a rule violation.")
        st.dataframe([{"Unit": u} for u in cmp.units], hide_index=True, use_container_width=True)
    bad = [q for q in steps.queries(cmp.impl, cmp.spec, cmp.result) if q.instance is not None]
    if bad:
        with st.expander(f"Z3 counterexamples against the gold rules ({len(bad)})"):
            show_queries(bad, "z3-gold")
    with st.expander(f"Matched columns ({len(al.pairs)})"):
        st.dataframe([{"Generated": p, "Gold": g} for p, g in al.pairs], hide_index=True)


def tab_grade(case: Case, schema: Schema, cmp: steps.Compare | None) -> None:
    st.caption("Step 6. Your judgement. The text is the authority, not gold.")
    saved = steps.load_grades().get(case.key, {})
    with st.expander("Rubric"):
        st.markdown(Path("data/audit/t50_rubric.md").read_text())
    with st.expander("Requirements and schemas", expanded=True):
        a, b, d = st.columns([2, 3, 3] if case.gold else [2, 6, 1])
        a.write(case.description)
        b.caption("Generated")
        b.graphviz_chart(steps.diagram(schema), use_container_width=True)
        if case.gold:
            d.caption("Gold")
            d.graphviz_chart(steps.diagram(case.gold), use_container_width=True)
    units = cmp.units if cmp else []
    with st.form(f"grade-{case.key}"):
        labels = []
        for n, u in enumerate(units):
            left, right = st.columns([3, 2])
            left.markdown(f"`{n}` {escape(u)}")
            labels.append(right.segmented_control(
                u, steps.LABELS, default=saved.get("labels", {}).get(u),
                key=f"{case.key}-{n}", label_visibility="collapsed"))  # fmt: skip
        if not units:
            st.write("The scorer found no error unit. Give the verdict directly.")
            options = ("correct", "one model error", "model errors")
            direct = st.radio("Verdict", options, horizontal=True,
                              index=options.index(saved["verdict"]) if saved else None)  # fmt: skip
        note = st.text_input("Note (optional)", saved.get("note", ""))
        if st.form_submit_button("Save grade", type="primary"):
            v = steps.verdict([x or "" for x in labels]) if units else direct or "not graded"
            if v == "not graded":
                st.error("Label every unit before you save.")
            else:
                steps.save_grade(case.key, {"verdict": v, "note": note,
                                            "labels": dict(zip(units, labels, strict=True)),
                                            "description": case.description})  # fmt: skip
                st.rerun()
    if saved:
        st.success(f"Saved verdict: {saved['verdict']}")


def strip(case: Case, c: Contract, schema: Schema, res: CheckResult,
          cmp: steps.Compare | None) -> None:  # fmt: skip
    """Show the one-line state of every step above the tabs."""
    lost = sum(steps.clause(r, schema).startswith("No SQL") for r in c.constraints())
    gold = ("No gold", "grade it in step 6") if cmp is None else (
        "Strict pass" if cmp.metrics["gold_pass_full"] else "Strict fail",
        f"{len(cmp.units)} error units")  # fmt: skip
    cells = (
        ("2 Contract", f"{len(schema.tables)} tables", f"{len(c.constraints())} rules"),
        ("3 SQL", f"{len(c.constraints()) - lost} clauses", f"{lost} not stated"),
        ("4 Z3", "Proved" if res.passed else "Differs", f"{len(res.violations)} counterexamples"),
        ("5 Against gold", *gold),
        ("6 Your grade", steps.load_grades().get(case.key, {}).get("verdict", "Open"), ""),
    )
    for col, (label, value, sub) in zip(st.columns(5), cells, strict=True):
        with col.container(border=True):
            st.caption(label)
            st.markdown(f"**{value}**  \n:gray[{sub or '&nbsp;'}]")


def show(case: Case) -> None:
    st.header(case.title, anchor=False)
    if case.contract is None or not case.contract.attributes:
        st.error(f"The contract call gave no contract. {case.error or ''}")
        tab_text(case)
        return
    c, schema = case.contract, compile_contract(case.contract)
    res = checked(schema.model_dump_json(), c.model_dump_json())
    cmp = compared(schema.model_dump_json(), case.title) if case.gold else None
    strip(case, c, schema, res, cmp)
    draw: dict[str, Callable[[], None]] = {"1 Requirements": lambda: tab_text(case),
            "2 Contract (LLM)": lambda: tab_contract(case, c),
            "3 Compile to SQL": lambda: tab_compile(c, schema),
            "4 Z3 check": lambda: tab_z3(c, schema, res),
            "5 Normal form": lambda: tab_normal(case.key, case.description, c, client()),
            "6 Design questions": lambda: tab_designs(case.key, case.title, schema,
                                                      case.gold is not None),
            "7 Compare with gold": lambda: tab_gold(case, schema, cmp),
            "8 Rubric judge": lambda: tab_rubric(case.key, case.title, schema,
                                                 case.gold is not None),
            "9 Grade": lambda: tab_grade(case, schema, cmp)}  # fmt: skip
    for tab, f in zip(st.tabs(list(draw)), draw.values(), strict=True):
        with tab:
            f()


def pick() -> Case:
    """Sidebar controls for a benchmark item; return the chosen item."""
    run = st.sidebar.selectbox("Run", RUNS)
    split = st.sidebar.radio("Split", ("Tuning", "Held-out", "All"), horizontal=True)
    todo = st.sidebar.toggle("Only items without a grade")
    tune = tune_ids(list(items()), S.split_size, S.split_seed)
    grades = steps.load_grades()
    ids = [i for i in sorted(records(run)) if split == "All" or (i in tune) == (split == "Tuning")]
    done = sum(f"{run}/{i}" in grades for i in ids)
    st.sidebar.progress(done / len(ids), f"Graded {done} of {len(ids)}")
    ids = [i for i in ids if not todo or f"{run}/{i}" not in grades] or ids
    pos = min(st.session_state.get("pos", 0), len(ids) - 1)
    a, b = st.sidebar.columns(2)
    if a.button("Previous", use_container_width=True, disabled=pos == 0):
        pos -= 1
    if b.button("Next", use_container_width=True, disabled=pos == len(ids) - 1):
        pos += 1
    st.session_state["pos"] = pos = ids.index(st.sidebar.selectbox(
        "Item", ids, index=pos,
        format_func=lambda i: f"{ids.index(i) + 1}. ...{i[-6:]}"
        + (" (graded)" if f"{run}/{i}" in grades else "")))  # fmt: skip
    case = stored(run, ids[pos])
    k = st.sidebar.number_input("Live contract call: sample (0 = stored contract)", 0, 20, 0)
    key = f"{case.key}/sample{k}"
    go = k and st.sidebar.button("Call the model now", type="primary")
    if go and key not in st.session_state:
        live = Case(key, case.title, case.description, gold=case.gold)
        with st.spinner("The model writes the contract. This can take a minute..."):
            st.session_state[key] = generate(case.description, live, int(k))
    return st.session_state.get(key, case) if k else case


def own() -> Case | None:
    """Text box and button for the user's own description; return the last result."""
    st.header("Try your own description", anchor=False)
    if st.button("Fill in an example", type="tertiary"):
        st.session_state["text"] = steps.EXAMPLE
    text = st.text_area("Requirements", key="text", height=160,
                        placeholder="Describe the data that the system must store...")  # fmt: skip
    if st.button("Generate schema", type="primary", disabled=not text.strip()):
        with st.spinner("The model writes the contract. This can take a minute..."):
            st.session_state["own"] = generate(text.strip())
    return st.session_state.get("own")


def main() -> None:
    """Render the page for the mode chosen in the sidebar."""
    st.set_page_config(page_title="t2s studio", layout="wide")
    st.sidebar.title("t2s studio")
    mode = st.sidebar.radio("View", ("Benchmark item", "My own description", "My grades"))
    if mode == "My grades":
        page_grades()
    elif mode == "Benchmark item":
        show(pick())
    else:
        case = own()
        if case is not None:
            st.divider()
            show(case)


main()
