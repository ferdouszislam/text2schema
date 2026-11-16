"""Counterexample-guided refinement loop (brief section 4.9, paper section 3.6).

Round 0 extracts the contract once (decision D4) and a first schema. Each later round
checks the schema, stops on a pass, and else sends the rendered feedback back to the LLM
for a revised schema. The loop sends at most max_rounds revision requests.
"""

import time
from typing import Any

from t2s import log, store, tracing
from t2s.align import align, project_with_drops, restrict
from t2s.baselines import bernstein
from t2s.compile import compile_contract
from t2s.config import Settings
from t2s.data.rschema import Item
from t2s.ddl import DDL_TYPE, to_ddl
from t2s.dispute import Amendments
from t2s.errors import LLMError
from t2s.eval.sqlite_check import ddl_error
from t2s.extract import Extraction, code_block, contract_call, inventory, schema_call
from t2s.extract_staged import staged_contract_call
from t2s.feedback import FAIL, render
from t2s.gold import gold_contract
from t2s.judge import judge
from t2s.llm import LLMClient, LLMResponse
from t2s.model import CheckResult, Contract, ItemRecord, NotNull, Round, Schema, Table
from t2s.verify.check import check_contracts

_log = log.get("loop")


def contract_tables(contract: Contract) -> Schema:
    """Group the attributes of a contract into tables, for alignment only."""
    tables: dict[str, list[Any]] = {}
    for a in contract.attributes:
        tables.setdefault(a.table, []).append(a)
    return Schema(tables=[Table(name=t, attributes=attrs) for t, attrs in tables.items()])


def verify(
    schema: Schema,
    contract: Contract,
    s: Settings,
    client: LLMClient | None,
    amend: Amendments | None = None,
) -> tuple[CheckResult, list[str]]:
    """Align the contract to the schema, then run the two-sided check on matched attributes.

    Args:
        schema: The generated schema.
        contract: The contract, in its own names.
        s: The settings.
        client: The client for embeddings. None uses lexical alignment only.
        amend: Contract changes from the dispute channel, applied after alignment.

    Returns:
        The check result, and one line per constraint that alignment dropped.
    """
    embed = client.embed if client is not None else None
    al = align(
        schema, contract_tables(contract), embed, s.align_lcs_threshold, s.align_embed_threshold
    )
    spec, dropped = project_with_drops(contract, al, schema)
    spec = amend.apply(spec) if amend is not None else spec
    impl, dropped_impl = restrict(schema.as_contract(), {p[0] for p in al.pairs})
    result = check_contracts(impl, spec, s.bound_k, s.solver_timeout_s)
    if s.skip_strong_notnull:  # the text rarely says that a value may be missing
        kept = [
            v
            for v in result.violations
            if v.direction != "too_strong" or not isinstance(v.constraint, NotNull)
        ]
        result = result.model_copy(update={"violations": kept})
    return result, dropped + dropped_impl


def _round(index: int, call: Extraction[Schema]) -> Round:
    r = call.response
    return Round(
        index=index, prompt=call.prompt, prompt_version=call.version, request=r.request,
        response=r.content, schema_out=call.value, error=call.error,
        tokens_in=r.tokens_in, tokens_out=r.tokens_out,
    )  # fmt: skip


def _set_round(index: int) -> None:
    ctx = store.current.get()
    if ctx is not None:
        ctx.round = index
    log.bind(round=index)


def _feedback(rnd: Round, s: Settings) -> str:
    if rnd.schema_out is None:
        return f"{FAIL}\n- The DDL did not parse: {rnd.error}"
    violations = rnd.check.violations if rnd.check else []
    text = render(violations, s.feedback_level, rnd.index + 1, s.hints, s.disputes)
    if rnd.error:
        text += f"\n- SQLite cannot build the schema: {rnd.error}"
    return text


