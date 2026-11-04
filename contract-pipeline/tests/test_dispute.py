import json
from pathlib import Path

from t2s.config import load_settings
from t2s.data.rschema import Item
from t2s.ddl import parse_ddl
from t2s.dispute import Amendments, parse_answer, quote_ok
from t2s.feedback import render
from t2s.llm import LLMResponse
from t2s.loop import refine
from t2s.model import Contract, Instance, Key, NotNull, Violation

GOOD = "CREATE TABLE dept (id INTEGER PRIMARY KEY, name TEXT NOT NULL);"
ITEM = Item(item_id="x", description="Departments have an id and a name.", gold_ddl=GOOD,
            gold_schema=parse_ddl(GOOD))  # fmt: skip
CONTRACT = {
    "attributes": [{"table": "dept", "name": "id", "dtype": "int"},
                   {"table": "dept", "name": "name", "dtype": "text"}],
    "keys": [{"table": "dept", "attrs": ["id"], "primary": True}],
    "fds": [], "inclusions": [], "not_nulls": [{"table": "dept", "attr": "name"}],
}  # fmt: skip


class Mock:
    def __init__(self, answers: list[str]) -> None:
        self.answers = answers

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        if purpose == "contract":
            return LLMResponse(f"```json\n{json.dumps(CONTRACT)}\n```", 1, 1)
        text = self.answers.pop(0)
        return LLMResponse(text if "```" in text else f"```sql\n{text}\n```", 1, 1)

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [[float(i == j) for j in range(8)] for i, _ in enumerate(texts)]


TEXT = "Departments have an id and a name. Names can repeat."
EMPTY = Instance(rows={})
STRONG = Violation(direction="too_strong", constraint=Key(table="d", attrs=["n"], primary=False),
                   instance=EMPTY)  # fmt: skip
WEAK = Violation(direction="too_weak", constraint=NotNull(table="d", attr="n"), instance=EMPTY)


def _answer(keep: list[object], dispute: list[object]) -> str:
    return f"```json\n{json.dumps({'keep': keep, 'dispute': dispute})}\n```\n```sql\nX\n```"


def test_quote_must_occur_in_text_with_two_words() -> None:
    assert quote_ok("names CAN repeat!", TEXT)
    assert not quote_ok("repeat", TEXT) and not quote_ok("names are unique", TEXT)
    assert not quote_ok(None, TEXT)


def test_parse_answer_is_robust() -> None:
    assert parse_answer("no json") == {"keep": [], "dispute": []}
    assert parse_answer("```json\n[1]\n```") == {"keep": [], "dispute": []}
    assert parse_answer("```json\n{bad\n```") == {"keep": [], "dispute": []}
    assert parse_answer(_answer([{"rule": 1}, 3], [])) == {"keep": [{"rule": 1}], "dispute": []}


def test_update_accepts_only_quoted_entries_of_the_right_direction() -> None:
    a = Amendments()
    lines = a.update(
        _answer([{"rule": 1, "quote": "an id and a name"}, {"rule": 2, "quote": "an id"},
                 {"rule": 9, "quote": "an id"}],
                [{"rule": 2, "quote": "Names can repeat"}, {"rule": 1, "quote": "x y"}]),
        [STRONG, WEAK], TEXT,
    )  # fmt: skip
    assert a.add == [STRONG.constraint] and a.drop == [WEAK.constraint]
    assert sum("accepted" in ln for ln in lines) == 2 and len(lines) == 5
    assert a.take_notes() == lines and a.take_notes() == []
    spec = Contract.model_validate({"attributes": [{"table": "d", "name": "n", "dtype": "text"}],
                                    "not_nulls": [{"table": "d", "attr": "n"}],
                                    "source": "llm"})  # fmt: skip
    out = a.apply(spec)
    assert out.not_nulls == [] and out.keys == [STRONG.constraint]


def test_render_numbers_violations() -> None:
    text = render([STRONG, WEAK], "F2", numbered=True)
    assert "- R1. Too strong" in text and "- R2. Too weak" in text


def test_dispute_channel_in_the_loop() -> None:
    bad = "CREATE TABLE dept (id INTEGER, name TEXT NOT NULL);"
    answer = (
        _answer([], [{"rule": 1, "quote": "Departments have an id"}]) + "\n```sql\n" + bad + "\n```"
    )
    s = load_settings(prompts_dir=Path("prompts"), disputes=True, max_rounds=1)
    rec = refine(ITEM, s, Mock([bad, answer]))  # type: ignore[arg-type]
    assert rec.rounds[1].prompt_version == "revise-dispute-v1"
    assert "R1." in (rec.rounds[0].feedback or "")
    assert any("dispute R1 accepted" in d for d in rec.rounds[1].dropped)
    assert rec.status == "pass"
