import json
from pathlib import Path
from typing import Any

from t2s.extract_staged import rule_key, staged_contract_call, vote
from t2s.llm import LLMResponse

ER = {
    "entities": [{"name": "dept", "quote": "Departments"}],
    "relationships": [{"from": "emp", "to": "dept", "cardinality": "1:N", "quote": "works in"}],
    "attributes": [{"table": "dept", "name": "id", "dtype": "int"},
                   {"table": "emp", "name": "id", "dtype": "int"},
                   {"table": "emp", "name": "dept_id", "dtype": "int"}],
}  # fmt: skip
PK_DEPT = {"table": "dept", "attrs": ["id"], "primary": True, "quote": ""}
PK_EMP = {"table": "emp", "attrs": ["id"], "primary": True, "quote": ""}
FK = {"from_table": "emp", "from_attrs": ["dept_id"], "to_table": "dept", "to_attrs": ["id"],
      "quote": "works in"}  # fmt: skip


class Mock:
    def __init__(self, answers: list[Any]) -> None:
        self.answers = answers
        self.calls: list[tuple[str, int]] = []

    def complete(self, prompt: str, version: str, purpose: str, sample: int = 0) -> LLMResponse:
        self.calls.append((purpose, sample))
        a = self.answers.pop(0)
        return LLMResponse(f"```json\n{json.dumps(a) if isinstance(a, dict) else a}\n```", 5, 7)


def _rules(*keys: dict[str, Any], incs: tuple[dict[str, Any], ...] = ()) -> dict[str, Any]:
    return {"keys": list(keys), "fds": [], "inclusions": list(incs), "not_nulls": []}


def test_two_stages_give_one_contract() -> None:
    m = Mock([ER, _rules(PK_DEPT, PK_EMP, incs=(FK,))])
    out = staged_contract_call("text", m, Path("prompts"))
    assert out.value is not None and out.error is None
    assert len(out.value.keys) == 2 and len(out.value.inclusions) == 1
    assert m.calls == [("contract_er", 0), ("contract_rules", 0)]
    assert out.response.tokens_out == 14 and "----" in out.prompt


def test_votes_keep_majority_rules() -> None:
    m = Mock([ER, _rules(PK_DEPT, PK_EMP, incs=(FK,)), _rules(PK_DEPT, PK_EMP), "not json",
              _rules(PK_DEPT, PK_EMP, incs=(FK,))])  # fmt: skip
    out = staged_contract_call("text", m, Path("prompts"), votes=4)
    assert [s for _, s in m.calls] == [0, 0, 1, 2, 3]
    assert out.value is not None and len(out.value.inclusions) == 1  # 2 of 3 parsed samples


def test_vote_keeps_one_primary_key_per_table() -> None:
    other = {"table": "dept", "attrs": ["name"], "primary": True}
    out = vote([_rules(PK_DEPT), _rules(PK_DEPT, other), _rules(other, PK_DEPT)])
    assert [k["attrs"] for k in out["keys"]] == [["id"]]
    assert rule_key("keys", {"table": "t", "attrs": ["b", "a"], "primary": False}) == rule_key(
        "keys", {"table": "t", "attrs": ["a", "b"], "primary": False, "quote": "x"}
    )


def test_bad_er_answer_is_an_error_not_a_raise() -> None:
    out = staged_contract_call("text", Mock(["no json here"]), Path("prompts"))
    assert out.value is None and out.error is not None
    out = staged_contract_call("text", Mock([ER, "bad"]), Path("prompts"))
    assert out.value is None and "no rules sample" in (out.error or "")
