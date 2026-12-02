"""T104: latency, tokens and quality of three pipelines on the cleaned dataset, one open model.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t104_latency.py run [N]
     ... t104_latency.py report
Dataset: the 375 cleaned items of Ferdous Islam (the repository root, .., read only).
Model: qwen38-27b on the Aleph gateway (the open model of his runs; he served it with Ollama
on Fir, so his times are not comparable with these). Temperature 0, no reasoning.
Every call is a real call: the run has its own cache folder (cache/t104), which is empty at
the start. Items run one at a time, and the three pipelines run one after the other on each
item, so they see the same load on the gateway.
  ours      the contract call (prompts/contract_gepa.txt), compile, the Z3 two-sided check
  ours+nf   ours, then the FD extraction call and the normal-form loop of t2s.nf_loop (the
            contract call is not made again; its time and tokens are counted again)
  his       the pipeline of Ferdous Islam as written (extraction, up to 3 schema proposals,
            his Z3 verifier, his SQL writer), with our model client
For each model call the record has the wall time (with waits and retries), the time of the
call that gave the answer, the tokens in and out, and the retries. Local steps (compile, Z3,
his verifier) have their wall time. Records go to results/summaries/t104_latency.jsonl, one
line per item and pipeline; a run that stops continues from that file. N limits the run to
the first N items. T104_SHARE=n and T104_PART=k make one of n parallel jobs take every n-th
item from item k (of all items, so the split does not depend on when a job starts), skips the
items that any file has, and writes its own file (..._partK.jsonl); the report reads them all.
Another setup: the environment variables T104_MODEL and T104_TAG name the model and a suffix
for the files. scripts/fir_latency.slurm runs the same code on one Fir GPU node against a local
Ollama server (T104_TAG=_fir, model qwen3.8:27b-q8_0, the build of his runs); the endpoint
comes from ALEPH_BASE_URL. One call warms the model before the first item and is not recorded.
"report" reads the records and writes results/summaries/t104_latency.md: per pipeline the
items with a schema, calls, tokens and time per item (mean, median, 90th percentile), the
share of the time in model calls, and strict, no_nn, PK and FK accuracy against gold (Z3 and
the matcher; no model).
"""

import json
import os
import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from t30_compile_contract import ITEMS, S
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.ddl import to_ddl
from t2s.errors import LLMError
from t2s.extract import contract_call
from t2s.llm import LLMClient, LLMResponse, load_prompt
from t2s.model import Contract, Schema
from t2s.nf_loop import History, normalize, note
from t2s.nfverify import extracted_fds
from t2s.verify.check import check

MODEL = os.environ.get("T104_MODEL", "qwen38-27b")
TAG = os.environ.get("T104_TAG", "")  # "" is the run from a PC through the Aleph gateway
OUT = Path(f"results/summaries/t104_latency{TAG}.jsonl")
PIPES = os.environ.get("T104_PIPES", "ours,his").split(",")  # T109: "ours" skips his pipeline
CLIENT = LLMClient(load_settings(model=MODEL, cache_dir=Path(f"cache/t104{TAG}")))
REPO = Path("..").resolve()  # the repository root (his code); read only
CLEAN = REPO / "dataset/RSchema/preprocessing/results/cleaned.jsonl"
Stage = dict[str, Any]
SETUPS = {"": "client on a PC, model on the Aleph gateway",
          "_fir": "client and model on one Fir node (Ollama, one H100)",
          "_vulcan": "client and model on one Vulcan node (Ollama, one L40S)"}  # fmt: skip


class Timed:
    """A client view that records one stage for each model call."""

    def __init__(self, stages: list[Stage], name: str, suffix: str = "", tail: str = "") -> None:
        self.stages, self.name, self.suffix, self.tail = stages, name, suffix, tail

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        t0 = time.perf_counter()
        try:
            r = CLIENT.complete(prompt + self.tail, prompt_version + self.suffix, purpose)
        except LLMError as e:
            self.stages.append({"stage": self.name, "kind": "llm", "error": type(e).__name__,
                                "wall_s": time.perf_counter() - t0})  # fmt: skip
            raise
        self.stages.append({"stage": self.name, "kind": "llm", "wall_s": time.perf_counter() - t0,
                            "call_s": r.latency_s, "tokens_in": r.tokens_in,
                            "tokens_out": r.tokens_out, "retries": r.retries,
                            "cached": r.cached})  # fmt: skip
        return r


def local(stages: list[Stage], name: str, f: Callable[[], Any]) -> Any:
    """Run a local step and record its wall time."""
    t0 = time.perf_counter()
    out = f()
    stages.append({"stage": name, "kind": "local", "wall_s": time.perf_counter() - t0})
    return out


