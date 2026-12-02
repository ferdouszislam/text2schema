"""Edit agent (exploration F): revise a schema with typed edit tools instead of a rewrite.

The agent sees the requirements, the current DDL, and the verifier feedback. It changes the
shared Workspace through tools only, so the parts that the feedback does not name stay as
they are. The model is a PydanticAI OpenAIChatModel on our gateway, through the HTTP cache.
"""

from pydantic_ai import Agent, ModelRetry, RunContext, UsageLimits
from pydantic_ai.exceptions import AgentRunError
from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIChatModel, OpenAIChatModelSettings
from pydantic_ai.providers.openai import OpenAIProvider

from t2s.agents.http_cache import openai_client
from t2s.agents.workspace import EditError, Workspace
from t2s.config import Settings
from t2s.ddl import to_ddl
from t2s.llm import load_prompt
from t2s.model import Dtype, Round, Schema

edit_agent: Agent[Workspace, str] = Agent(deps_type=Workspace, output_type=str, retries=3)


@edit_agent.tool
def add_key(ctx: RunContext[Workspace], table: str, columns: list[str], primary: bool) -> str:
    """Add a PRIMARY KEY (primary true) or a UNIQUE key (primary false) on the columns."""
    try:
        return ctx.deps.add_key(table, columns, primary)
    except EditError as e:
        raise ModelRetry(str(e)) from e


@edit_agent.tool
def drop_key(ctx: RunContext[Workspace], table: str, columns: list[str]) -> str:
    """Remove the PRIMARY KEY or UNIQUE key on exactly these columns."""
    try:
        return ctx.deps.drop_key(table, columns)
    except EditError as e:
        raise ModelRetry(str(e)) from e


@edit_agent.tool
def add_foreign_key(
    ctx: RunContext[Workspace], table: str, columns: list[str], ref_table: str,
    ref_columns: list[str],
) -> str:  # fmt: skip
    """Add FOREIGN KEY (columns) REFERENCES ref_table (ref_columns)."""
    try:
        return ctx.deps.add_foreign_key(table, columns, ref_table, ref_columns)
    except EditError as e:
        raise ModelRetry(str(e)) from e


@edit_agent.tool
def drop_foreign_key(ctx: RunContext[Workspace], table: str, columns: list[str]) -> str:
    """Remove the foreign keys that start at exactly these columns."""
    try:
        return ctx.deps.drop_foreign_key(table, columns)
    except EditError as e:
        raise ModelRetry(str(e)) from e


@edit_agent.tool
def set_not_null(ctx: RunContext[Workspace], table: str, column: str, required: bool) -> str:
    """Make a column NOT NULL (required true), or let it hold NULL (required false)."""
    try:
        return ctx.deps.set_not_null(table, column, required)
    except EditError as e:
        raise ModelRetry(str(e)) from e


@edit_agent.tool
def add_column(ctx: RunContext[Workspace], table: str, column: str, dtype: Dtype) -> str:
    """Add a column of type int, text, real, date, or bool to a table."""
    try:
        return ctx.deps.add_column(table, column, dtype)
    except EditError as e:
        raise ModelRetry(str(e)) from e


def gateway_model(s: Settings, purpose: str) -> Model:
    """Return the PydanticAI model for the gateway, with requests through the HTTP cache."""
    provider = OpenAIProvider(openai_client=openai_client(s, purpose))
    return OpenAIChatModel(s.model, provider=provider)


def _settings(s: Settings) -> OpenAIChatModelSettings:
    out = OpenAIChatModelSettings(temperature=s.temperature, max_tokens=s.max_tokens)
    if s.seed is not None:
        out["seed"] = s.seed
    if s.reasoning_effort is not None:
        out["openai_reasoning_effort"] = s.reasoning_effort  # type: ignore[typeddict-item]
    return out


def edit_round(
    index: int, schema: Schema, description: str, feedback: str, s: Settings,
    model: Model | None = None,
) -> Round:  # fmt: skip
    """Run the edit agent on a copy of the schema and return the round that it makes.

    Args:
        index: The round number.
        schema: The schema of the previous round. It does not change.
        description: The requirements text.
        feedback: The rendered verifier feedback.
        s: The settings.
        model: The model. None uses the gateway model. Tests pass a FunctionModel.

    Returns:
        The round. The edit log is the response; an agent stop is a note in dropped.
    """
    version, template = load_prompt(s.prompts_dir / "edit.txt")
    prompt = template.format(description=description, ddl=to_ddl(schema), feedback=feedback)
    ws = Workspace(schema.model_copy(deep=True))
    notes: list[str] = []
    tin = tout = 0
    try:
        res = edit_agent.run_sync(
            prompt, deps=ws, model=model or gateway_model(s, "edit"),
            model_settings=_settings(s), usage_limits=UsageLimits(request_limit=s.edit_requests),
        )  # fmt: skip
        tin, tout = res.usage.input_tokens, res.usage.output_tokens
    except AgentRunError as e:  # the edits so far stay; the check judges them
        notes.append(f"edit agent stopped: {type(e).__name__}: {e}")
    return Round(
        index=index, prompt=prompt, prompt_version=version, request={"engine": "edit"},
        response="\n".join(ws.log), schema_out=ws.schema, dropped=notes,
        tokens_in=tin, tokens_out=tout,
    )  # fmt: skip
