"""Typed exceptions for every external call (brief section 2.1)."""


class T2SError(Exception):
    """Base class for all t2s errors."""


class ConfigError(T2SError):
    """The configuration is missing or not valid."""


class DataError(T2SError):
    """A dataset file is missing or has an unexpected form."""


class DDLParseError(T2SError):
    """The DDL text does not parse into a schema."""


class LLMError(T2SError):
    """An LLM call failed after all retries."""


class LLMTimeoutError(LLMError):
    """An LLM call did not finish before the configured timeout."""


class LLMCapacityError(LLMError):
    """The gateway returned 503 insufficient_capacity. Do not retry."""


class LLMResponseError(LLMError):
    """The LLM response does not have the expected form."""


class SolverError(T2SError):
    """The solver returned an unexpected result."""
