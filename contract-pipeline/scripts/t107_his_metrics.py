"""T107: our pipelines and his baselines scored with the evaluation of Ferdous Islam.

Run: source scripts/env.sh
     T104_TAG=_vulcan T104_MODEL=qwen3.8:27b-q8_0 PYTHONPATH=scripts:src \\
       uv run --with z3-solver==4.15.4 python scripts/t107_his_metrics.py build
     PYTHONPATH=scripts:src uv run --with matplotlib --with python-dotenv \\
       python scripts/t107_his_metrics.py eval
His evaluation (../teammate-text2schema/pipeline-evaluation, read only, imported and run as it
is) reads one folder per pipeline with results.csv and extraction_results.csv in the format of
his pipeline. "build" writes such folders under results/his_eval/runs/ (no model call):
  his-oneshot     his saved run (qwen3.8-27b-q8_0, thinking off), cut after his first schema
                  proposal. Status: verified if that proposal passed his verifier, else
                  early-stop (his chart group for "not verified before the tenth proposal").
  his-bernstein   his extraction call, then Bernstein's 3NF synthesis of his extracted
                  attributes and FDs (t2s.baselines.bernstein; see T106); his verifier checks
                  it with the same FDs.
  ours-27b        our contract call (GEPA prompt), from the T104 Vulcan run: the same model and
                  thinking setting as his run.
  ours-nf-27b     ours-27b, then the normal-form loop of t2s.nf_loop (his extraction call, his
                  verifier, guarded revisions, at most 3 proposals; his loop has 10).
The two "ours" folders are replayed from the T104 Vulcan cache (cache/t104_vulcan, copied from
Vulcan): each model answer is the one that T104 timed. The replay needs Z3 4.15.4, the version
of the Vulcan run: his verifier's example rows go into the revision prompt, and with another
Z3 version they change, so the prompt misses the cache. Tokens
and seconds are those that T104 recorded. "verified" uses his definition: the four checks of
his verifier pass on the whole final proposal, with the FDs of his extraction prompt (ours-27b
makes no extraction call; its FDs are those of the ours-nf-27b call, for this check only).
A revision that the loop refuses (guard, same) is still a proposal row, with the contract that
the loop keeps.
His full run is his folder pipeline/results/qwen3.8-27b-q8_0 as it is.
"eval" runs his evaluate() on every run folder of his repo (his default) and ours, and writes
results/his_eval/<UTC time>/ (his JSON, charts and tables), with his similarity judge as it is
(gpt-6-luna through OpenAI).
"""

import csv
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

from t96_teammate import REPO
from tqdm import tqdm  # type: ignore[import-untyped]

HIS_RUN = REPO / "pipeline/results/qwen3.8-27b-q8_0"
CLEAN = REPO / "dataset/RSchema/preprocessing/results/cleaned.jsonl"
HIS_EVAL = REPO / "pipeline-evaluation/results/2026-11-26_22-45-32-626291Z"
MODEL = "gpt-6-luna"  # his similarity model
OUT = Path("results/his_eval")
RUNS = OUT / "runs"
FIELDS = ["spec_id", "input_line", "stage", "iteration", "status", "input_tokens",
          "output_tokens", "total_tokens", "create_queries", "verification", "feedback",
          "elapsed_seconds", "llm_seconds", "verification_seconds",
          "pipeline_total_seconds"]  # fmt: skip
XFIELDS = ["spec_id", "input_line", "status", "input_tokens", "output_tokens", "total_tokens"]
Row = dict[str, Any]


def write(name: str, rows: list[Row], xrows: list[Row], full: bool = False) -> None:
    """Write one run folder; full=True uses all the columns of his run's CSV files."""
    d = RUNS / name
    d.mkdir(parents=True, exist_ok=True)
    cols = {f: next(csv.reader((HIS_RUN / f).open(encoding="utf-8"))) for f in
            ("results.csv", "extraction_results.csv")} if full else {}  # fmt: skip
    for f, fields, rs in (
        ("results.csv", cols.get("results.csv", FIELDS), rows),
        ("extraction_results.csv", cols.get("extraction_results.csv", XFIELDS), xrows),
    ):
        with (d / f).open("w", newline="", encoding="utf-8") as out:
            w = csv.DictWriter(out, fields, extrasaction="ignore")
            w.writeheader()
            w.writerows({k: "" if r.get(k) is None else r[k] for k in fields} for r in rs)


