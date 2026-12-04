"""Door to the third-party normal-form verifier (third_party/ferdous_text2schema).

The verifier is the work of Ferdous Islam (MIT licence). Its files are copied with no change;
this module is the only place that imports them. verify_schema checks 2NF, 3NF, lossless join
and dependency preservation of relations under FDs, with Z3, for tables of any size.
The verifier reads relations as text, one per line: Relation(<u>Key_Col</u>, Other_Col).
One name in two relations is one attribute. FDs are lines "[A, B] -> [C]".
Each call gets a new default Z3 context, so the report depends only on its input.
"""

import json
import re
import sys
from pathlib import Path
from typing import Any

import z3

_ROOT = Path(__file__).resolve().parents[2] / "third_party" / "ferdous_text2schema"
_FENCE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)
Pairs = list[tuple[list[str], list[str]]]


def _verifier() -> Any:
    """Return the third-party verify module (imported on first use)."""
    if str(_ROOT) not in sys.path:
        sys.path.insert(0, str(_ROOT))
    from verifier import verify  # type: ignore[import-not-found]

    return verify


def verify_schema(relations: str, fds: list[str]) -> dict[str, Any]:
    """Return the verifier's report: verified, checks (per rule: passed, violations), feedback.

    Raises:
        ValueError: The relations or the FDs are not in the verifier's format.
        RuntimeError: Z3 gave no answer.
    """
    # The verifier uses the default Z3 context. Its state stays between calls, and the example
    # rows in the feedback then depend on the calls before (T100: 12 of 20 feedback texts
    # changed). A new default context for each call makes the report a function of its input.
    z3.z3._main_ctx = None
    report: dict[str, Any] = _verifier().verify_schema(relations, fds)
    return report


def extracted_fds(answer: str) -> Pairs:
    """Return the FDs in an answer to prompts/fd_extract_teammate.txt, as (left, right) names.

    The answer is one JSON object with the fields attribute_types and functional_dependencies.
    An answer that is not such an object, or an FD on a name that attribute_types does not
    have, gives no FD at all (as in the pipeline that the prompt comes from). An FD with an
    empty right side is left out.
    """
    text = answer.strip()
    m = _FENCE.fullmatch(text)
    try:
        data = json.loads(m[1] if m else text)
        if not isinstance(data, dict) or data.keys() != {"attribute_types",
                                                         "functional_dependencies"}:  # fmt: skip
            return []
        types, deps = data["attribute_types"], data["functional_dependencies"]
        if not isinstance(types, dict) or not types or not isinstance(deps, list):
            return []
        parsed = _verifier().parse_functional_dependencies(deps, set(types), omit_empty_rhs=True)
    except ValueError:
        return []
    pairs = [re.findall(r"\[([^\]]*)\]", d.source) for d in parsed]
    return [([x.strip() for x in a.split(",") if x.strip()],
             [x.strip() for x in b.split(",") if x.strip()]) for a, b in pairs]  # fmt: skip
