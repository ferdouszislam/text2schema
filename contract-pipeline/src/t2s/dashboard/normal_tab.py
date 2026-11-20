"""Studio tab "Normal form": the FDs of a design, the exact 3NF/BCNF check, the Z3 repair (T91)."""

import time

import streamlit as st

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.dashboard import steps
from t2s.fds import gate, list_fds, named, show, two_rows
from t2s.llm import LLMClient
from t2s.model import FD, Contract
from t2s.nf_check import is_prime, smt, violation
from t2s.normal import repair, table_fds


@st.cache_resource
def _judge() -> LLMClient:
    return LLMClient(load_settings(judge_model="gpt-oss-120b", judge_reasoning="medium",
                                   max_tokens=16384))  # fmt: skip


def _fds(key: str, text: str, c: Contract, cl: LLMClient | None) -> list[FD]:
    """Return the FDs of the contract and, after the button, the FDs that the model lists."""
    if cl is None:
        st.info("No API key: only the FDs of the contract are used.")
    elif st.button("List FDs (one model call)", key=f"b{key}", type="primary"):
        with st.spinner("The model lists the FDs..."):
            st.session_state[key] = list_fds(text, c, cl)[0]
    return [*c.fds, *[f for f in st.session_state.get(key, []) if f not in c.fds]]


def _pick(key: str, text: str, c: Contract, fds: list[FD], cl: LLMClient | None) -> list[FD]:
    """Draw one row per FD with the filters; return the FDs that the user ticks."""
    gates: dict[int, tuple[str, str]] = st.session_state.setdefault(f"g{key}", {})
    if cl and st.button("Run the evidence gate on each FD (one judge call each)", key=f"e{key}"):
        with st.spinner("The judge reads each FD..."):
            for n, f in enumerate(fds):
                gates[n] = gate(text, c, f, _judge())
    rows = [{"use": f in c.fds or named(c, f) is not None, "table": f.table,
             "left side": ", ".join(f.lhs), "right side": ", ".join(f.rhs),
             "from": "contract" if f in c.fds else "FD call",
             "name filter": "keeps" if named(c, f) else "removes",
             "evidence gate": gates.get(n, ("not run", ""))[0],
             "quote": gates.get(n, ("", ""))[1]} for n, f in enumerate(fds)]  # fmt: skip
    got = st.data_editor(rows, hide_index=True, key=f"t{key}", use_container_width=True,
                         disabled=[k for k in rows[0] if k != "use"])  # fmt: skip
    with st.expander("The two rows that break each FD (the question of the evidence gate)"):
        for f in fds:
            st.code(f"{', '.join(f.lhs)} -> {', '.join(f.rhs)}\n{two_rows(c, f)}", language=None)
    return [f for f, r in zip(fds, got, strict=True) if r["use"]]


def _check(key: str, c: Contract, fds: list[FD]) -> bool:
    """Draw the Z3 check of each table for BCNF and 3NF; return True when a table breaks one."""
    st.subheader("Z3 check of each table", anchor=False)
    st.caption("For each table Z3 looks for a set of columns X, a column A and a column b with: "
               "the FDs force X -> A, A is not in X, and the FDs do not force X -> b (so X is "
               "no key). For 3NF, A must also be in no candidate key. No answer (unsat) is a "
               "proof that the table is in the normal form for these FDs.")  # fmt: skip
    tf, rows, tables = table_fds(c, fds), [], list(dict.fromkeys(a.table for a in c.attributes))
    for t in tables:
        cols = frozenset(a.qname for a in c.attributes if a.table == t)
        for form in ("bcnf", "3nf"):
            t0 = time.perf_counter()
            w = violation(cols, tf.get(t, []), form)
            rows.append({"table": t, "form": form.upper(),
                         "Z3": "sat: violation" if w else "unsat: proved",
                         "X": ", ".join(sorted(w[0])) if w else "", "X forces A": w[1] if w else "",
                         "X does not force b": w[2] if w else "",
                         "ms": round(1000 * (time.perf_counter() - t0), 1)})  # fmt: skip
    st.dataframe(rows, hide_index=True, use_container_width=True)
    with st.expander("What Z3 gets for one table"):
        hit = [n for n, x in enumerate(tables) if any(r["table"] == x and r["X"] for r in rows)]
        t = st.selectbox("Table", tables, index=hit[0] if hit else 0, key=f"zt{key}") or tables[0]
        form = st.radio("Form", ("3nf", "bcnf"), horizontal=True, key=f"zf{key}")
        cols = frozenset(a.qname for a in c.attributes if a.table == t)
        st.markdown("**FDs of the table** (each key gives key -> all columns)\n"
                    + "\n".join(f"- {', '.join(sorted(lhs))} -> {', '.join(sorted(rhs - lhs))}"
                                for lhs, rhs in tf.get(t, [])))  # fmt: skip
        prime = [q for q in sorted(cols) if is_prime(q, cols, tf.get(t, []))]
        st.markdown(f"**Prime columns** (Z3 finds a candidate key with the column): "
                    f"{', '.join(prime) or 'none'}")  # fmt: skip
        st.caption("Variables: 'x col' means col is in X, 'a col' picks A, 'b col' picks b. "
                   "The nested or/and terms are the closure of X, one round per FD.")  # fmt: skip
        st.code(smt(cols, tf.get(t, []), form), language="lisp", wrap_lines=True)
    return any(r["X"] for r in rows)


def tab_normal(key: str, text: str, c: Contract, cl: LLMClient | None) -> None:
    """Draw the tab for one contract. key names the case in the session state."""
    st.caption(
        "Step 5. A table is in BCNF when each FD starts from a key. Z3 does the check, and Z3 "
        "moves columns until no table breaks it. The FDs are the weak part: in the hand labels "
        "of T93, 4 of 60 FDs that the model listed were true. Tick only the FDs that you trust."
    )
    fds = _fds(f"fds/{key}", text, c, cl)
    used = _pick(f"fds/{key}", text, c, fds, cl) if fds else []
    if not _check(key, c, used):
        st.success("Z3 proves: each table is in BCNF under its keys and the ticked FDs.")
        return
    new, info = repair(c, used)
    st.subheader("Z3 repair", anchor=False)
    st.caption("; ".join(f"{k}: {n}" for k, n in info.items()))
    for col, name, k in zip(st.columns(2), ("Before", "After"), (c, new), strict=True):
        s = compile_contract(k)
        col.caption(name)
        col.code("\n".join(show(s)), language=None)
        col.graphviz_chart(steps.diagram(s), use_container_width=True)
