"""Staged contract extraction, with optional self-consistency votes (tuning candidates).

Stage 1 (contract_er) sketches entities and relationships and lists the attributes.
Stage 2 (contract_rules) lists the constraints over those attributes, each with a quote.
Each stage returns less text than the one-call contract prompt, so it fits the output cap.

With votes > 1, stage 2 runs votes times (sample 0 at temperature 0, the others at
vote_temperature). A constraint is kept when more than half of the samples have it. Each
table keeps at most one primary key: the one with the most votes.
"""

import json
from collections import Counter
from pathlib import Path
from typing import Any

from t2s.errors import LLMResponseError
from t2s.extract import Client, Extraction, parse_json, validate_contract
from t2s.llm import LLMResponse, load_prompt
from t2s.model import Contract

FIELDS = ("keys", "fds", "inclusions", "not_nulls")


def _call(client: Client, prompts: Path, name: str, sample: int, **fields: str) -> tuple[
    str, str, LLMResponse
]:  # fmt: skip
    version, template = load_prompt(prompts / f"{name}.txt")
    prompt = template.format(**fields)
    if sample:
        return prompt, version, client.complete(prompt, version, name, sample=sample)  # type: ignore[call-arg]
    return prompt, version, client.complete(prompt, version, name)


def rule_key(field: str, c: dict[str, Any]) -> str:
    """Return a key that is equal for two constraints with the same meaning."""
    c = {k: v for k, v in c.items() if k != "quote"}
    for f in ("attrs", "lhs", "rhs"):
        if isinstance(c.get(f), list):
            c[f] = sorted(c[f])
    return field + json.dumps(c, sort_keys=True)


def vote(samples: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Keep the constraints that more than half of the samples have.

    Args:
        samples: Parsed stage 2 answers.

    Returns:
        The kept constraints per field. A table keeps only its most voted primary key.
    """
    out: dict[str, list[dict[str, Any]]] = {}
    for field in FIELDS:
        counts: Counter[str] = Counter()
        first: dict[str, dict[str, Any]] = {}
        for s in samples:
            seen = {rule_key(field, c): c for c in s.get(field, []) if isinstance(c, dict)}
            counts.update(seen.keys())
            for k, c in seen.items():
                first.setdefault(k, c)
        kept = [k for k, n in counts.most_common() if n * 2 > len(samples)]
        out[field] = [first[k] for k in kept]
    primary: set[str] = set()
    keys: list[dict[str, Any]] = []
    for key in out["keys"]:  # most voted first
        if key.get("primary") and key.get("table") in primary:
            continue
        if key.get("primary"):
            primary.add(str(key.get("table")))
        keys.append(key)
    out["keys"] = keys
    return out


def _merge(prompts: list[str], versions: list[str], resps: list[LLMResponse]) -> tuple[
    str, str, LLMResponse
]:  # fmt: skip
    sep = "\n\n----\n\n"
    resp = LLMResponse(
        sep.join(r.content for r in resps),
        sum(r.tokens_in for r in resps),
        sum(r.tokens_out for r in resps),
        request=resps[-1].request,
    )
    return sep.join(prompts), "+".join(dict.fromkeys(versions)), resp


def staged_contract_call(
    description: str, client: Client, prompts: Path, votes: int = 1
) -> Extraction[Contract]:
    """Ask for a contract in two stages. A parse error is kept in the result, not raised.

    Args:
        description: The requirements text.
        client: The LLM client.
        prompts: The prompt directory.
        votes: The number of stage 2 samples.

    Returns:
        All calls as one record, and the parsed contract or the parse error.
    """
    p1, v1, r1 = _call(client, prompts, "contract_er", 0, description=description)
    calls = [(p1, v1, r1)]
    try:
        er = parse_json(r1.content)
        attrs = json.dumps(er["attributes"], indent=0)
        rels = json.dumps(er.get("relationships", []), indent=0)
        samples = []
        for i in range(votes):
            call = _call(client, prompts, "contract_rules", i, description=description,
                         attributes=attrs, relationships=rels)  # fmt: skip
            calls.append(call)
            try:
                samples.append(parse_json(call[2].content))
            except LLMResponseError:
                continue  # a sample that does not parse has no vote
        if not samples:
            raise LLMResponseError("no rules sample parsed")
        rules = samples[0] if votes == 1 else vote(samples)
        value, dropped = validate_contract({"attributes": er["attributes"], **rules})
        prompt, version, resp = _merge(*map(list, zip(*calls, strict=True)))
        return Extraction(prompt, version, resp, value, dropped=dropped)
    except (LLMResponseError, KeyError, TypeError) as e:
        prompt, version, resp = _merge(*map(list, zip(*calls, strict=True)))
        return Extraction(prompt, version, resp, None, str(e))
