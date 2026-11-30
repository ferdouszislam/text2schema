"""Build the direct SQL request and record the model's reply."""

from pathlib import Path
import re
from sqlite3 import complete_statement

from pipeline.llm import LLMResponse


DEFAULT_PROMPT_PATH = Path(__file__).with_name("prompts") / "generate_create_queries_prompt.txt"
_SQL_FENCE = re.compile(r"```(?:sql|sqlite)?[^\S\r\n]*\r?\n(.*?)\r?\n```", re.IGNORECASE | re.DOTALL)
_SQL_TRIVIA = r"(?:\s|--[^\r\n]*(?:\r\n?|\n|$)|/\*.*?\*/)*"
_CREATE_TABLE = re.compile(rf"{_SQL_TRIVIA}CREATE\b{_SQL_TRIVIA}TABLE\b", re.IGNORECASE | re.DOTALL)
_COMMENTS_ONLY = re.compile(_SQL_TRIVIA, re.DOTALL)


def load_prompt(prompt: str | None = None) -> str:
    """Load the default instructions or use supplied prompt text."""
    if prompt is None:
        prompt = DEFAULT_PROMPT_PATH.read_text(encoding="utf-8")
    if not prompt.strip():
        raise ValueError("The base pipeline prompt must contain instructions.")
    return prompt.strip()


def build_request(specification: str, prompt: str) -> list[dict[str, str]]:
    """Send the instructions and original specification in one user message."""
    return [{"role": "user", "content": f"{prompt}\n\nDatabase specification\n{specification}"}]


def _sql_statements(text: str) -> list[str]:
    sql = text.strip()
    if match := _SQL_FENCE.fullmatch(sql):
        sql = match[1].strip()

    statements = []
    start = 0
    for delimiter in re.finditer(";", sql):
        end = delimiter.end()
        statement = sql[start:end].strip()
        # SQLite's delimiter check respects quoted semicolons and comments.
        # It does not parse or execute the statement.
        if "\0" not in statement and complete_statement(statement):
            statements.append(statement)
            start = end
    remainder = sql[start:].strip()
    if not _COMMENTS_ONLY.fullmatch(remainder):
        statements.append(remainder)
    return statements


def response_fields(response: str | LLMResponse | RuntimeError) -> dict:
    """Keep the original reply and package its SQL for the CSV."""
    if isinstance(response, RuntimeError):
        return {"status": "error", "feedback": str(response)}
    if isinstance(response, str):
        response = LLMResponse(response)
    if not isinstance(response, LLMResponse):
        return {"status": "error", "feedback": "The model did not return an assistant text response."}

    fields = {
        "model_response": response.text,
        "input_tokens": response.input_tokens,
        "output_tokens": response.output_tokens,
        "total_tokens": response.total_tokens,
    }
    statements = _sql_statements(response.text)
    if not statements or any(not _CREATE_TABLE.match(statement) for statement in statements):
        return {**fields, "status": "error", "feedback": "Expected only SQLite CREATE TABLE statements."}
    return {**fields, "status": "generated", "create_queries": statements}
