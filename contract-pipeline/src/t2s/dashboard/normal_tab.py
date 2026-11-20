"""Studio tab "Normal form": the FDs of a design, the exact 3NF/BCNF check, the Z3 repair (T91)."""

from typing import Any

import streamlit as st

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.dashboard import steps
from t2s.fds import gate, list_fds, named, show, two_rows
from t2s.llm import LLMClient
from t2s.model import FD, Contract
from t2s.nf_check import violation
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


def _violations(c: Contract, fds: list[FD]) -> list[dict[str, Any]]:
    """Return one row per table and normal form that the table is not in, with the witness."""
    tf, out = table_fds(c, fds), []
    for t in dict.fromkeys(a.table for a in c.attributes):
        cols = frozenset(a.qname for a in c.attributes if a.table == t)
        for form in ("bcnf", "3nf"):
            w = violation(cols, tf.get(t, []), form)
            if w:
                out.append({"table": t, "not in": form.upper(), "X": ", ".join(sorted(w[0])),
                            "X determines": w[1], "but X does not determine": w[2]})  # fmt: skip
    return out


def tab_normal(key: str, text: str, c: Contract, cl: LLMClient | None) -> None:
    """Draw the tab for one contract. key names the case in the session state."""
    st.caption(
        "Step 5. A table is in BCNF when each FD starts from a key. The check is exact, and Z3 "
        "moves columns until no table breaks it. The FDs are the weak part: in the hand labels "
        "of T93, 4 of 60 FDs that the model listed were true. Tick only the FDs that you trust."
    )
    fds = _fds(f"fds/{key}", text, c, cl)
    if not fds:
        if f"fds/{key}" in st.session_state:
            st.success("The model lists no FD outside the keys: each table is in BCNF.")
        else:
            st.info("The contract has no FD. Press the button to list the FDs.")
        return
    used = _pick(f"fds/{key}", text, c, fds, cl)
    bad = _violations(c, used)
    if not bad:
        st.success("Each table is in BCNF under its keys and the ticked FDs.")
        return
    st.subheader("Tables that break a normal form", anchor=False)
    st.dataframe(bad, hide_index=True, use_container_width=True)
    new, info = repair(c, used)
    st.subheader("Z3 repair", anchor=False)
    st.caption("; ".join(f"{k}: {n}" for k, n in info.items()))
    for col, name, k in zip(st.columns(2), ("Before", "After"), (c, new), strict=True):
        s = compile_contract(k)
        col.caption(name)
        col.code("\n".join(show(s)), language=None)
        col.graphviz_chart(steps.diagram(s), use_container_width=True)