def _first_schema(
    item: Item, s: Settings, client: LLMClient, names: Schema | None = None
) -> Extraction[Schema]:
    """Ask for the first schema. With C3 or names, the tables and columns are given."""
    src = item.gold_schema if s.configuration == "C3" else names
    if src is not None:
        lines = [f"- {t.name}: " + ", ".join(f"{a.name} {DDL_TYPE[a.dtype]}" for a in t.attributes)
                 for t in src.tables]  # fmt: skip
        return schema_call(item.description, client, s.prompts_dir, "schema_gold_attrs",
                           attributes="\n".join(lines))  # fmt: skip
    return schema_call(item.description, client, s.prompts_dir)


class _Sample:
    """A client view that asks for sample k: a new answer with its own cache entry."""

    def __init__(self, client: LLMClient, k: int) -> None:
        self.client, self.k = client, k

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        return self.client.complete(prompt, prompt_version, purpose, sample=self.k)


def _contract(item: Item, s: Settings, client: LLMClient, rec: ItemRecord) -> Contract | None:
    if s.configuration == "C3":
        return gold_contract(item.gold_schema)
    if s.extraction == "staged":
        call = staged_contract_call(item.description, client, s.prompts_dir, s.contract_votes)
    else:
        f: dict[str, str] = {}
        if s.inventory_prompt:
            f["tables"] = inventory(item.description, client, s.prompts_dir, s.inventory_prompt)
        call = contract_call(item.description, client, s.prompts_dir, s.contract_prompt, **f)
        for k in range(1, s.contract_retries + 1):
            if call.value is not None and call.value.attributes:
                break
            again = _Sample(client, k)
            call = contract_call(item.description, again, s.prompts_dir, s.contract_prompt, **f)
    r = call.response
    rec.extraction = Round(
        index=-1, prompt=call.prompt, prompt_version=call.version, request=r.request,
        response=r.content, error=call.error, dropped=call.dropped,
        tokens_in=r.tokens_in, tokens_out=r.tokens_out,
    )  # fmt: skip
    return call.value


def _check_round(
    rnd: Round, contract: Contract, s: Settings, client: LLMClient, amend: Amendments
) -> bool:
    if rnd.schema_out is None:
        return False
    with tracing.tracer().start_as_current_span("check"):
        rnd.check, rnd.dropped = verify(rnd.schema_out, contract, s, client, amend)
    rnd.dropped += amend.take_notes()
    if s.check_ddl:
        rnd.error = ddl_error(rnd.schema_out)
    _log.info("round_checked", passed=rnd.check.passed, violations=len(rnd.check.violations))
    return rnd.check.passed and rnd.error is None


def _judged(
    rnd: Round, item: Item, contract: Contract, s: Settings, client: LLMClient, amend: Amendments
) -> bool:
    """Let the judge settle the violations, then check again. False when the judge is off."""
    if s.judge_model is None or rnd.check is None or not rnd.check.violations:
        return False
    j = judge(rnd.check.violations, item.description, client, s.prompts_dir, s.judge_max)
    amend.add += [c for c in j.add if c not in amend.add]
    amend.drop += [c for c in j.drop if c not in amend.drop]
    amend.notes += j.notes
    return _check_round(rnd, contract, s, client, amend)


def _revise(item: Item, prev: Round, s: Settings, client: LLMClient) -> Round:
    prev.feedback = _feedback(prev, s)
    ddl = to_ddl(prev.schema_out) if prev.schema_out else code_block(prev.response)
    _set_round(prev.index + 1)
    with tracing.tracer().start_as_current_span("round") as span:
        span.set_attribute("round", prev.index + 1)
        name = "revise_dispute" if s.disputes else "revise"
        call = schema_call(item.description, client, s.prompts_dir, name,
                           ddl=ddl, feedback=prev.feedback)  # fmt: skip
    return _round(prev.index + 1, call)


