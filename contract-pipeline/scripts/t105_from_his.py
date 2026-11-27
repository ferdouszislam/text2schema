"""T105: three ideas from the pipeline of Ferdous Islam, each tried on our contract; tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t105_from_his.py VARIANT
     ... t105_from_his.py report
     Add "test" after VARIANT or "report" for the held-out split (files end in _test).
Each variant makes a new contract for each tuning item (model and settings of final-c5-gepa).
  types     his column types: prompts/contract_gepa_types.txt is the GEPA prompt with the dtype
            rule replaced by his list of SQLite type names (VARCHAR(100), DECIMAL(10, 2), ...).
            Each type is mapped to our five types (t2s.ddl.canonical_type) before the contract
            is checked, so the rest of the pipeline is the same.
  compact   his short output: prompts/contract_compact.txt asks for the same contract in one
            line per table (Order(order_id* int!, note text)) and KEY, REF and FD lines, with
            the GEPA guidelines. The aim is fewer output tokens, so less time per item.
  his_cover his attribute list as a check (not the T72 step "coverage" of T59). His
            extraction call (prompts/fd_extract_teammate.txt,
            cached in T97) lists the attributes of the text. A name that matches no column of
            the stored contract goes back to the model in one revision. A revision that removes
            a column or a foreign key is refused (the guard of t2s.nf_loop).
The variants and their judged pass are those of T72 (frozen rubric judge, McNemar against base).
"report" adds, for base and each variant: data-type accuracy (the RSchema paper metric, exact
names) and output tokens of the contract call per item; and writes
results/summaries/t105_from_his.md.
"""

import json
import re
import sys
import threading
from pathlib import Path

import sqlglot.expressions as exp
import t72_loop as loop
from t30_compile_contract import ITEMS, S
from t57_z3_value import NONE
from t59_coverage import CLIENT

from t2s.align import normalize
from t2s.ddl import canonical_type
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.rschema_metric import rschema_scores
from t2s.extract import code_block, contract_call, parse_json, validate_contract
from t2s.llm import LLMResponse, load_prompt
from t2s.model import Contract
from t2s.nf_loop import shape

TOKENS: dict[str, dict[str, int]] = {}
_LOCK = threading.Lock()
_COL = re.compile(r"^(\w+)(\*?)\s+(\w+)(!?)$")
_TABLE = re.compile(r"^(\w+)\s*\((.*)\)$")
_LINK = re.compile(r"^(KEY|REF|FD)\s+(\w+)\s*\(([^)]*)\)(?:\s*->\s*(\w*)\s*\(([^)]*)\))?$")


def _ask(name: str, iid: str, variant: str) -> str:
    """Return the model's answer to a prompt file, and keep its output tokens."""
    version, template = load_prompt(Path(f"prompts/{name}.txt"))
    r = CLIENT.complete(template.format(description=ITEMS[iid].description), version, "contract")
    with _LOCK:
        TOKENS.setdefault(variant, {})[iid] = r.tokens_out
    return r.content


def _sql_type(t: object) -> str:
    try:
        return canonical_type(exp.DataType.build(str(t), dialect="sqlite"))
    except (ValueError, TypeError, exp.ParseError):  # type: ignore[attr-defined]
        return "text"


def types(iid: str, c: Contract) -> Contract:
    """Return the contract of the GEPA prompt with his column types, mapped to our types."""
    try:
        data = parse_json(_ask("contract_gepa_types", iid, "types"))
        for a in data.get("attributes", []):
            if isinstance(a, dict):
                a["dtype"] = _sql_type(a.get("dtype"))
        new = validate_contract(data)[0]
    except (LLMError, LLMResponseError, ValueError, KeyError, TypeError):
        return c
    return new if new.attributes else c


def _names(text: str) -> list[str]:
    return [x.strip() for x in text.split(",") if x.strip()]


def parse_compact(text: str) -> Contract:
    """Return the contract in an answer in the compact format (prompts/contract_compact.txt).

    A leading "- " or "* " on a line is dropped: the model often writes the lines as a list.
    """
    data: dict[str, list[dict[str, object]]] = {
        "attributes": [], "keys": [], "fds": [], "inclusions": [], "not_nulls": []}  # fmt: skip
    for line in (re.sub(r"^[-*]\s+", "", x.strip()) for x in code_block(text).splitlines()):
        m, t = _LINK.match(line), _TABLE.match(line)
        if m and m[1] == "KEY":
            data["keys"].append({"table": m[2], "attrs": _names(m[3]), "primary": False})
        elif m and m[1] == "REF" and m[4]:
            data["inclusions"].append({"from_table": m[2], "from_attrs": _names(m[3]),
                                       "to_table": m[4], "to_attrs": _names(m[5])})  # fmt: skip
        elif m and m[1] == "FD" and m[5]:
            data["fds"].append({"table": m[2], "lhs": _names(m[3]), "rhs": _names(m[5])})
        elif t:
            cols = [c for c in (_COL.match(x.strip()) for x in t[2].split(",")) if c]
            for c in cols:
                dtype = c[3] if c[3] in ("int", "text", "real", "date", "bool") else "text"
                data["attributes"].append({"table": t[1], "name": c[1], "dtype": dtype})
                if c[4]:
                    data["not_nulls"].append({"table": t[1], "attr": c[1]})
            pk = [c[1] for c in cols if c[2]]
            if pk:
                data["keys"].append({"table": t[1], "attrs": pk, "primary": True})
    return validate_contract(data)[0]


