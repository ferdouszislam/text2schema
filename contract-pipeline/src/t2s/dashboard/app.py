"""Streamlit dashboard on results/runs.db (brief section 2.2). Start: uv run t2s dashboard."""

import difflib
import os
import sqlite3
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DB = Path(os.environ.get("T2S_RUNS_DB", "results/runs.db"))

RUNS_SQL = """
SELECT r.run_id, r.name, r.configuration, r.feedback_level, r.model, r.tag, r.status,
       COUNT(i.item_id) AS items,
       AVG(i.status = 'pass') AS pass_rate,
       AVG(i.rounds) AS mean_rounds,
       SUM(i.tokens_in + i.tokens_out) AS tokens,
       SUM(i.cost) AS total_cost,
       r.finished_at - r.started_at AS duration_s
FROM runs r LEFT JOIN items i ON i.run_id = r.run_id
GROUP BY r.run_id ORDER BY r.started_at DESC
"""


def q(sql: str, params: tuple[object, ...] = ()) -> pd.DataFrame:
    """Run one read-only query on runs.db."""
    with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def _in(ids: list[str]) -> str:
    return "(" + ",".join("?" * len(ids)) + ")"


def page_runs() -> list[str]:
    """Show one row per run. Return the selected run IDs."""
    st.header("Runs")
    runs = q(RUNS_SQL)
    st.dataframe(runs, hide_index=True)
    with st.expander("SQL for this table"):
        st.code(RUNS_SQL, language="sql")
    return list(runs["run_id"])


def page_items(runs: list[str]) -> None:
    """Show one item across its rounds, side by side, with DDL diffs."""
    st.header("Item explorer")
    run = st.selectbox("Run", runs)
    items = q("SELECT item_id, status, rounds FROM items WHERE run_id = ?", (run,))
    if items.empty:
        st.info("This run has no items yet.")
        return
    item = st.selectbox(
        "Item",
        items["item_id"],
        format_func=lambda i: f"{i} ({items.set_index('item_id').loc[i, 'status']})",
    )
    meta = q(
        "SELECT description, gold_ddl, error FROM items WHERE run_id = ? AND item_id = ?",
        (run, item),
    ).iloc[0]
    left, right = st.columns(2)
    left.subheader("Description")
    left.write(meta["description"])
    right.subheader("Gold DDL")
    right.code(meta["gold_ddl"], language="sql")
    if meta["error"]:
        st.error(meta["error"])
    rounds = q("SELECT * FROM rounds WHERE run_id = ? AND item_id = ? ORDER BY idx", (run, item))
    viol = q("SELECT round, direction, constraint_type, constraint_json, instance_json "
             "FROM violations "
             "WHERE run_id = ? AND item_id = ? ORDER BY round", (run, item))  # fmt: skip
    prev = ""
    for _, r in rounds.iterrows():
        st.subheader(
            f"Round {r['idx']} — passed: {bool(r['passed']) if r['passed'] is not None else 'n/a'}"
        )
        c1, c2, c3 = st.columns(3)
        c1.markdown("**Schema DDL**")
        c1.code(r["ddl"] or "(did not parse)", language="sql")
        c2.markdown("**Violations**")
        c2.dataframe(viol[viol["round"] == r["idx"]].drop(columns="round"), hide_index=True)
        c3.markdown("**Feedback sent**")
        c3.code(r["feedback"] or "(none)")
        if prev and r["ddl"]:
            diff = difflib.unified_diff(
                prev.splitlines(), r["ddl"].splitlines(), "previous", "this round", lineterm=""
            )
            with st.expander("DDL diff to the previous round"):
                st.code("\n".join(diff) or "(no change)", language="diff")
        with st.expander("Prompt and LLM response"):
            st.code(r["prompt"])
            st.code(r["response"])
        prev = r["ddl"] or prev


def page_violations(runs: list[str]) -> None:
    """Show violation counts by direction, type, and round index."""
    st.header("Violations")
    sel = st.multiselect("Runs", runs, default=runs[:1])
    if not sel:
        return
    df = q("SELECT run_id, round, direction, constraint_type, COUNT(*) AS n FROM violations "
           f"WHERE run_id IN {_in(sel)} "
           "GROUP BY run_id, round, direction, constraint_type", tuple(sel))  # fmt: skip
    st.dataframe(df, hide_index=True)
    if not df.empty:
        df["kind"] = df["direction"] + ":" + df["constraint_type"]
        st.altair_chart(alt.Chart(df).mark_bar().encode(
            x="round:O", y="sum(n):Q", color="kind:N", column="run_id:N"))  # fmt: skip
    st.caption("A type whose count falls over rounds is one the loop fixes.")


