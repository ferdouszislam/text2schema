"""Data model for contracts, schemas, checks, and runs (brief section 3)."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, model_validator

Dtype = Literal["int", "text", "real", "date", "bool"]
Source = Literal["gold", "llm", "manual"]
Direction = Literal["too_weak", "too_strong"]


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Attribute(_Base):
    table: str
    name: str
    dtype: Dtype

    @property
    def qname(self) -> str:
        """Return the qualified name table.attribute."""
        return f"{self.table}.{self.name}"


class Key(_Base):
    table: str
    attrs: list[str]
    primary: bool


class FD(_Base):
    table: str
    lhs: list[str]
    rhs: list[str]


class Inclusion(_Base):
    from_table: str
    from_attrs: list[str]
    to_table: str
    to_attrs: list[str]

    @model_validator(mode="after")
    def _same_length(self) -> Inclusion:
        if len(self.from_attrs) != len(self.to_attrs):
            raise ValueError("from_attrs and to_attrs must have the same length")
        return self


class NotNull(_Base):
    table: str
    attr: str


Constraint = Key | FD | Inclusion | NotNull


def constraint_refs(c: Constraint) -> list[str]:
    """Return the qualified attribute names that a constraint mentions.

    Args:
        c: The constraint.

    Returns:
        The names in the form table.attribute.
    """
    match c:
        case Key():
            return [f"{c.table}.{a}" for a in c.attrs]
        case FD():
            return [f"{c.table}.{a}" for a in c.lhs + c.rhs]
        case Inclusion():
            return [f"{c.from_table}.{a}" for a in c.from_attrs] + [
                f"{c.to_table}.{a}" for a in c.to_attrs
            ]
        case NotNull():
            return [f"{c.table}.{c.attr}"]


class Contract(_Base):
    attributes: list[Attribute]
    keys: list[Key] = []
    fds: list[FD] = []
    inclusions: list[Inclusion] = []
    not_nulls: list[NotNull] = []
    source: Source

    @model_validator(mode="after")
    def _refs_exist(self) -> Contract:
        known = {a.qname for a in self.attributes}
        for c in self.constraints():
            unknown = [r for r in constraint_refs(c) if r not in known]
            if unknown:
                raise ValueError(f"constraint names unknown attributes: {unknown}")
        return self

    def constraints(self) -> list[Constraint]:
        """Return all constraints in a fixed order: keys, FDs, inclusions, not-nulls."""
        return [*self.keys, *self.fds, *self.inclusions, *self.not_nulls]


class Table(_Base):
    name: str
    attributes: list[Attribute]
    keys: list[Key] = []
    inclusions: list[Inclusion] = []
    not_nulls: list[NotNull] = []


class Schema(_Base):
    tables: list[Table]

    def attributes(self) -> list[Attribute]:
        """Return the attributes of all tables in table order."""
        return [a for t in self.tables for a in t.attributes]

    def as_contract(self, source: Source = "llm") -> Contract:
        """Convert the schema to the contract that its DDL states.

        Args:
            source: The provenance of the schema.

        Returns:
            A contract with the keys, inclusions, and not-nulls of every table.

        Raises:
            ValidationError: A constraint names an attribute that no table has.
        """
        return Contract(
            attributes=self.attributes(),
            keys=[k for t in self.tables for k in t.keys],
            inclusions=[i for t in self.tables for i in t.inclusions],
            not_nulls=[n for t in self.tables for n in t.not_nulls],
            source=source,
        )


class Alignment(_Base):
    pairs: list[tuple[str, str]]
    extra: list[str]
    missing: list[str]


class Instance(_Base):
    rows: dict[str, list[dict[str, int]]]


class Violation(_Base):
    direction: Direction
    constraint: Constraint
    instance: Instance


class CheckResult(_Base):
    violations: list[Violation]
    solver_time_s: float
    bound_k: int
    timeouts: int = 0

    @property
    def passed(self) -> bool:
        """Return True when the check found no violation and no query timed out."""
        return not self.violations and self.timeouts == 0


class Round(_Base):
    index: int
    prompt: str
    prompt_version: str
    request: dict[str, Any]
    response: str
    schema_out: Schema | None = None
    check: CheckResult | None = None
    feedback: str | None = None
    error: str | None = None
    dropped: list[str] = []
    tokens_in: int = 0
    tokens_out: int = 0


class ItemRecord(_Base):
    item_id: str
    rounds: list[Round]
    extraction: Round | None = None
    contract: Contract | None = None
    final_schema: Schema | None = None
    final_check: CheckResult | None = None
    status: Literal["pass", "fail", "error", "done"] = "fail"
    duration_s: float = 0.0
    error: str | None = None


class RunRecord(_Base):
    run_id: str
    config: dict[str, Any]
    git_hash: str
    tag: str | None = None
    items: list[ItemRecord]
    metrics: dict[str, Any]
