"""LLM extraction of a schema and a contract from a description (brief section 4.5)."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from pydantic import BaseModel, ValidationError

from t2s.ddl import parse_ddl
from t2s.errors import DDLParseError, LLMResponseError
from t2s.llm import LLMResponse, load_prompt
from t2s.model import FD, Contract, Inclusion, Key, NotNull, Schema

PROMPTS = Path("prompts")
_FENCE = re.compile(r"```(?:sql|json)?\s*\n(.*?)```", re.S | re.I)
_THINK = re.compile(r"<think>.*?</think>", re.S)
_MODELS: dict[str, type[BaseModel]] = {
    "keys": Key,
    "fds": FD,
    "inclusions": Inclusion,
    "not_nulls": NotNull,
}


class Client(Protocol):
    """The part of LLMClient that extraction uses."""

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        """Return the completion for a prompt."""
        ...


@dataclass
class Extraction[T]:
    """One LLM call and its parsed result. value is None when parsing failed."""

    prompt: str
    version: str
    response: LLMResponse
    value: T | None
    error: str | None = None
    dropped: list[str] = field(default_factory=list)


def code_block(text: str) -> str:
    """Return the last fenced code block of a response, or the whole text when it has none.

    Args:
        text: The response text.

    Returns:
        The code inside the block.
    """
    text = _THINK.sub("", text)
    blocks = _FENCE.findall(text)
    return blocks[-1].strip() if blocks else text.strip()


def _ask(client: Client, name: str, purpose: str, prompts: Path, **fields: str) -> Extraction[str]:
    version, template = load_prompt(prompts / f"{name}.txt")
    prompt = template.format(**fields)
    resp = client.complete(prompt, version, purpose)
    return Extraction(prompt, version, resp, resp.content)


def parse_schema_response(text: str) -> Schema:
    """Parse the DDL in a response.

    Args:
        text: The response text.

    Returns:
        The schema.

    Raises:
        DDLParseError: The DDL does not parse.
    """
    return parse_ddl(code_block(text))


def _refs(field: str, c: dict[str, Any]) -> list[str]:
    if field == "inclusions":
        return [f"{c['from_table']}.{a}" for a in c["from_attrs"]] + [
            f"{c['to_table']}.{a}" for a in c["to_attrs"]
        ]
    names = [n for f in ("attrs", "lhs", "rhs") for n in c.get(f, [])]
    names += [c["attr"]] if "attr" in c else []
    return [f"{c['table']}.{n}" for n in names]


def validate_contract(data: dict[str, Any]) -> tuple[Contract, list[str]]:
    """Validate contract data. Drop constraints that are not valid.

    A constraint is not valid when it names an undeclared attribute or fails its own model
    check, for example an inclusion with lists of different lengths. A "quote" field is
    removed before the check.

    Args:
        data: The attributes and the constraint lists.

    Returns:
        The contract with source llm, and one line per dropped constraint.

    Raises:
        LLMResponseError: The data does not match the data model.
    """
    try:
        known = {f"{a['table']}.{a['name']}" for a in data["attributes"]}
        dropped: list[str] = []
        out: dict[str, Any] = {"attributes": data["attributes"]}
        for field in ("keys", "fds", "inclusions", "not_nulls"):
            keep = []
            for c in data.get(field, []):
                c = {k: v for k, v in c.items() if k != "quote"}
                bad = [r for r in _refs(field, c) if r not in known]
                if bad:
                    dropped.append(f"undeclared attributes {bad} in {field[:-1]}")
                    continue
                try:
                    _MODELS[field].model_validate(c)
                except ValidationError as e:
                    dropped.append(f"{field[:-1]} not valid: {e.errors()[0]['msg']}")
                    continue
                keep.append(c)
            out[field] = keep
        return Contract.model_validate({**out, "source": "llm"}), dropped
    except (ValidationError, TypeError, KeyError, AttributeError) as e:
        raise LLMResponseError(f"contract response is not valid: {e}") from e


def parse_json(text: str) -> dict[str, Any]:
    """Parse the JSON object in a response.

    Raises:
        LLMResponseError: The text has no JSON object.
    """
    try:
        data = json.loads(code_block(text))
    except json.JSONDecodeError as e:
        raise LLMResponseError(f"contract response is not valid: {e}") from e
    if not isinstance(data, dict):
        raise LLMResponseError("contract response is not a JSON object")
    return data


def parse_contract_response(text: str) -> tuple[Contract, list[str]]:
    """Parse the contract JSON in a response. Drop constraints that are not valid.

    Args:
        text: The response text.

    Returns:
        The contract with source llm, and one line per dropped constraint.

    Raises:
        LLMResponseError: The JSON is not valid or does not match the data model.
    """
    return validate_contract(parse_json(text))


def schema_call(
    description: str, client: Client, prompts: Path = PROMPTS, name: str = "schema", **extra: str
) -> Extraction[Schema]:
    """Ask for a schema. A parse error is kept in the result, not raised.

    Args:
        description: The requirements text.
        client: The LLM client.
        prompts: The prompt directory.
        name: The prompt file name without .txt, for example schema or revise.
        **extra: Other template fields, for example ddl and feedback.

    Returns:
        The call and the parsed schema, or the parse error.
    """
    ask = _ask(client, name, name, prompts, description=description, **extra)
    try:
        return Extraction(
            ask.prompt, ask.version, ask.response, parse_schema_response(ask.response.content)
        )
    except DDLParseError as e:
        return Extraction(ask.prompt, ask.version, ask.response, None, str(e))


def inventory(description: str, client: Client, prompts: Path, name: str) -> str:
    """Return the answer of the table list prompt, which fills {tables} in the contract prompt."""
    return _ask(client, name, "inventory", prompts, description=description).response.content


def contract_call(
    description: str,
    client: Client,
    prompts: Path = PROMPTS,
    name: str = "contract",
    **fields: str,
) -> Extraction[Contract]:
    """Ask for a contract. A parse error is kept in the result, not raised.

    Args:
        description: The requirements text.
        client: The LLM client.
        prompts: The prompt directory.
        name: The prompt file name without .txt.
        **fields: Other prompt fields, for example tables.

    Returns:
        The call and the parsed contract, or the parse error.
    """
    ask = _ask(client, name, "contract", prompts, description=description, **fields)
    try:
        value, dropped = parse_contract_response(ask.response.content)
        return Extraction(ask.prompt, ask.version, ask.response, value, dropped=dropped)
    except LLMResponseError as e:
        return Extraction(ask.prompt, ask.version, ask.response, None, str(e))


def extract_schema(description: str, client: Client) -> Schema:
    """Ask the LLM for DDL and parse it.

    Args:
        description: The requirements text.
        client: The LLM client.

    Returns:
        The schema.

    Raises:
        DDLParseError: The DDL does not parse.
    """
    out = schema_call(description, client)
    if out.value is None:
        raise DDLParseError(out.error or "no schema")
    return out.value


def extract_contract(description: str, client: Client) -> Contract:
    """Ask the LLM for constraints in the fixed JSON form.

    Args:
        description: The requirements text.
        client: The LLM client.

    Returns:
        The contract with source llm.

    Raises:
        LLMResponseError: The response does not match the data model.
    """
    out = contract_call(description, client)
    if out.value is None:
        raise LLMResponseError(out.error or "no contract")
    return out.value