def compact(iid: str, c: Contract) -> Contract:
    """Return the contract of the compact prompt."""
    try:
        new = parse_compact(_ask("contract_compact", iid, "compact"))
    except (LLMError, ValueError):
        return c
    return new if new.attributes else c


def listed(iid: str) -> list[str]:
    """Return the attribute names that his extraction call lists for the item (cached)."""
    version, body = load_prompt(Path("prompts/fd_extract_teammate.txt"))
    spec = json.dumps({"database_specification": ITEMS[iid].description}, ensure_ascii=False)
    try:
        ans = CLIENT.complete(f"{body.strip()}\n\n{spec}", version, "teammate").content
        got = json.loads(code_block(ans)).get("attribute_types", {})
    except (LLMError, ValueError, AttributeError):
        return []
    return [str(x) for x in got] if isinstance(got, dict) else []


def missing(c: Contract, names: list[str]) -> list[str]:
    """Return the names that no column covers: all words of the column are in the name, and
    the other words of the name are words of the column's table."""
    cols = [(set(normalize(a.name).split()), set(normalize(a.table).split())) for a in c.attributes]
    out = []
    for n in names:
        w = set(normalize(n).split())
        if not any(col <= w and w - col <= tab for col, tab in cols):
            out.append(n)
    return out


class _Note:
    """A client view that adds a note to the contract prompt and to its version."""

    def __init__(self, note: str) -> None:
        self.note = note

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        return CLIENT.complete(f"{prompt}\n\n{self.note}", f"{prompt_version}+cov1", purpose)


def coverage(iid: str, c: Contract) -> Contract:
    """Return the contract after one revision for the attributes that it does not cover."""
    gaps = missing(c, listed(iid))
    if not gaps:
        return c
    note = ("Revision. Your earlier answer was the contract below. The requirements also name "
            "these details, and the contract has no column for them: " + ", ".join(gaps) + ". "
            "Add each one to the table that it describes, unless the contract already stores it "
            "under another name. Keep every other column and every reference. Return the "
            "complete contract in the same format.\n\nContract:\n"
            + c.model_dump_json(exclude={"source"}))  # fmt: skip
    try:
        new = contract_call(ITEMS[iid].description, _Note(note), S.prompts_dir, "contract_gepa")
    except LLMError:
        return c
    v = new.value
    if v is None or not shape(c)[0] <= shape(v)[0] or not shape(c)[2] <= shape(v)[2]:
        return c
    return v


for _name, _f in (("types", types), ("compact", compact), ("his_cover", coverage)):
    loop.STEPS[_name] = _f
    loop.VARIANTS[_name] = (_name,)


def base_tokens(iid: str) -> int:
    """Return the output tokens of the stored contract call (the cache; a miss calls again)."""
    try:
        r = contract_call(ITEMS[iid].description, CLIENT, S.prompts_dir, "contract_gepa")
    except LLMError:
        return 0
    return r.response.tokens_out


def report() -> str:
    split = "held-out" if loop.HELD_OUT else "tuning"
    lines = [f"# T105 ideas from the pipeline of Ferdous Islam, on our contract ({split})", "",
             "| variant | judged pass | strict | no_nn | lost / gained vs base | data-type "
             "accuracy | output tokens per item |", "|---|---|---|---|---|---|---|"]  # fmt: skip
    base = json.loads(Path(f"results/summaries/t72_loop_base{loop.TAG}.json").read_text())
    for name in ("base", "types", "compact", "his_cover"):
        out = Path(f"results/summaries/t72_loop_{name}{loop.TAG}.json")
        if not out.exists():
            continue
        made = loop.make(name)
        res = json.loads(out.read_text())
        dt = [rschema_scores(s, ITEMS[i].gold_schema, NONE)["dt_acc"] for i, s in made.items() if s]
        toks = TOKENS.get(name) or {i: base_tokens(i) for i in made}
        lost = sum(base[i]["judged"] > v["judged"] for i, v in res.items())
        won = sum(v["judged"] > base[i]["judged"] for i, v in res.items())
        n = len(res)
        lines.append(f"| {name} | {sum(v['judged'] for v in res.values()) / n:.3f} | "
                     f"{sum(v['strict'] for v in res.values()) / n:.3f} | "
                     f"{sum(v['no_nn'] for v in res.values()) / n:.3f} | {lost} / {won} | "
                     f"{sum(dt) / len(dt):.3f} | "
                     f"{sum(toks.values()) / len(toks):.0f} |")  # fmt: skip
    return "\n".join(
        [
            *lines,
            "",
            "Data-type accuracy: the share of matched columns (exact "
            "names) whose type equals gold's (int, text, real, date, bool).",
            "Output tokens: of the contract call only. For his_cover this is the stored call; "
            "its extraction call and its revision call are not counted.",
            "",
        ]
    )


if __name__ == "__main__":
    if sys.argv[1] == "report":
        text = report()
        Path(f"results/summaries/t105_from_his{loop.TAG}.md").write_text(text)
        print(text)
    else:
        name = sys.argv[1]
        split = "held-out" if loop.HELD_OUT else "tuning"
        text = "\n".join([f"# T105 variant {name}: {loop.RUN}, {split} split", "",
                          *loop.main(name, None)])  # fmt: skip
        Path(f"results/summaries/t72_loop_{name}{loop.TAG}.md").write_text(text + "\n")
        print(text)
