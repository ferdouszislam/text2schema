"""Read and select database specification records from JSONL."""

from collections.abc import Iterable, Iterator
import json
from pathlib import Path


def _parse_record(line):
    record = json.loads(line)
    if not isinstance(record, dict):
        raise ValueError("Expected a JSON object.")
    return record


def _read_specification(record, specification_field):
    specification = record.get(specification_field)
    if not isinstance(specification, str) or not specification.strip():
        raise ValueError(f"Field {specification_field!r} must contain a nonempty specification string.")
    return specification


def _nonblank_records(source: Iterable[str]) -> Iterator[tuple[int, str]]:
    for line_number, line in enumerate(source, start=1):
        if line.strip():
            yield line_number, line


def count_input_records(input_jsonl: str | Path) -> int:
    """Count the nonblank input records, including malformed records."""
    with Path(input_jsonl).open(encoding="utf-8-sig") as source:
        return sum(1 for _ in _nonblank_records(source))


def validate_record_range(start_index: int | None, end_index: int | None) -> tuple[int, int] | None:
    """Validate and return paired inclusive nonblank input indexes."""
    if start_index is None and end_index is None:
        return None
    if start_index is None or end_index is None:
        raise ValueError("Provide --start-index and --end-index together.")
    if type(start_index) is not int or type(end_index) is not int or min(start_index, end_index) < 1:
        raise ValueError("--start-index and --end-index must be positive integers.")
    if start_index > end_index:
        raise ValueError("--start-index must be less than or equal to --end-index.")
    return start_index, end_index


def _select_record_range(
    records: Iterable[tuple[int, str]], start_index: int, end_index: int,
) -> list[tuple[int, str]]:
    selected = []
    index = 0
    for index, record in enumerate(records, start=1):
        if index < start_index:
            continue
        selected.append(record)
        if index == end_index:
            return selected
    raise ValueError(f"--end-index {end_index} exceeds the number of nonblank input records ({index}).")


def _records_with_word_counts(
    records: Iterable[tuple[int, str]], specification_field: str,
) -> Iterator[tuple[int, int, str]]:
    for line_number, line in records:
        try:
            specification = _read_specification(_parse_record(line), specification_field)
        except ValueError:
            continue
        yield len(specification.split()), line_number, line


def _select_records_by_word_count(
    records: Iterable[tuple[int, str]], specification_field: str, *, longest_only: bool,
) -> list[tuple[int, str]]:
    candidates = _records_with_word_counts(records, specification_field)
    ranked = [] if longest_only else sorted(candidates)
    longest = max(candidates if longest_only else ranked, key=lambda record: record[0], default=None)
    if longest is None:
        raise ValueError(f"Input JSONL contains no nonempty specifications in field {specification_field!r}.")

    selected = [longest]
    if len(ranked) > 1:
        ranked.remove(longest)
        selected.append(ranked.pop(0))
        if ranked:
            selected.append(ranked[len(ranked) // 2])
    return [(line_number, line) for _, line_number, line in selected]


def _read_record(line, line_number, specification_field, id_field, *, logger=None):
    spec_id = f"line-{line_number}"
    try:
        record = _parse_record(line)
        record_id = record.get(id_field)
        if (isinstance(record_id, str) and record_id.strip()) or type(record_id) is int:
            spec_id = str(record_id)
        return spec_id, _read_specification(record, specification_field), None
    except ValueError as error:
        if logger is not None:
            logger.info("Input error on line %d: %s", line_number, error)
        return spec_id, None, {"stage": "input", "status": "error", "feedback": str(error)}
