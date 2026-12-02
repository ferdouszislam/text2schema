"""RSchema loader (brief section 4.1). Source: github.com/hnuGraph/LLM4DBdesign."""

import json
import re
import urllib.request
from pathlib import Path
from urllib.error import URLError

from pydantic import BaseModel

from t2s import log
from t2s.ddl import parse_ddl_lenient
from t2s.errors import DataError, DDLParseError
from t2s.model import Schema

SOURCE_SHA = "5eda099db3d9b768e5b532b5abc9f8fe117be85f"  # pragma: allowlist secret
SOURCE_URL = (
    "https://raw.githubusercontent.com/hnuGraph/LLM4DBdesign/"
    f"{SOURCE_SHA}/datasets/RSchema/annotation_ddl.jsonl"
)
RAW_NAME = "annotation_ddl.jsonl"
EXPECTED_COUNT = 381
# Characters inside identifiers that SQL does not accept unquoted, for example Sign-in, patient's.
_BAD_IDENT = re.compile(r"(?<=\w)['\-/](?=\w)")
_log = log.get("rschema")


class Item(BaseModel):
    """One RSchema item: a description and its gold schema."""

    item_id: str
    description: str
    gold_ddl: str
    gold_schema: Schema
    issues: list[str] = []


def download(raw_dir: Path) -> Path:
    """Download the pinned RSchema DDL file when it is not on disk.

    Args:
        raw_dir: The directory for the raw file.

    Returns:
        The path of the raw file.

    Raises:
        DataError: The download fails.
    """
    path = raw_dir / RAW_NAME
    if path.exists():
        return path
    raw_dir.mkdir(parents=True, exist_ok=True)
    try:
        urllib.request.urlretrieve(SOURCE_URL, path)
    except URLError as e:
        raise DataError(f"cannot download RSchema: {e}") from e
    _log.info("rschema_downloaded", path=str(path), sha=SOURCE_SHA)
    return path


def parse_item(raw: dict[str, object]) -> Item:
    """Convert one raw record to an Item. Repair identifiers and drop broken constraints.

    Args:
        raw: One JSON record with id, question, and answer.

    Returns:
        The item. Each repair is one line in issues.

    Raises:
        DataError: The record has missing fields or its DDL does not parse.
    """
    try:
        item_id, question, ddl = str(raw["id"]), str(raw["question"]), str(raw["answer"])
    except KeyError as e:
        raise DataError(f"RSchema record has no field {e}") from e
    issues = [f"renamed identifier {m.group(0)!r}" for m in re.finditer(r"\w+['\-/][\w'\-/]*", ddl)]
    fixed = _BAD_IDENT.sub("_", ddl)
    try:
        schema, dropped = parse_ddl_lenient(fixed)
    except DDLParseError as e:
        raise DataError(f"item {item_id}: {e}") from e
    return Item(
        item_id=item_id,
        description=question,
        gold_ddl=fixed,
        gold_schema=schema,
        issues=sorted(set(issues)) + dropped,
    )


def load(path: Path) -> list[Item]:
    """Load all items from a raw RSchema JSONL file.

    Args:
        path: The raw annotation_ddl.jsonl file.

    Returns:
        The items in file order.

    Raises:
        DataError: The file cannot be read or an item does not parse.
    """
    try:
        lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    except OSError as e:
        raise DataError(f"cannot read {path}: {e}") from e
    try:
        records = [json.loads(ln) for ln in lines]
    except json.JSONDecodeError as e:
        raise DataError(f"{path} is not JSON lines: {e}") from e
    return [parse_item(r) for r in records]


def save(items: list[Item], path: Path) -> None:
    """Write items as JSON lines.

    Args:
        items: The items.
        path: The output file.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(i.model_dump_json() + "\n" for i in items), encoding="utf-8")


def read_processed(path: Path) -> list[Item]:
    """Read items that save wrote.

    Args:
        path: The processed JSONL file.

    Returns:
        The items.

    Raises:
        DataError: The file is missing. Run t2s prepare first.
    """
    if not path.exists():
        raise DataError(f"{path} does not exist. Run: uv run t2s prepare")
    return [Item.model_validate_json(ln) for ln in path.read_text().splitlines() if ln.strip()]