def ours(text: str) -> tuple[list[Stage], Contract | None]:
    """Run the contract call, the compiler and the Z3 check; return the stages and the contract."""
    stages: list[Stage] = []
    try:
        c = contract_call(text, Timed(stages, "contract"), S.prompts_dir, "contract_gepa").value
    except LLMError:
        return stages, None
    if c is None or not c.attributes:
        return stages, None
    s = local(stages, "compile", lambda: compile_contract(c))
    local(stages, "z3 check", lambda: check(s, c, S.bound_k, S.solver_timeout_s))
    return stages, c


def ours_nf(text: str, base: list[Stage], c: Contract) -> tuple[list[Stage], Contract, str]:
    """Add the FD extraction and the normal-form loop to the stages of ours.

    The last stage, "proposals" (kind "data"), keeps each contract that the loop saw (None for
    a revision with no contract) and the extracted FDs, so that T109 can write his CSV format
    without a replay.
    """
    stages = [dict(x) for x in base]
    props: list[Contract | None] = [c]
    version, body = load_prompt(Path("prompts/fd_extract_teammate.txt"))
    spec = json.dumps({"database_specification": text}, ensure_ascii=False)
    try:
        view = Timed(stages, "fd extraction")
        ans = view.complete(f"{body.strip()}\n\n{spec}", version, "teammate").content
        extracted = extracted_fds(ans)
    except LLMError:
        extracted = []

    def revise(history: History, deps: list[str]) -> Contract | None:
        view = Timed(stages, "revision", f"+nf2rev{len(history)}", f"\n\n{note(history, deps)}")
        try:
            new = contract_call(text, view, S.prompts_dir, "contract_gepa").value
        except LLMError:
            props.append(None)
            return None
        got = new if new and new.attributes else None
        props.append(got)
        return got

    t0, before = time.perf_counter(), sum(x["wall_s"] for x in stages)
    final, _, stop = normalize(c, extracted, revise)
    spent = sum(x["wall_s"] for x in stages) - before
    stages.append({"stage": "nf verifier", "kind": "local",
                   "wall_s": time.perf_counter() - t0 - spent})  # fmt: skip
    if final != c:
        s = local(stages, "compile", lambda: compile_contract(final))
        local(stages, "z3 check", lambda: check(s, final, S.bound_k, S.solver_timeout_s))
    dumped = [p.model_dump(mode="json") if p else None for p in props]
    stages.append({"stage": "proposals", "kind": "data", "wall_s": 0.0, "extracted": extracted,
                   "contracts": dumped})  # fmt: skip
    return stages, final, stop


def his(text: str) -> tuple[list[Stage], list[str], str]:
    """Run his pipeline; return the stages, the CREATE statements and the status."""
    sys.dont_write_bytecode = True
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from pipeline.llm import LLMResponse as Theirs  # type: ignore[import-not-found]
    from pipeline.run import run_pipeline  # type: ignore[import-not-found]

    stages: list[Stage] = []
    events: list[dict[str, Any]] = []

    def ask(messages: list[dict[str, str]]) -> Any:
        prompt = "\n\n".join(m["content"] for m in messages)
        r = Timed(stages, "his call").complete(prompt, "t104-his", "teammate")
        return Theirs(r.content, r.tokens_in, r.tokens_out, r.tokens_in + r.tokens_out)

    try:
        r = run_pipeline(text, ask, on_event=events.append)
    except Exception as e:  # noqa: BLE001 (his extraction and model errors: no schema)
        return stages, [], f"error: {type(e).__name__}"
    for name, key in (("his verifier", "verification_seconds"),
                      ("his sql writer", "ddl_generation_seconds"),
                      ("his schema parse", "schema_validation_seconds")):  # fmt: skip
        stages.append({"stage": name, "kind": "local",
                       "wall_s": sum(e.get(key) or 0.0 for e in events)})  # fmt: skip
    return stages, r.get("create_queries") or [], r["status"]


def record(iid: str, pipeline: str, stages: list[Stage], status: str, ddl: str) -> Stage:
    return {"unit": f"{iid}#item", "pipeline": pipeline, "status": status, "stages": stages,
            "ddl": ddl}  # fmt: skip


def files() -> list[Path]:
    """Return the records file and the files of parallel parts that exist."""
    return [f for f in [OUT, *sorted(OUT.parent.glob(f"{OUT.stem}_part*.jsonl"))] if f.exists()]


