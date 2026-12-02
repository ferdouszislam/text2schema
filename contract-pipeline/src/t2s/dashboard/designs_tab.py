"""Studio tab "Design questions": nine designs, their Z3 classes, and the questions between them.

The steps are those of T81 and T83 (scripts/): nine designs of one text (the stored design, four
more samples, four directed designs); Z3 puts two designs in one class when each implies the
other; for two classes, the two-sided Z3 check gives the rules that only one of them has, each
with a small database. One answer to "does the text need this rule?" removes one design.
The page shows the answer of gold (the simulated user of T83) and of the quote judge (T88);
the person at the page gives the answer that counts. The scripts must be on the Python path.
"""

import importlib
from typing import Any

import streamlit as st

from t2s.dashboard import steps
from t2s.fds import show
from t2s.model import Inclusion, Key, Schema, Violation

RUN = "final-c5-gepa"


def _designs(key: str, iid: str, stored: Schema) -> tuple[list[str], list[Schema | None]] | None:
    """Return the names and the nine designs after the button; None before it."""
    t62, t68 = importlib.import_module("t62_consensus"), importlib.import_module("t68_diverse")
    names = ["stored", *[f"sample {k}" for k in range(1, t62.K)], *t68.DIRECTIVES]
    if st.button("Make the nine designs (model calls; a benchmark item comes from the cache)",
                 key=f"b{key}", type="primary"):  # fmt: skip
        with st.spinner("Eight contract calls..."):
            ss = [stored, *[t62.sample(iid, k) for k in range(1, t62.K)],
                  *[t68.directed(iid, d) for d in t68.DIRECTIVES]]  # fmt: skip
            st.session_state[key] = [s if s and s.tables else None for s in ss]
    return (names, st.session_state[key]) if key in st.session_state else None


def _diffs(x: Schema, y: Schema) -> list[Violation]:
    """Return the key and reference rules that only one of x and y has, with the Z3 database."""
    t83 = importlib.import_module("t83_oracle")
    al = t83.align(x, y, t83.EMBED, content=True)
    spec, _ = t83.project_with_drops(y.as_contract(), al, x)
    impl, _ = t83.restrict(x.as_contract(), {p for p, _ in al.pairs})
    vs: list[Violation] = t83.check_contracts(impl, spec, 3, 10).violations
    return [v for v in vs if isinstance(v.constraint, Key | Inclusion)]


def _side(col: Any, title: str, s: Schema) -> None:
    col.markdown(f"**{title}**")
    col.code("\n".join(show(s)), language=None)
    col.graphviz_chart(steps.diagram(s), use_container_width=True)


def _question(iid: str, x: Schema, v: Violation) -> None:
    """Draw one question: the rule, the Z3 database, and the answers of gold and the judge."""
    y_has = v.direction == "too_weak"
    st.markdown(f"**Rule:** {steps.rule_text(v.constraint)}  \n"
                f"Design {'Y' if y_has else 'X'} has this rule; the other design does not. "
                f"Z3 built a database that only the design without the rule accepts:")  # fmt: skip
    for t in steps.tables_of(v.constraint):
        st.caption(t)
        st.dataframe([{k: "NULL" if n == -1 else n for k, n in row.items()}
                      for row in v.instance.rows.get(t, [])], hide_index=True)  # fmt: skip
    gold = importlib.import_module("t83_oracle").needed(iid, x, v.constraint)
    a, b = st.columns(2)
    a.metric("Gold says the rule is needed", {True: "Yes", False: "No", None: "No answer"}[gold])
    if b.button("Ask the quote judge (one call)", key=f"j{iid}{v.constraint!r}"):
        said = importlib.import_module("t88_grounded").grounded(iid, x, v.constraint)
        b.metric("Quote judge", "Needed, with a quote" if said else "No quote in the text")


def _round(key: str, iid: str, names: list[str], ss: list[Schema | None], state: dict[str, Any],
           ) -> None:  # fmt: skip
    """Draw the two classes that meet now and take one answer."""
    xi, yi = state["live"][0], state["live"][1]
    x, y = ss[xi], ss[yi]
    assert x and y
    vs = st.session_state.setdefault(f"d{key}{xi}-{yi}", None) or _diffs(x, y)
    st.session_state[f"d{key}{xi}-{yi}"] = vs
    left, right = st.columns(2)
    _side(left, f"X: {names[xi]}", x)
    _side(right, f"Y: {names[yi]}", y)
    n = state["skip"]
    if n >= len(vs):
        st.info("No rule left to ask about: Y leaves with no question (as in T83).")
        out = 1
    else:
        st.caption(f"Rule {n + 1} of {len(vs)} that only one of the two designs has.")
        _question(iid, x, vs[n])
        a, b, c = st.columns(3)
        ans = (True if a.button("The text needs the rule", key=f"y{key}") else
               False if b.button("The text does not need it", key=f"n{key}") else None)  # fmt: skip
        if c.button("No answer: next rule", key=f"s{key}"):
            state["skip"] += 1
            st.rerun()
        if ans is None:
            return
        out = int(ans != (vs[n].direction == "too_weak"))  # as in T83: 0 = X leaves
        state["log"].append(f"{steps.rule_text(vs[n].constraint)}: "
                            f"{'needed' if ans else 'not needed'}; "
                            f"{names[(xi, yi)[out]]} leaves")  # fmt: skip
    state["live"].pop(out)
    state["skip"] = 0
    if n >= len(vs):
        state["log"].append(f"no rule to ask about; {names[yi]} leaves")
    st.rerun()


def tab_designs(key: str, iid: str, stored: Schema, has_gold: bool) -> None:
    """Draw the tab for one benchmark item of the run final-c5-gepa."""
    st.caption("Step 6. The model can write several designs for one text. Z3 groups them into "
               "classes of equal designs and builds the question that tells two classes apart. "
               "With gold answers this raised the judged pass from 0.750 to 0.840 on tuning "
               "(T83). No reader of the text alone could give these answers (T88).")  # fmt: skip
    if not has_gold or not key.startswith(f"{RUN}/"):
        st.info(f"This step needs a benchmark item of the run {RUN}.")
        return
    try:
        classes = importlib.import_module("t89_noisy").classes
    except ImportError:
        st.warning("The scripts are not on the Python path. Start with PYTHONPATH=scripts.")
        return
    got = _designs(f"designs/{key}", iid, stored)
    if got is None:
        return
    names, ss = got
    cls = classes(ss)
    st.dataframe([{"design": n, "class": "no design" if c < 0 else chr(65 + c),
                   "tables": len(s.tables) if s else 0,
                   "rules": len(s.as_contract().constraints()) if s else 0}
                  for n, s, c in zip(names, ss, cls, strict=True)], hide_index=True)  # fmt: skip
    first = [cls.index(c) for c in sorted({c for c in cls if c >= 0})]
    state = st.session_state.setdefault(f"state/{key}", {"live": first, "skip": 0, "log": []})
    st.metric("Classes left", len(state["live"]))
    if state["log"]:
        st.markdown("\n".join(f"{n + 1}. {x}" for n, x in enumerate(state["log"])))
    if st.button("Start again", key=f"r{key}"):
        del st.session_state[f"state/{key}"]
        st.rerun()
    if len(state["live"]) > 1:
        _round(key, iid, names, ss, state)
    else:
        pick = ss[state["live"][0]]
        assert pick
        st.success(f"The pick: {names[state['live'][0]]}")
        st.code("\n".join(show(pick)), language=None)
