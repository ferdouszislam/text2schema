"""The C2 and C3 refinement flow as a LangGraph state graph.

setup -> check -> (pass or no rounds left) -> finish
                \\-> revise -> check
The steps reuse the loop functions, so the graph with revision "rewrite" makes the same
calls as the plain loop and replays from the same cache. With revision "edit", the revise
step runs the PydanticAI edit agent on the shared workspace instead of a full rewrite.
"""

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from t2s import loop
from t2s.agents.edit import edit_round
from t2s.config import Settings
from t2s.data.rschema import Item
from t2s.dispute import Amendments
from t2s.llm import LLMClient
from t2s.model import Contract, ItemRecord, Round


class FlowState(TypedDict):
    """The state that the steps share. Objects change in place; the graph keeps references."""

    item: Item
    s: Settings
    client: LLMClient
    rec: ItemRecord
    contract: Contract | None
    rnd: Round | None
    amend: Amendments
    left: int
    passed: bool


def setup(st: FlowState) -> dict[str, object]:
    """Extract the contract and the first schema, in the order that the settings ask for."""
    item, s, client, rec = st["item"], st["s"], st["client"], st["rec"]
    contract = loop._contract(item, s, client, rec) if s.schema_names_from_contract else None
    names = loop.contract_tables(contract) if contract is not None else None
    rnd = loop._round(0, loop._first_schema(item, s, client, names))
    rec.rounds.append(rnd)
    if s.configuration == "C1":
        rec.status = "done" if rnd.schema_out else "error"
        return {"rnd": None}
    contract = contract or loop._contract(item, s, client, rec)
    if contract is None:
        rec.status, rec.error = "error", "contract extraction failed"
    rec.contract = contract
    return {"rnd": rnd, "contract": contract}


def check(st: FlowState) -> dict[str, object]:
    """Check the current schema, and let the judge settle violations when it is on."""
    rnd, contract, amend = st["rnd"], st["contract"], st["amend"]
    assert rnd is not None and contract is not None  # setup routes to END otherwise
    ok = loop._check_round(rnd, contract, st["s"], st["client"], amend) or loop._judged(
        rnd, st["item"], contract, st["s"], st["client"], amend
    )
    return {"passed": ok}


def revise(st: FlowState) -> dict[str, object]:
    """Make the next round: a full rewrite, or edits on the shared workspace."""
    item, s, prev = st["item"], st["s"], st["rnd"]
    assert prev is not None
    if s.revision == "edit" and prev.schema_out is not None:
        prev.feedback = loop._feedback(prev, s)
        loop._set_round(prev.index + 1)
        rnd = edit_round(prev.index + 1, prev.schema_out, item.description, prev.feedback, s)
    else:
        rnd = loop._revise(item, prev, s, st["client"])
    st["rec"].rounds.append(rnd)
    if s.disputes and prev.check is not None:
        st["amend"].update(rnd.response, prev.check.violations, item.description)
    return {"rnd": rnd, "left": st["left"] - 1}


def finish(st: FlowState) -> dict[str, object]:
    """Set the item status from the last check."""
    st["rec"].status = "pass" if st["passed"] else "fail"
    return {}


def _after_setup(st: FlowState) -> Literal["check", "__end__"]:
    return "check" if st["rnd"] is not None and st["contract"] is not None else "__end__"


def _after_check(st: FlowState) -> Literal["revise", "finish"]:
    return "finish" if st["passed"] or st["left"] <= 0 else "revise"


def build() -> object:
    """Return the compiled refinement graph."""
    g = StateGraph(FlowState)
    for name, fn in (("setup", setup), ("check", check), ("revise", revise), ("finish", finish)):
        g.add_node(name, fn)  # type: ignore[call-overload]
    g.add_edge(START, "setup")
    g.add_conditional_edges("setup", _after_setup)
    g.add_conditional_edges("check", _after_check)
    g.add_edge("revise", "check")
    g.add_edge("finish", END)
    return g.compile()


FLOW = build()


def run_flow(item: Item, s: Settings, client: LLMClient, rec: ItemRecord) -> None:
    """Run one item through the graph. The record changes in place."""
    state: FlowState = {"item": item, "s": s, "client": client, "rec": rec, "contract": None,
                        "rnd": None, "amend": Amendments(), "left": s.max_rounds,
                        "passed": False}  # fmt: skip
    FLOW.invoke(state, {"recursion_limit": 4 * s.max_rounds + 10})  # type: ignore[attr-defined]