def run(limit: int | None) -> None:
    ids = [json.loads(x)["id"] for x in CLEAN.read_text(encoding="utf-8").splitlines() if x]
    done = {json.loads(x)["unit"] for f in files() for x in f.read_text().splitlines()}
    out = OUT
    share = int(os.environ.get("T104_SHARE", "0"))  # parallel jobs: job k of n takes ids[k::n]
    if share:
        k = int(os.environ["T104_PART"])
        ids = ids[:limit][k::share]  # a fixed split: a part that starts late takes the same items
        limit, out = None, OUT.with_name(f"{OUT.stem}_part{k}.jsonl")
    CLIENT.complete("Answer with the word ready.", f"t104-warm-{time.time()}", "teammate")
    for iid in tqdm([i for i in ids[:limit] if f"{i}#item" not in done], desc="items"):
        text, rows = ITEMS[iid].description, []
        a, c = ours(text)
        rows.append(record(iid, "ours", a, "schema" if c else "no schema",
                           to_ddl(compile_contract(c), native=True) if c else ""))  # fmt: skip
        if c:
            b, final, stop = ours_nf(text, a, c)
            rows.append(record(iid, "ours+nf", b, stop,
                               to_ddl(compile_contract(final), native=True)))  # fmt: skip
        else:
            rows.append(record(iid, "ours+nf", a, "no schema", ""))
        if "his" in PIPES:
            h, queries, status = his(text)
            rows.append(record(iid, "his", h, status, ";\n\n".join(queries)))
        with out.open("a") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)


def pct(xs: list[float], q: float) -> float:
    return sorted(xs)[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")


def quality(rows: list[Stage]) -> list[float]:
    """Return mean strict, no_nn, PK accuracy and FK accuracy over all rows (no schema: 0)."""
    from t57_z3_value import scores
    from t96_teammate import schema

    got = []
    for r in tqdm(rows, desc=f"score {rows[0]['pipeline']}"):
        s: Schema | None = schema(r["ddl"].split(";\n\n")) if r["ddl"] else None
        got.append(scores(s.model_dump() if s else None, r["unit"].split("#")[0]))
    return [statistics.mean(x[k] for x in got) for k in range(4)]


def report() -> list[str]:
    rows = [json.loads(x) for f in files() for x in f.read_text().splitlines()]
    where = SETUPS.get(TAG, TAG)
    lines = [f"# T104 latency, tokens and quality: {MODEL}, {where}, cleaned dataset",
             "", "Items run one at a time; every model call is a real call (no cache). Times "
             "are wall-clock seconds per item.", "",
             "| pipeline | items | with a schema | model calls per item | tokens in per item | "
             "tokens out per item | time mean | time median | time 90th pct | share of time in "
             "model calls |", "|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    qual = ["", "| pipeline | strict | no_nn | PK accuracy | FK accuracy | status counts |",
            "|---|---|---|---|---|---|"]  # fmt: skip
    stage_lines = ["", "| pipeline | stage | uses per item | seconds per use (mean) | seconds per "
                   "item (mean) |", "|---|---|---|---|---|"]  # fmt: skip
    for p in ("ours", "ours+nf", "his"):
        mine = [r for r in rows if r["pipeline"] == p]
        n = len(mine)
        llm = [[s for s in r["stages"] if s["kind"] == "llm"] for r in mine]
        total = [sum(s["wall_s"] for s in r["stages"]) for r in mine]
        share = sum(sum(s["wall_s"] for s in ss) for ss in llm) / sum(total)
        lines.append(
            f"| {p} | {n} | {sum(bool(r['ddl']) for r in mine)} | "
            f"{sum(len(ss) for ss in llm) / n:.2f} | "
            f"{sum(s.get('tokens_in', 0) for ss in llm for s in ss) / n:.0f} | "
            f"{sum(s.get('tokens_out', 0) for ss in llm for s in ss) / n:.0f} | "
            f"{statistics.mean(total):.1f} | {statistics.median(total):.1f} | "
            f"{pct(total, 0.9):.1f} | {share:.3f} |")  # fmt: skip
        for name in dict.fromkeys(s["stage"] for r in mine for s in r["stages"]):
            ws = [s["wall_s"] for r in mine for s in r["stages"] if s["stage"] == name]
            stage_lines.append(f"| {p} | {name} | {len(ws) / n:.2f} | {statistics.mean(ws):.2f} | "
                               f"{sum(ws) / n:.2f} |")  # fmt: skip
        status: dict[str, int] = {}
        for r in mine:
            status[r["status"]] = status.get(r["status"], 0) + 1
        q = quality(mine)
        qual.append(f"| {p} | {q[0]:.3f} | {q[1]:.3f} | {q[2]:.3f} | {q[3]:.3f} | {status} |")
    retries = sum(s.get("retries", 0) for r in rows for s in r["stages"])
    errors = sum("error" in s for r in rows for s in r["stages"])
    return [*lines, *stage_lines, *qual, "",
            f"Model calls that failed: {errors}. Retries inside calls that gave an answer: "
            f"{retries}. 'his' has no foreign keys in its SQL (T96), so its FK accuracy is low by "
            "design.", ""]  # fmt: skip


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    else:
        text = "\n".join(report())
        OUT.with_suffix(".md").write_text(text)
        print(text)