def convergence_frame(sel: list[str]) -> pd.DataFrame:
    """Return the pass rate after each round index, per run."""
    rounds = q(
        f"SELECT run_id, item_id, idx, passed FROM rounds WHERE run_id IN {_in(sel)}", tuple(sel)
    )
    rows = []
    for run, g in rounds.groupby("run_id"):
        n_items = g["item_id"].nunique()
        first = g[g["passed"] == 1].groupby("item_id")["idx"].min()
        for i in range(int(g["idx"].max()) + 1):
            rows.append(
                {"run_id": run, "round": i, "pass_rate": float((first <= i).sum()) / n_items}
            )
    return pd.DataFrame(rows)


def page_convergence(runs: list[str]) -> None:
    """Plot pass rate against round index, per run (the feedback ablation plot)."""
    st.header("Convergence")
    sel = st.multiselect("Runs", runs, default=runs[:3], key="conv")
    if not sel:
        return
    df = convergence_frame(sel)
    if df.empty:
        st.info("No checked rounds yet.")
        return
    meta = q(
        f"SELECT run_id, configuration, feedback_level FROM runs WHERE run_id IN {_in(sel)}",
        tuple(sel),
    )
    df = df.merge(meta, on="run_id")
    df["series"] = df["run_id"] + " (" + df["configuration"] + " " + df["feedback_level"] + ")"
    st.altair_chart(alt.Chart(df).mark_line(point=True).encode(
        x="round:O", y=alt.Y("pass_rate:Q", scale=alt.Scale(domain=[0, 1])),
        color="series:N"))  # fmt: skip
    st.dataframe(df.pivot(index="round", columns="series", values="pass_rate"))


def page_cost(runs: list[str]) -> None:
    """Show tokens, cost, LLM latency, and solver time as distributions per run."""
    st.header("Cost and latency")
    sel = st.multiselect("Runs", runs, default=runs[:3], key="cost")
    if not sel:
        return
    p = tuple(sel)
    llm = q(
        "SELECT run_id, latency_s, tokens_in, tokens_out, cached, retries FROM llm_calls "
        f"WHERE run_id IN {_in(sel)}",
        p,
    )
    solver = q(f"SELECT run_id, time_s FROM solver_queries WHERE run_id IN {_in(sel)}", p)
    items = q(
        "SELECT run_id, tokens_in + tokens_out AS tokens, cost, duration_s FROM items "
        f"WHERE run_id IN {_in(sel)}",
        p,
    )
    uncached = llm[llm["cached"] == 0]
    for title, df, col in (("LLM latency per call (s), uncached calls", uncached, "latency_s"),
                           ("Tokens per item", items, "tokens"),
                           ("Solver time per query (s)", solver, "time_s"),
                           ("Wall time per item (s)", items, "duration_s")):  # fmt: skip
        st.subheader(title)
        if df.empty:
            st.caption("No data.")
            continue
        st.altair_chart(alt.Chart(df).mark_boxplot().encode(x="run_id:N", y=f"{col}:Q"))
        st.dataframe(df.groupby("run_id")[col].describe())
    st.metric("Retries recorded", int(llm["retries"].fillna(0).sum()))
    st.metric("Estimated cost", f"{items['cost'].fillna(0).sum():.4f}")


def page_failures(runs: list[str]) -> None:
    """List items that failed, timed out, hit the retry limit, or returned unparseable DDL."""
    st.header("Failures")
    run = st.selectbox("Run", runs, key="fail")
    items = q(
        "SELECT item_id, status, error, timeouts FROM items "
        "WHERE run_id = ? AND (status = 'error' OR timeouts > 0)",
        (run,),
    )
    st.subheader("Items with an error or a solver timeout")
    st.dataframe(items, hide_index=True)
    bad = q(
        "SELECT item_id, idx, error, response FROM rounds WHERE run_id = ? AND error IS NOT NULL",
        (run,),
    )
    st.subheader("Rounds with unparseable DDL")
    for _, r in bad.iterrows():
        with st.expander(f"{r['item_id']} round {r['idx']}: {r['error'][:120]}"):
            st.code(r["response"])
    calls = q(
        "SELECT item_id, round, purpose, outcome, retries FROM llm_calls "
        "WHERE run_id = ? AND outcome != 'ok'",
        (run,),
    )
    st.subheader("Failed LLM calls")
    st.dataframe(calls, hide_index=True)


def main() -> None:
    """Render the selected page."""
    st.set_page_config(page_title="t2s runs", layout="wide")
    if not DB.exists():
        st.error(f"{DB} does not exist. Run: uv run t2s run --config configs/c2_f3.yaml")
        return
    pages = {"Runs": None, "Item explorer": page_items, "Violations": page_violations,
             "Convergence": page_convergence, "Cost and latency": page_cost,
             "Failures": page_failures}  # fmt: skip
    choice = st.sidebar.radio("Page", list(pages))
    if choice == "Runs":
        page_runs()
        return
    runs = list(q("SELECT run_id FROM runs ORDER BY started_at DESC")["run_id"])
    if not runs:
        st.info("No runs yet.")
        return
    pages[choice](runs)  # type: ignore[misc]


main()
