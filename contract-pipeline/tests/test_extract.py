import shutil
from pathlib import Path
from typing import Any

import pytest

from t2s.config import load_settings
from t2s.data import rschema
from t2s.errors import DDLParseError, LLMResponseError
from t2s.extract import (
    code_block,
    contract_call,
    extract_contract,
    extract_schema,
    parse_contract_response,
    schema_call,
)
from t2s.llm import LLMClient, LLMResponse

FIX = Path(__file__).parent / "fixtures"


class NoNetwork:
    def __getattr__(self, name: str) -> Any:
        raise AssertionError("a unit test must not call the LLM")


def _replay(tmp_path: Path) -> LLMClient:
    cache = tmp_path / "cache"
    shutil.copytree(FIX / "llm_cache", cache)
    return LLMClient(load_settings(cache_dir=cache), transport=NoNetwork())


def test_recorded_responses_parse(tmp_path: Path) -> None:
    client = _replay(tmp_path)
    for item in rschema.load(FIX / "rschema_3.jsonl"):
        schema = extract_schema(item.description, client)
        contract = extract_contract(item.description, client)
        assert schema.tables and contract.source == "llm" and contract.keys


class Canned:
    def __init__(self, text: str) -> None:
        self.text = text

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        return LLMResponse(self.text, 1, 1)


def test_parse_errors_are_kept_or_raised() -> None:
    bad = Canned("no code here")
    assert schema_call("d", bad).error is not None
    assert contract_call("d", bad).value is None
    with pytest.raises(DDLParseError):
        extract_schema("d", bad)
    with pytest.raises(LLMResponseError):
        extract_contract("d", bad)


def test_code_block_and_versions() -> None:
    text = "<think>x</think>\n```sql\nA\n```\nthen\n```json\n{}\n```"
    assert code_block(text) == "{}"
    assert code_block("plain") == "plain"
    out = schema_call("d", Canned("```sql\nCREATE TABLE t (a INT PRIMARY KEY);\n```"))
    assert out.version == "schema-v1" and out.value is not None
    with pytest.raises(LLMResponseError):
        parse_contract_response('```json\n{"attributes": 3}\n```')
    text = (
        '```json\n{"attributes": [{"table": "t", "name": "a", "dtype": "int"}],'
        ' "keys": [{"table": "t", "attrs": ["a"], "primary": true}],'
        ' "inclusions": [{"from_table": "t", "from_attrs": ["b"],'
        ' "to_table": "t", "to_attrs": ["a"]}],'
        ' "not_nulls": [{"table": "t", "attr": "zz"}]}\n```'
    )
    contract, dropped = parse_contract_response(text)
    assert len(contract.keys) == 1 and contract.inclusions == [] and len(dropped) == 2
    uneven = text.replace('"from_attrs": ["b"]', '"from_attrs": ["a", "a"]')
    contract, dropped = parse_contract_response(uneven)
    assert contract.inclusions == [] and "same length" in dropped[0]