def refine(item: Item, config: Settings, client: LLMClient) -> ItemRecord:
    """Run one item through extraction and the refinement loop.

    C1 stops after the first schema. C2 checks against the LLM contract. C3 supplies the gold
    attributes and checks against the gold contract.

    Args:
        item: The RSchema item.
        config: The settings.
        client: The LLM client.

    Returns:
        The item record. An LLM failure gives status error and does not raise.
    """
    start = time.monotonic()
    rec = ItemRecord(item_id=item.item_id, rounds=[])
    try:
        _run(item, config, client, rec)
    except LLMError as e:
        rec.status, rec.error = "error", f"{type(e).__name__}: {e}"
        _log.error("item_failed", error=rec.error)
    last = next((r for r in reversed(rec.rounds) if r.schema_out is not None), None)
    rec.final_schema = last.schema_out if last else None
    rec.final_check = last.check if last else None
    rec.duration_s = time.monotonic() - start
    return rec


def _run_c4(item: Item, s: Settings, client: LLMClient, rec: ItemRecord) -> None:
    contract = _contract(item, s, client, rec)
    if contract is None:
        rec.status, rec.error = "error", "contract extraction failed"
        return
    rec.contract = contract
    schema, notes = (bernstein.from_contract_plus(contract) if s.c4_plus
                     else (bernstein.from_contract(contract), []))  # fmt: skip
    version = "bernstein-plus-v1" if s.c4_plus else "bernstein-v1"
    rec.rounds.append(Round(index=0, prompt="", prompt_version=version, request={},
                            response=to_ddl(schema), schema_out=schema, dropped=notes))  # fmt: skip
    rec.status = "done"


def _run_c5(item: Item, s: Settings, client: LLMClient, rec: ItemRecord) -> None:
    """Compile the contract to DDL, then check the DDL against the contract (T30, T31).

    The check is translation validation: a violation is a contract rule that SQL cannot
    state (a non-key FD, or a foreign key to a non-key). The item passes when there is none.
    """
    contract = _contract(item, s, client, rec)
    if contract is None or not contract.attributes:
        rec.status, rec.error = "error", "contract extraction failed"
        return
    rec.contract = contract
    schema = compile_contract(contract)
    rnd = Round(index=0, prompt="", prompt_version="compile-v1", request={},
                response=to_ddl(schema), schema_out=schema)  # fmt: skip
    rec.rounds.append(rnd)
    rec.status = "pass" if _check_round(rnd, contract, s, client, Amendments()) else "fail"


def _run(item: Item, s: Settings, client: LLMClient, rec: ItemRecord) -> None:
    _set_round(0)
    if s.configuration == "C4":
        _run_c4(item, s, client, rec)
        return
    if s.configuration == "C5":
        _run_c5(item, s, client, rec)
        return
    if s.engine == "graph" or s.revision == "edit":
        from t2s.agents.graph import run_flow  # the graph module imports this one

        run_flow(item, s, client, rec)
        return
    contract = _contract(item, s, client, rec) if s.schema_names_from_contract else None
    names = contract_tables(contract) if contract is not None else None
    rnd = _round(0, _first_schema(item, s, client, names))
    rec.rounds.append(rnd)
    if s.configuration == "C1":
        rec.status = "done" if rnd.schema_out else "error"
        return
    contract = contract or _contract(item, s, client, rec)
    if contract is None:
        rec.status, rec.error = "error", "contract extraction failed"
        return
    rec.contract = contract
    amend = Amendments()
    for _ in range(s.max_rounds):
        if _check_round(rnd, contract, s, client, amend) or _judged(
            rnd, item, contract, s, client, amend
        ):
            rec.status = "pass"
            return
        prev = rnd
        rnd = _revise(item, rnd, s, client)
        rec.rounds.append(rnd)
        if s.disputes and prev.check is not None:
            amend.update(rnd.response, prev.check.violations, item.description)
    ok = _check_round(rnd, contract, s, client, amend) or _judged(
        rnd, item, contract, s, client, amend
    )
    rec.status = "pass" if ok else "fail"