def his_rows() -> dict[str, list[Row]]:
    csv.field_size_limit(sys.maxsize)
    out: dict[str, list[Row]] = {}
    with (HIS_RUN / "results.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["spec_id"], []).append(r)
    return out


def his_extraction() -> list[Row]:
    with (HIS_RUN / "extraction_results.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def passed(report: dict[str, Any] | None) -> bool:
    return bool(report) and all(c["passed"] for c in report["checks"].values())  # type: ignore[index]


def oneshot(by: dict[str, list[Row]]) -> list[Row]:
    rows = []
    for rs in by.values():
        first = next((r for r in rs if r["stage"] == "schema"), None)
        keep = [r for r in rs if r["stage"] != "schema"] + ([dict(first)] if first else [])
        last = keep[-1]
        if first and last["status"] not in ("verified", "error"):
            last["status"] = "early-stop"
        last["pipeline_total_seconds"] = ""
        rows += keep
    return rows


def bernstein(by: dict[str, list[Row]]) -> list[Row]:
    from t106_his_baselines import bernstein as synth

    from t2s.ddl import to_ddl
    from t2s.nfverify import verify_schema

    rows = []
    for rs in tqdm(by.values(), desc="bernstein"):
        ext = rs[0]
        t0 = time.perf_counter()
        s = synth(rs)
        row: Row = {"spec_id": ext["spec_id"], "input_line": ext["input_line"],
                    "stage": "schema", "iteration": 1}  # fmt: skip
        if s is None:
            rows += [ext, row | {"status": "error", "elapsed_seconds": 0.0, "llm_seconds": 0.0}]
            continue
        text = "\n".join(
            t.name + "(" + ", ".join(f"<u>{a.name}</u>" if a.name in t.keys[0].attrs else a.name
                                     for a in t.attributes) + ")"
            for t in s.tables)  # fmt: skip
        ddl = [x.strip() + ";" for x in to_ddl(s, native=True).split(";") if x.strip()]
        t1 = time.perf_counter()
        try:
            rep: dict[str, Any] | None = verify_schema(
                text, json.loads(ext["functional_dependencies"] or "[]")
            )
        except (ValueError, RuntimeError):
            rep = None
        t2 = time.perf_counter()
        rows += [ext, row | {"status": "verified" if passed(rep) else "early-stop",
                             "relational_schema": text,
                             "feedback": "Verified." if passed(rep) else "",
                             "create_queries": json.dumps(ddl), "elapsed_seconds": t2 - t0,
                             "llm_seconds": 0.0,
                             "verification": json.dumps(rep) if rep else "",
                             "verification_seconds": t2 - t1}]  # fmt: skip
    return rows


def recorded() -> dict[tuple[str, str], Row]:
    """Return the T104 Vulcan records by (item, pipeline)."""
    out = {}
    for f in sorted(Path("results/summaries").glob("t104_latency_vulcan*.jsonl")):
        for r in map(json.loads, f.read_text().splitlines()):
            out[r["unit"].split("#")[0], r["pipeline"]] = r
    return out


def replay(iid: str, text: str) -> dict[str, Any]:
    """Replay ours and ours+nf of T104 from its cache; return the proposals and the FDs."""
    import t104_latency as t104

    from t2s.extract import contract_call
    from t2s.nf_loop import normalize, note
    from t2s.nfverify import extracted_fds

    junk: list[Any] = []
    _, c = t104.ours(text)
    if c is None:
        return {"proposals": [], "extracted": [], "stop": "no schema"}
    version, body = t104.load_prompt(Path("prompts/fd_extract_teammate.txt"))
    spec = json.dumps({"database_specification": text}, ensure_ascii=False)
    try:
        ans = t104.CLIENT.complete(f"{body.strip()}\n\n{spec}", version, "teammate").content
        extracted = extracted_fds(ans)
    except t104.LLMError:
        extracted = []
    props = [c]

    def revise(history: Any, deps: list[str]) -> Any:
        view = t104.Timed(junk, "revision", f"+nf2rev{len(history)}", f"\n\n{note(history, deps)}")
        try:
            new = contract_call(text, view, t104.S.prompts_dir, "contract_gepa").value
        except t104.LLMError:
            return None
        got = new if new and new.attributes else None
        props.append(got)
        return got

    final, _, stop = normalize(c, extracted, revise)
    return {"proposals": props, "final": final, "extracted": extracted, "stop": stop}


def ours(rec: dict[tuple[str, str], Row]) -> tuple[list[Row], list[Row], list[Row], int]:
    """Return the rows of ours-27b and ours-nf-27b, their extraction rows, and the mismatches."""
    import t104_latency as t104
    from t30_compile_contract import ITEMS

    from t2s.compile import compile_contract
    from t2s.ddl import to_ddl
    from t2s.nf_loop import verify

    assert "t104_vulcan" in str(t104.CLIENT.cache_dir), "set T104_TAG=_vulcan"
    lines = {json.loads(x)["id"]: n for n, x in
             enumerate(CLEAN.read_text(encoding="utf-8").splitlines(), 1) if x}  # fmt: skip
    with ProcessPoolExecutor(8) as ex:  # his verifier resets the global Z3 context: no threads
        got = dict(zip(lines, tqdm(ex.map(replay, lines, [ITEMS[i].description for i in lines]),
                                   total=len(lines), desc="replay"), strict=True))  # fmt: skip

    def ddl(c: Any) -> str:
        return to_ddl(compile_contract(c), native=True)

    def check(c: Any, ex: Any) -> tuple[dict[str, Any] | None, float]:
        t0 = time.perf_counter()
        try:
            return verify(c, ex)[0], time.perf_counter() - t0
        except (ValueError, RuntimeError):
            return None, time.perf_counter() - t0

    one, nf, xs, bad = [], [], [], 0
    for iid, n in lines.items():
        g, r1, r2 = got[iid], rec[iid, "ours"], rec[iid, "ours+nf"]
        base = {"spec_id": iid, "input_line": n}
        llm = {"contract": [x for x in r2["stages"] if x["stage"] == "contract"],
               "fd extraction": [x for x in r2["stages"] if x["stage"] == "fd extraction"],
               "revision": [x for x in r2["stages"] if x["stage"] == "revision"]}  # fmt: skip
        if not g["proposals"]:
            for out, r in ((one, r1), (nf, r2)):
                st = r["stages"][0] if r["stages"] else {}
                out.append(base | {"stage": "schema", "iteration": 1, "status": "error",
                                   **tok(st)})  # fmt: skip
            continue
        bad += (ddl(g["final"]) != r2["ddl"]) + (ddl(g["proposals"][0]) != r1["ddl"])
        local = sum(x["wall_s"] for x in r1["stages"] if x["kind"] == "local")
        rep, vs = check(g["proposals"][0], g["extracted"])
        one.append(base | {"stage": "schema", "iteration": 1,
                           "status": "verified" if passed(rep) else "early-stop",
                           "create_queries": json.dumps(split(r1["ddl"])),
                           "verification": json.dumps(rep) if rep else "",
                           "verification_seconds": vs,
                           **tok(llm["contract"][0], local)})  # fmt: skip
        ext = llm["fd extraction"][0] if llm["fd extraction"] else {}
        xs.append(base | {"status": "extracted", **tok(ext)})
        nf.append(base | {"stage": "extraction", "iteration": 0, "status": "extracted", **tok(ext)})
        calls = [llm["contract"][0], *llm["revision"]]
        assert len(calls) == len(g["proposals"]), iid
        kept, total = g["proposals"][0], sum(x["wall_s"] for x in r2["stages"])
        for k, (p, st) in enumerate(zip(g["proposals"], calls, strict=True), 1):
            if p is not None:
                kept = p
            last = k == len(calls)
            shown = g["final"] if last else kept
            rep, vs = check(shown, g["extracted"])
            status = ("verified" if passed(rep) else "early-stop") if last else "rejected"
            nf.append(base | {"stage": "schema", "iteration": k, "status": status,
                              "create_queries": json.dumps(split(ddl(shown))),
                              "verification": json.dumps(rep) if rep else "",
                              "verification_seconds": vs, **tok(st),
                              "pipeline_total_seconds": total if last else ""})  # fmt: skip
    return one, nf, xs, bad


def split(ddl: str) -> list[str]:
    return [x.strip() + ";" for x in ddl.split(";") if x.strip()]


def tok(st: Row, extra: float = 0.0) -> Row:
    if not st:
        return {}
    return {"input_tokens": st.get("tokens_in"), "output_tokens": st.get("tokens_out"),
            "total_tokens": (st.get("tokens_in") or 0) + (st.get("tokens_out") or 0),
            "elapsed_seconds": st["wall_s"] + extra, "llm_seconds": st.get("call_s")}  # fmt: skip


def build() -> None:
    by = his_rows()
    xs = his_extraction()
    write("his-oneshot", oneshot(by), xs, full=True)
    write("his-bernstein", bernstein(by), xs, full=True)
    if sys.argv[2:] == ["his"]:  # his baselines only: no replay of ours
        return
    one, nf, oxs, bad = ours(recorded())
    write("ours-27b", one, [])
    write("ours-nf-27b", nf, oxs)
    print(f"Replay: {bad} final schemas differ from the T104 records.")
    for d in sorted(RUNS.iterdir()):
        with (d / "results.csv").open() as f:
            rs = list(csv.DictReader(f))
        last = {r["spec_id"]: r["status"] for r in rs}
        print(d.name, len(last), dict(Counter(last.values())))


def judge() -> Any:
    """Return his SimilarityJudge (gpt-6-luna, his prompt and checks) with a cache in this repo.

    The cache starts with the decisions of his evaluation run (its similarity_decisions.json),
    so his full run gets his own decisions; new pairs go to OpenAI. The key comes from the
    keychain item OPENAI_API_KEY and is never written or printed.
    """
    import subprocess

    sys.path.insert(0, str(REPO / "pipeline-evaluation"))
    from similarity import _CACHE_DIGEST, SimilarityJudge  # type: ignore[import-not-found]
    from similarity_cache import SimilarityCache  # type: ignore[import-not-found]

    key = subprocess.run(["security", "find-generic-password", "-s", "OPENAI_API_KEY", "-w"],
                         capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    path = OUT / "similarity.sqlite3"
    seed = json.loads((HIS_EVAL / "similarity_decisions.json").read_text())
    SimilarityCache(path, f"openai/{MODEL}", _CACHE_DIGEST).store(
        {(d["kind"], d["generated"], d["target"]): d["match"] for d in seed}
    )
    return SimilarityJudge(MODEL, key, cache_path=path)


def evaluate() -> Path:
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(REPO / "pipeline-evaluation"))
    import evaluate as his  # type: ignore[import-not-found]
    from schema_matches import score_schema_pairs  # type: ignore[import-not-found]

    his_runs = sorted(d for d in HIS_RUN.parent.iterdir() if d.is_dir() and d.name != "debug")
    folders = [*his_runs, RUNS / "ours-27b", RUNS / "ours-nf-27b"]
    j = judge()
    targets = his.read_targets(CLEAN)
    cases = [(r["generated_schema"], r["target_schema"] or {})
             for f in folders for r in his.read_model(f, targets)]  # fmt: skip
    with ThreadPoolExecutor(16) as ex:  # fill the client cache; evaluate() then runs in order
        list(tqdm(ex.map(lambda c: score_schema_pairs([c], j), cases), total=len(cases),
                  desc="similarity"))  # fmt: skip
    out: Path = his.evaluate(folders, CLEAN, OUT, judge=judge(), similarity_model=MODEL)
    return out


if __name__ == "__main__":
    os.environ.setdefault("T104_TAG", "_vulcan")
    if sys.argv[1] == "build":
        build()
    else:
        print(evaluate())
