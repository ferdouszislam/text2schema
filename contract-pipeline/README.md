# text2schema

Formal verification guided text-to-schema generation. An LLM writes a relational schema from a
natural-language description. Z3 checks the schema against a contract in two directions (too weak,
too strong) and returns a counterexample instance. The instance is the refinement feedback.

CMPUT 664, University of Alberta, Fall 2026. Ferdous Zeaul Islam, Tanzim Hossain Romel.

## Run

```bash
uv sync
source scripts/env.sh          # exports ALEPH_API_KEY from the macOS Keychain
uv run pytest
uv run t2s prepare             # download and process RSchema
uv run t2s run --config configs/c2.yaml
uv run t2s report results/<run>.json
uv run t2s dashboard           # Streamlit on results/runs.db
uv run t2s studio              # pipeline studio: steps of C5, your own text, grading
```
