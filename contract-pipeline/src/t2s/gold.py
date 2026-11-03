"""Gold contract from gold DDL, plus hand-annotated FDs (brief section 4.3)."""

from pathlib import Path

import yaml
from pydantic import ValidationError

from t2s.errors import DataError
from t2s.model import FD, Contract, Schema


def gold_contract(schema: Schema) -> Contract:
    """Build the gold contract that a gold schema states.

    Keys come from PRIMARY KEY and UNIQUE. Inclusions come from FOREIGN KEY. Not-nulls come
    from NOT NULL. The contract has no FDs.

    Args:
        schema: The gold schema.

    Returns:
        The contract with source gold.
    """
    return schema.as_contract(source="gold")


def merge_manual_fds(contract: Contract, path: Path) -> Contract:
    """Add hand-annotated FDs from a YAML file to a contract.

    The file holds a list of entries with the fields table, lhs, and rhs.

    Args:
        contract: The contract.
        path: The YAML file.

    Returns:
        A new contract with the FDs added. Duplicate FDs are not added again.

    Raises:
        DataError: The file cannot be read, or an FD names an unknown attribute.
    """
    try:
        entries = yaml.safe_load(path.read_text()) or []
        fds = [FD.model_validate(e) for e in entries]
    except (OSError, yaml.YAMLError, ValidationError) as e:
        raise DataError(f"cannot read FDs from {path}: {e}") from e
    new: list[FD] = []
    for f in fds:
        if f not in contract.fds and f not in new:
            new.append(f)
    try:
        return Contract.model_validate({**contract.model_dump(), "fds": [*contract.fds, *new]})
    except ValidationError as e:
        raise DataError(f"FD in {path} names an unknown attribute: {e}") from e
