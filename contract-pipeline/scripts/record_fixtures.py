"""Record real LLM responses for the three-item fixture into tests/fixtures/llm_cache.

Run: source scripts/env.sh && uv run python scripts/record_fixtures.py
"""

from pathlib import Path

from t2s.config import load_settings
from t2s.data import rschema
from t2s.extract import contract_call, schema_call
from t2s.llm import LLMClient


def main() -> None:
    """Call the LLM for each fixture item and print a parse summary."""
    s = load_settings(cache_dir=Path("tests/fixtures/llm_cache"))
    client = LLMClient(s)
    for item in rschema.load(Path("tests/fixtures/rschema_3.jsonl")):
        sch = schema_call(item.description, client)
        con = contract_call(item.description, client)
        print(
            item.item_id,
            "schema:",
            sch.error or "ok",
            "contract:",
            con.error or "ok",
            "tokens:",
            sch.response.tokens_out,
            con.response.tokens_out,
        )


if __name__ == "__main__":
    main()
