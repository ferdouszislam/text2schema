import json
from collections.abc import Callable
from pathlib import Path

import pytest
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from test_loop import BAD, GOOD, ITEM, Mock

from t2s.agents.edit import edit_round
from t2s.agents.http_cache import body_key
from t2s.agents.workspace import EditError, Workspace
from t2s.config import load_settings
from t2s.ddl import parse_ddl
from t2s.loop import refine

DDL = (
    "CREATE TABLE dept (id INTEGER PRIMARY KEY, name TEXT NOT NULL);"
    "CREATE TABLE emp (id INTEGER, email TEXT, dept INTEGER);"
)


def _ws() -> Workspace:
    return Workspace(parse_ddl(DDL))


def test_workspace_edits_change_only_the_named_constraint() -> None:
    ws = _ws()
    ws.add_key("emp", ["id"], primary=True)
    ws.add_key("EMP", ["Email"], primary=False)
    ws.add_foreign_key("emp", ["dept"], "dept", ["id"])
    ws.set_not_null("dept", "name", required=False)
    ws.add_column("emp", "phone", "text")
    emp = ws.schema.tables[1]
    assert [(k.attrs, k.primary) for k in emp.keys] == [(["id"], True), (["email"], False)]
    assert emp.inclusions[0].to_table == "dept" and ws.schema.tables[0].not_nulls == []
    assert len(ws.log) == 5
    with pytest.raises(EditError, match="drop that foreign key first"):
        ws.drop_key("dept", ["id"])
    ws.drop_key("emp", ["email"])
    ws.drop_foreign_key("emp", ["dept"])
    assert len(emp.keys) == 1 and emp.inclusions == []


def test_workspace_rejects_bad_edits_with_a_readable_message() -> None:
    ws = _ws()
    edits: list[Callable[[], str]] = [
        lambda: ws.add_key("nope", ["id"], primary=True),
        lambda: ws.add_key("emp", ["nope"], primary=False),
        lambda: ws.drop_key("emp", ["id"]),
        lambda: ws.set_not_null("dept", "name", required=True),
        lambda: ws.add_column("emp", "id", "int"),
        lambda: ws.add_foreign_key("emp", ["dept", "id"], "dept", ["id"]),
        lambda: ws.add_foreign_key("emp", ["email"], "dept", ["name"]),
        lambda: ws.drop_foreign_key("emp", ["dept"]),
    ]
    for edit in edits:
        with pytest.raises(EditError):
            edit()


def _script(calls: list[tuple[str, dict[str, object]]]) -> FunctionModel:
    def fn(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        if calls:
            name, args = calls.pop(0)
            return ModelResponse(parts=[ToolCallPart(name, json.dumps(args))])
        return ModelResponse(parts=[TextPart("Added the primary key.")])

    return FunctionModel(fn)


def test_edit_round_applies_tool_calls_and_retries_a_bad_one() -> None:
    s = load_settings(prompts_dir=Path("prompts"))
    bad = {"table": "emp", "columns": ["nope"], "primary": True}
    good = {"table": "emp", "columns": ["id"], "primary": True}
    model = _script([("add_key", bad), ("add_key", good)])
    before = parse_ddl(DDL)
    rnd = edit_round(1, before, "Employees have an id.", "Too weak: key emp(id).", s, model)
    assert rnd.schema_out is not None and rnd.schema_out.tables[1].keys[0].attrs == ["id"]
    assert before.tables[1].keys == [] and rnd.response == "primary key emp(id)"


def test_graph_engine_matches_the_loop() -> None:
    s = load_settings(prompts_dir=Path("prompts"), engine="graph")
    rec = refine(ITEM, s, Mock([BAD, GOOD]))  # type: ignore[arg-type]
    assert rec.status == "pass" and len(rec.rounds) == 2
    c1 = refine(ITEM, load_settings(prompts_dir=Path("prompts"), engine="graph",
                                    configuration="C1"), Mock([BAD]))  # type: ignore[arg-type]  # fmt: skip
    assert c1.status == "done"


def test_body_key_ignores_json_key_order() -> None:
    assert body_key("/v1/x", b'{"a":1,"b":2}') == body_key("/v1/x", b'{"b": 2, "a": 1}')
    assert body_key("/v1/x", b"{}") != body_key("/v1/y", b"{}")
