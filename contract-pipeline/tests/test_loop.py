import json
from pathlib import Path
from typing import Any

from t2s.config import Settings, load_settings
from t2s.data.rschema import Item
from t2s.ddl import parse_ddl
from t2s.errors import LLMCapacityError
from t2s.llm import LLMResponse
from t2s.loop import refine

GOOD = "CREATE TABLE dept (id INTEGER PRIMARY KEY, name TEXT NOT NULL);"
BAD = "CREATE TABLE dept (id INTEGER, name TEXT NOT NULL);"
CONTRACT = {
    "attributes": [{"table": "dept", "name": "id", "dtype": "int"},
                   {"table": "dept", "name": "name", "dtype": "text"}],
    "keys": [{"table": "dept", "attrs": ["id"], "primary": True}],
    "fds": [], "inclusions": [], "not_nulls": [{"table": "dept", "attr": "name"}],
}  # fmt: skip
ITEM = Item(item_id="x", description="Departments have an id and a name.", gold_ddl=GOOD,
            gold_schema=parse_ddl(GOOD))  # fmt: skip


class Mock:
    def __init__(self, schemas: list[str], contract: Any = CONTRACT, fail: bool = False) -> None:
        self.schemas = schemas
        self.contract = contract
        self.fail = fail
        self.prompts: list[tuple[str, str]] = []

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        self.prompts.append((purpose, prompt))
        if self.fail:
            raise LLMCapacityError("503 insufficient_capacity")
        if purpose == "contract":
            text = json.dumps(self.contract) if isinstance(self.contract, dict) else self.contract
            return LLMResponse(f"```json\n{text}\n```", 10, 20)
        return LLMResponse(f"```sql\n{self.schemas.pop(0)}\n```", 10, 20)

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [[float(i == j) for j in range(8)] for i, _ in enumerate(texts)]


def _s(**kw: Any) -> Settings:
    return load_settings(prompts_dir=Path("prompts"), **kw)


def test_bad_then_good_stops_after_round_1() -> None:
    client = Mock([BAD, GOOD, GOOD])
    rec = refine(ITEM, _s(), client)  # type: ignore[arg-type]
    assert rec.status == "pass" and len(rec.rounds) == 2
    assert rec.rounds[0].check is not None and not rec.rounds[0].check.passed
    assert rec.rounds[0].feedback is not None and "Example data" in rec.rounds[0].feedback
    revise = [p for purpose, p in client.prompts if purpose == "revise"]
    assert len(revise) == 1 and "Too weak" in revise[0]
    assert rec.extraction is not None and rec.contract is not None


def test_feedback_level_f1_hides_details() -> None:
    client = Mock([BAD, GOOD])
    rec = refine(ITEM, _s(feedback_level="F1"), client)  # type: ignore[arg-type]
    assert rec.rounds[0].feedback == "Verification failed."


def test_round_limit_and_parse_error() -> None:
    client = Mock(["not sql at all", BAD, BAD])
    rec = refine(ITEM, _s(max_rounds=2), client)  # type: ignore[arg-type]
    assert rec.status == "fail" and len(rec.rounds) == 3
    assert rec.rounds[0].error is not None and "did not parse" in (rec.rounds[0].feedback or "")


def test_c1_c3_and_errors() -> None:
    rec = refine(ITEM, _s(configuration="C1"), Mock([BAD]))  # type: ignore[arg-type]
    assert rec.status == "done" and len(rec.rounds) == 1 and rec.rounds[0].check is None
    c3 = Mock([GOOD])
    rec = refine(ITEM, _s(configuration="C3"), c3)  # type: ignore[arg-type]
    assert rec.status == "pass" and "dept: id INTEGER, name TEXT" in c3.prompts[0][1]
    rec = refine(ITEM, _s(), Mock([GOOD], contract="{bad json"))  # type: ignore[arg-type]
    assert rec.status == "error" and rec.error == "contract extraction failed"
    rec = refine(ITEM, _s(), Mock([GOOD], fail=True))  # type: ignore[arg-type]
    assert rec.status == "error" and "LLMCapacityError" in (rec.error or "")


def test_c4_synthesizes_from_contract() -> None:
    rec = refine(ITEM, _s(configuration="C4"), Mock([]))  # type: ignore[arg-type]
    assert rec.status == "done" and rec.final_schema is not None
    assert rec.final_schema.tables[0].name == "dept"
    rec = refine(ITEM, _s(configuration="C4"), Mock([], contract="{bad"))  # type: ignore[arg-type]
    assert rec.status == "error"
    plus = refine(ITEM, _s(configuration="C4", c4_plus=True), Mock([]))  # type: ignore[arg-type]
    assert plus.status == "done" and plus.rounds[0].prompt_version == "bernstein-plus-v1"


def test_check_ddl_fails_a_schema_that_sqlite_cannot_build() -> None:
    fk_to_name = (
        "CREATE TABLE dept (id INTEGER PRIMARY KEY, name TEXT NOT NULL);"
        "CREATE TABLE emp (id INTEGER PRIMARY KEY, dept TEXT REFERENCES dept (name));"
    )
    rec = refine(ITEM, _s(check_ddl=True), Mock([fk_to_name, GOOD]))  # type: ignore[arg-type]
    assert rec.status == "pass" and len(rec.rounds) == 2
    assert "foreign key mismatch" in (rec.rounds[0].feedback or "")
    off = refine(ITEM, _s(), Mock([fk_to_name]))  # type: ignore[arg-type]
    assert off.status == "pass" and len(off.rounds) == 1


def test_skip_strong_notnull_ignores_extra_not_null() -> None:
    no_nn = {**CONTRACT, "not_nulls": []}
    on = refine(ITEM, _s(skip_strong_notnull=True), Mock([GOOD], no_nn))  # type: ignore[arg-type]
    assert on.status == "pass" and len(on.rounds) == 1
    off = refine(ITEM, _s(max_rounds=1), Mock([GOOD, GOOD], no_nn))  # type: ignore[arg-type]
    assert off.status == "fail"


def test_schema_names_from_contract_lists_contract_columns() -> None:
    client = Mock([GOOD])
    rec = refine(ITEM, _s(schema_names_from_contract=True), client)  # type: ignore[arg-type]
    assert rec.status == "pass"
    assert [p for p, _ in client.prompts] == ["contract", "schema_gold_attrs"]
    assert "- dept: id INTEGER, name TEXT" in client.prompts[1][1]


class JudgeMock(Mock):
    def __init__(self, schemas: list[str], said: str) -> None:
        super().__init__(schemas)
        self.said = said

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        if purpose == "judge":
            self.prompts.append((purpose, prompt))
            return LLMResponse(f"Reason.\n{self.said}", 5, 5)
        return super().complete(prompt, prompt_version, purpose)


def test_judge_drops_a_contract_rule_that_the_text_allows() -> None:
    client = JudgeMock([BAD], "ALLOWED")
    rec = refine(ITEM, _s(judge_model="j", max_rounds=0), client)  # type: ignore[arg-type]
    assert rec.status == "pass" and any(p == "judge" for p, _ in client.prompts)
    assert any("judge: too_weak" in d for d in rec.rounds[0].dropped)


def test_judge_keeps_the_violation_when_the_text_forbids_the_data() -> None:
    client = JudgeMock([BAD], "FORBIDDEN")
    rec = refine(ITEM, _s(judge_model="j", max_rounds=0), client)  # type: ignore[arg-type]
    assert rec.status == "fail"
