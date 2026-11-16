"""Runtime settings, loaded from one YAML file plus environment variables."""

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import AliasChoices, Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from t2s.errors import ConfigError

ENV_HINT = "ALEPH_API_KEY is not set. Run: source scripts/env.sh"


class Settings(BaseSettings):
    """All runtime settings. YAML values take precedence over defaults."""

    model_config = SettingsConfigDict(extra="forbid", env_prefix="T2S_")

    name: str = "default"
    run_id: str | None = None
    configuration: Literal["C1", "C2", "C3", "C4", "C5"] = "C2"
    feedback_level: Literal["F1", "F1R", "F2", "F3"] = "F3"
    max_rounds: int = 4
    hints: bool = False
    extraction: Literal["single", "staged"] = "single"
    contract_votes: int = 1
    check_ddl: bool = False
    disputes: bool = False
    skip_strong_notnull: bool = False
    c4_plus: bool = False  # C4 only: apply the LLM inclusions and NOT NULLs after synthesis (D9)
    item_limit: int | None = None
    item_ids: list[str] | None = None
    split: Literal["all", "tune", "heldout"] = "all"
    split_size: int = 100
    split_seed: int = 664

    bound_k: int = 3
    solver_timeout_s: float = 10.0

    base_url: str = Field(
        "https://inference.vulcan.alliancecan.ca/v1",
        validation_alias=AliasChoices("base_url", "ALEPH_BASE_URL"),
    )
    api_key: SecretStr | None = Field(
        None, validation_alias=AliasChoices("api_key", "ALEPH_API_KEY")
    )
    model: str = "qwen35-122b"
    temperature: float = 0.0
    vote_temperature: float = 0.7
    seed: int | None = 664
    reasoning_effort: str | None = "none"
    contract_reasoning: str | None = None  # reasoning effort for the contract call only
    contract_structured: bool = False  # server-enforced JSON schema for the contract call
    contract_prompt: str = "contract"  # prompt file name in prompts_dir, without .txt
    contract_retries: int = 0  # new samples when the contract does not parse or is empty (T48)
    inventory_prompt: str | None = None  # table list call; its answer fills {tables} (T49)
    schema_names_from_contract: bool = False  # extract the contract first; schema uses its names
    judge_model: str | None = None  # model that judges counterexamples; None turns the judge off
    judge_reasoning: str | None = "low"
    judge_max: int = 6  # judge calls per check
    engine: Literal["loop", "graph"] = "loop"  # graph: the LangGraph flow in t2s.agents.graph
    revision: Literal["rewrite", "edit"] = "rewrite"  # edit: the edit agent changes the schema
    edit_requests: int = 12  # model requests per edit round
    max_tokens: int = 8192
    llm_timeout_s: float = 300.0
    max_retries: int = 8
    backoff_base_s: float = 2.0
    cold_start_max_wait_s: float = 900.0
    cost_per_1k_tokens: float = 0.0
    embed_model: str = "bge-m3"
    align_lcs_threshold: float = 0.75
    align_embed_threshold: float = 0.75

    data_dir: Path = Path("data")
    results_dir: Path = Path("results")
    cache_dir: Path = Path("cache/llm")
    fixtures_dir: Path = Path("tests/fixtures")
    prompts_dir: Path = Path("prompts")

    workers: int = 8
    summary_every: int = 10
    fail_stop_window: int = 20
    fail_stop_rate: float = 0.2

    def require_api_key(self) -> str:
        """Return the API key value.

        Returns:
            The key as plain text, for the HTTP client only.

        Raises:
            ConfigError: The key is not set.
        """
        if self.api_key is None or not self.api_key.get_secret_value():
            raise ConfigError(ENV_HINT)
        return self.api_key.get_secret_value()

    def public_dump(self) -> dict[str, Any]:
        """Return the settings as JSON-safe data without the API key."""
        return self.model_dump(mode="json", exclude={"api_key"})


def load_settings(path: Path | None = None, **overrides: Any) -> Settings:
    """Load settings from a YAML file, then apply overrides.

    Args:
        path: The YAML file. None means defaults only.
        **overrides: Values that replace the YAML values.

    Returns:
        The settings.

    Raises:
        ConfigError: The file is missing or a value is not valid.
    """
    values: dict[str, Any] = {}
    if path is not None:
        try:
            values = yaml.safe_load(path.read_text()) or {}
        except (OSError, yaml.YAMLError) as e:
            raise ConfigError(f"cannot read config {path}: {e}") from e
    values.update(overrides)
    try:
        return Settings(**values)
    except ValidationError as e:
        raise ConfigError(f"config {path} is not valid: {e}") from e
