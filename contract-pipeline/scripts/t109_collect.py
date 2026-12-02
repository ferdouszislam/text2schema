"""T109: collect the Fir runs (scripts/t109_fir.slurm) into run folders in Ferdous Islam's format.

Run: PYTHONPATH=scripts:src uv run --with z3-solver==4.15.4 python scripts/t109_collect.py fetch
     PYTHONPATH=scripts:src uv run --with z3-solver==4.15.4 python scripts/t109_collect.py build
     PYTHONPATH=scripts:src uv run --with matplotlib --with python-dotenv \\
       python scripts/t109_collect.py eval
Every run: the 375 cleaned items, Ollama on one Fir H100 per chunk of 24 to 47 items, client and
model on the same node, one item at a time, thinking off, request delay 0.
"fetch" copies the raw outputs from Fir to results/t109/raw/ (rsync over the open ssh socket).
"build" writes results/t109/<pipeline>/<model folder>/ with results.csv and
extraction_results.csv, in the columns of his verifier run, for five pipelines:
  base         his base pipeline: one call writes the SQL (his launcher, his CSV as it is)
  verifier     his verifier pipeline, at most 10 proposals: his own Fir runs, copied from his
               repo (verifier-pipeline/results/<model>); T109 did not rerun it
  bernstein    one-shot + Bernstein: his launcher cut at one proposal (extraction call + first
               proposal), then Bernstein's 3NF synthesis of the extracted attributes and FDs
               (t106, tables named after the first proposal's tables with the same key). 9b
               has no complete run at one proposal: its first proposals are cut from his
               verifier run (same calls, his timing). The
               schema row keeps the proposal call's tokens and model seconds; the synthesis,
               SQL and his verifier's time are added to its elapsed seconds.
  contract     our contract call (GEPA prompt), compile, Z3 check (t104 records)
  contract-nf  contract, then the normal-form loop (his extraction prompt, his verifier,
               guarded revisions, at most 3 checks); one row per proposal (t104 records)
The chunks of his launcher (8 or 16, T109_CHUNKS) are concatenated in item order. "verified" is
his definition for bernstein, contract and contract-nf: the four checks of his verifier pass on
the final schema, with the FDs that his extraction prompt gave in the same run (contract makes
no extraction call; it uses the contract-nf extraction of the same item, for this check only).
Optional pipeline names and model sizes after the command limit build and eval to them
(e.g. "build base", "eval bernstein 27b"); "his" makes one-shot + Bernstein from his verifier run's
first proposals for every model (the T109 runs in his repo).
"eval" runs his cross-pipeline evaluation on the ten folders (with his gpt-6-luna similarity
judge and his cache), and his verifier evaluation on the eight folders that have a verifier
report, and writes the outputs under results/t109/eval/.
"""

import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from t96_teammate import REPO

csv.field_size_limit(sys.maxsize)
OUT = Path("results/t109")
RAW = OUT / "raw"
FIR = "fir:/scratch/tanzimho/t2s"
SOCK = Path("~/.ssh/tact-fir.sock").expanduser()
MODELS = {"qwen3.8:27b-q8_0": "qwen3.8-27b-q8_0", "qwen3.5:9b-q4_K_M": "qwen3.5-9b-q4_K_M"}
Row = dict[str, Any]
PIPES = ("base", "verifier", "bernstein", "contract", "contract-nf")
ONLY = [a for a in sys.argv[2:] if a in PIPES] or list(PIPES)
SIZES = [a for a in sys.argv[2:] if a not in (*PIPES, "his")]  # e.g. 27b: only that model
RUN_MODELS = {m: f for m, f in MODELS.items() if not SIZES or f.split("-")[1] in SIZES}


def fetch() -> None:
    ssh = f"ssh -S {SOCK}"
    for src, dst in (("his/base-pipeline/results/", "his-base"),
                     ("his/verifier-pipeline/results/", "his-verifier"),
                     ("his-os1/verifier-pipeline/results/", "his-oneshot1")):  # fmt: skip
        (RAW / dst).mkdir(parents=True, exist_ok=True)
        subprocess.run(["rsync", "-a", "-e", ssh, f"{FIR}/{src}", str(RAW / dst)], check=True)
    subprocess.run(
        [
            "rsync",
            "-a",
            "-e",
            ssh,
            "--include",
            "t104_latency_t109*",
            "--exclude",
            "*",
            f"{FIR}/text2schema/results/summaries/",
            str(RAW / "ours"),
        ],
        check=True,
    )


def chunks(root: Path, model: str) -> list[Path]:
    """Return the range folders of a model, in item order; they must cover items 1 to 375."""
    got = sorted((d for d in root.iterdir() if d.is_dir() and d.name.startswith(model + "-")
                  and d.name.rsplit("-", 1)[-1].replace("_", "").isdigit()),
                 key=lambda d: int(d.name.rsplit("-", 1)[-1].split("_")[0]))  # fmt: skip
    spans = [tuple(map(int, d.name.rsplit("-", 1)[-1].split("_"))) for d in got]
    ends = [0] + [e for _, e in spans]
    assert [s for s, _ in spans] == [e + 1 for e in ends[:-1]] and ends[-1] == 375, (root, spans)
    return got


def read(path: Path) -> tuple[list[str], list[Row]]:
    if not path.exists():
        return [], []
    with path.open(encoding="utf-8") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def write(d: Path, name: str, fields: list[str], rows: list[Row]) -> None:
    d.mkdir(parents=True, exist_ok=True)
    with (d / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, extrasaction="ignore")
        w.writeheader()
        w.writerows({k: "" if r.get(k) is None else r[k] for k in fields} for r in rows)


def merged(root: Path, model: str) -> dict[str, tuple[list[str], list[Row]]]:
    """Concatenate the CSV files of the chunks."""
    out: dict[str, tuple[list[str], list[Row]]] = {}
    for name in ("results.csv", "extraction_results.csv"):
        fields: list[str] = []
        rows: list[Row] = []
        for d in chunks(root, model):
            f, rs = read(d / name)
            fields = fields or f
            rows += rs
        if fields:
            out[name] = (fields, rows)
    return out


def passed(report: dict[str, Any] | None) -> bool:
    return bool(report) and all(c["passed"] for c in report["checks"].values())  # type: ignore[index]


def bernstein(rows: list[Row]) -> list[Row]:
    """One-shot + Bernstein from the rows of the run cut at one proposal."""
    from t106_his_baselines import bernstein as synth

    from t2s.ddl import to_ddl
    from t2s.nfverify import verify_schema

    by: dict[str, list[Row]] = {}
    for r in rows:
        by.setdefault(r["spec_id"], []).append(r)
    out = []
    for rs in by.values():
        first = next((r for r in rs if r["stage"] == "schema"), None)
        if first is None or rs[0]["stage"] != "extraction":  # extraction error: as his run
            out += rs
            continue
        t0 = time.perf_counter()
        s = synth(rs)
        if s is None:
            out += [*rs[:-1], dict(first) | {"status": "error"}]
            continue
        text = "\n".join(
            t.name + "(" + ", ".join(f"<u>{a.name}</u>" if a.name in t.keys[0].attrs else a.name
                                     for a in t.attributes) + ")"
            for t in s.tables)  # fmt: skip
        ddl = [x.strip() + ";" for x in to_ddl(s, native=True).split(";") if x.strip()]
        t1 = time.perf_counter()
        try:
            rep: dict[str, Any] | None = verify_schema(
                text, json.loads(rs[0]["functional_dependencies"] or "[]")
            )
        except (ValueError, RuntimeError):
            rep = None
        t2 = time.perf_counter()
        extra = t2 - t0
        row = dict(first) | {
            "status": "verified" if passed(rep) else "early-stop",
            "relational_schema": text,
            "feedback": "Verified." if passed(rep) else "",
            "create_queries": json.dumps(ddl),
            "verification": json.dumps(rep) if rep else "",
            "elapsed_seconds": float(first["elapsed_seconds"] or 0) + extra,
            "verification_seconds": t2 - t1,
            "pipeline_total_seconds": float(first["pipeline_total_seconds"] or 0) + extra,
        }
        out += [r for r in rs if r["stage"] != "schema"] + [row]
    return out


def records(model: str) -> dict[tuple[str, str], Row]:
    tag = "_t109_" + model.replace(":", "-").replace(".", "-")
    out = {}
    for f in sorted((RAW / "ours").glob(f"t104_latency{tag}_part*.jsonl")):
        for r in map(json.loads, f.read_text().splitlines()):
            out[r["unit"].split("#")[0], r["pipeline"]] = r
    return out


def tok(st: Row, extra: float = 0.0) -> Row:
    if not st:
        return {}
    return {"input_tokens": st.get("tokens_in"), "output_tokens": st.get("tokens_out"),
            "total_tokens": (st.get("tokens_in") or 0) + (st.get("tokens_out") or 0),
            "elapsed_seconds": st["wall_s"] + extra, "llm_seconds": st.get("call_s")}  # fmt: skip


def ours(model: str) -> tuple[list[Row], list[Row], list[Row]]:
    """Rows of contract and contract-nf, and the extraction rows of contract-nf."""
    from t2s.compile import compile_contract
    from t2s.ddl import to_ddl
    from t2s.model import Contract
    from t2s.nf_loop import verify

    rec = records(model)
    lines = {json.loads(x)["id"]: n for n, x in enumerate(
        (REPO / "dataset/RSchema/preprocessing/results/cleaned.jsonl").read_text(
            encoding="utf-8").splitlines(), 1) if x}  # fmt: skip
    missing = [i for i in lines if (i, "ours") not in rec]
    assert not missing, f"{len(missing)} items have no record, for example {missing[:3]}"

    def ddl(c: Contract) -> list[str]:
        return [x.strip() + ";" for x in to_ddl(compile_contract(c), native=True).split(";")
                if x.strip()]  # fmt: skip

    def check(c: Contract, ex: Any) -> tuple[dict[str, Any] | None, float]:
        t0 = time.perf_counter()
        try:
            return verify(c, ex)[0], time.perf_counter() - t0
        except (ValueError, RuntimeError):
            return None, time.perf_counter() - t0

    one, nf, xs = [], [], []
    for iid, n in lines.items():
        r1, r2 = rec[iid, "ours"], rec[iid, "ours+nf"]
        base = {"spec_id": iid, "input_line": n}
        data = next((x for x in r2["stages"] if x["stage"] == "proposals"), None)
        llm = {k: [x for x in r2["stages"] if x["stage"] == k]
               for k in ("contract", "fd extraction", "revision")}  # fmt: skip
        if data is None:  # no contract: an error row for both
            for out, r in ((one, r1), (nf, r2)):
                st = r["stages"][0] if r["stages"] else {}
                out.append(base | {"stage": "schema", "iteration": 1, "status": "error",
                                   **tok(st), "pipeline_total_seconds":
                                   sum(x["wall_s"] for x in r["stages"])})  # fmt: skip
            continue
        props = [Contract.model_validate(c) if c else None for c in data["contracts"]]
        extracted = [tuple(map(list, p)) for p in data["extracted"]]
        local = sum(x["wall_s"] for x in r1["stages"] if x["kind"] == "local")
        rep, vs = check(props[0], extracted)  # type: ignore[arg-type]
        one.append(
            base
            | {
                "stage": "schema",
                "iteration": 1,
                "status": "verified" if passed(rep) else "early-stop",
                "create_queries": json.dumps(ddl(props[0])),  # type: ignore[arg-type]
                "verification": json.dumps(rep) if rep else "",
                "verification_seconds": vs,
                **tok(llm["contract"][0], local),
                "pipeline_total_seconds": sum(x["wall_s"] for x in r1["stages"]),
            }
        )
        ext = llm["fd extraction"][0] if llm["fd extraction"] else {}
        xs.append(base | {"status": "extracted", **tok(ext)})
        nf.append(base | {"stage": "extraction", "iteration": 0, "status": "extracted", **tok(ext)})
        calls = [llm["contract"][0], *llm["revision"]]
        assert len(calls) == len(props), iid
        kept, total = props[0], sum(x["wall_s"] for x in r2["stages"])
        for k, (p, st) in enumerate(zip(props, calls, strict=True), 1):
            kept = p or kept
            last = k == len(calls)
            rep, vs = check(kept, extracted)  # type: ignore[arg-type]
            status = ("verified" if passed(rep) else "early-stop") if last else "rejected"
            nf.append(base | {"stage": "schema", "iteration": k, "status": status,
                              "create_queries": json.dumps(ddl(kept)),  # type: ignore[arg-type]
                              "verification": json.dumps(rep) if rep else "",
                              "verification_seconds": vs, **tok(st),
                              "pipeline_total_seconds": total if last else ""})  # fmt: skip
    return one, nf, xs


def his_run(folder: str) -> dict[str, tuple[list[str], list[Row]]]:
    """Return his own full Fir run of his verifier pipeline (in his repo), as merged() does."""
    d = REPO / "verifier-pipeline" / "results" / folder
    return {n: read(d / n) for n in ("results.csv", "extraction_results.csv")}


def first_proposal(rows: list[Row]) -> list[Row]:
    """Cut a verifier run at its first proposal: what his launcher writes with one iteration.

    The rows of an item up to its first schema row are kept; that row's pipeline total is the
    sum of their elapsed seconds (his run sets the total only on the last row).
    """
    by: dict[str, list[Row]] = {}
    for r in rows:
        by.setdefault(r["spec_id"], []).append(r)
    out = []
    for rs in by.values():
        k = next((i for i, r in enumerate(rs) if r["stage"] == "schema"), None)
        if k is None:
            out += rs
            continue
        kept = [dict(r) for r in rs[: k + 1]]
        kept[-1]["pipeline_total_seconds"] = sum(float(r["elapsed_seconds"] or 0) for r in kept)
        out += kept
    return out


def build() -> None:
    for model, folder in RUN_MODELS.items():
        his = {p: merged(RAW / f"his-{p}", folder) for p in {"base"} & {*ONLY}}
        his["verifier"] = his_run(folder)  # T109 uses his own Fir runs for his verifier
        if {"bernstein", "contract", "contract-nf"} & {*ONLY}:
            try:
                assert "his" not in sys.argv[2:]  # "his": always cut his verifier run
                his["oneshot1"] = merged(RAW / "his-oneshot1", folder)
            except AssertionError:  # chunks missing (9b), or "his": cut his verifier run
                v, x = his["verifier"]["results.csv"], his["verifier"]["extraction_results.csv"]
                his["oneshot1"] = {"results.csv": (v[0], first_proposal(v[1])),
                                   "extraction_results.csv": x}  # fmt: skip
                print(folder, "one proposal: cut from his verifier run")
        for p in {"base", "verifier"} & {*ONLY}:
            for name, (fields, rows) in his[p].items():
                write(OUT / p / folder, name, fields, rows)
        if "oneshot1" not in his:
            report_counts(folder)
            continue
        # the run cut at one proposal is his verifier pipeline: same columns as his verifier run
        vfields, orows = his["oneshot1"]["results.csv"]
        xfields, xrows = his["oneshot1"]["extraction_results.csv"]
        if "bernstein" in ONLY:
            write(OUT / "bernstein" / folder, "results.csv", vfields, bernstein(orows))
            write(OUT / "bernstein" / folder, "extraction_results.csv", xfields, xrows)
        if {"contract", "contract-nf"} & {*ONLY}:
            one, nf, xs = ours(model)
            write(OUT / "contract" / folder, "results.csv", vfields, one)
            write(OUT / "contract-nf" / folder, "results.csv", vfields, nf)
            write(OUT / "contract-nf" / folder, "extraction_results.csv", xfields, xs)
        report_counts(folder)


def report_counts(folder: str) -> None:
    for p in ONLY:
        _, rows = read(OUT / p / folder / "results.csv")
        last: dict[str, str] = {r["spec_id"]: r["status"] for r in rows}
        counts: dict[str, int] = {}
        for s in last.values():
            counts[s] = counts.get(s, 0) + 1
        print(folder, p, len(last), counts)


def evaluate() -> None:
    names = {"base": "One-shot", "bernstein": "One-shot + Bernstein", "verifier": "Verifier",
             "contract": "Contract", "contract-nf": "Contract + NF"}  # fmt: skip
    args = []
    for folder in RUN_MODELS.values():
        size = folder.split("-")[1]
        for p, alias in names.items():
            if p not in ONLY:
                continue
            args += ["--run", str((OUT / p / folder).resolve()), f"{size} {alias}", alias]
    env = os.environ | {"EVALUATION_ENABLE_SIMILARITY": "true"}
    subprocess.run([sys.executable, str(REPO / "cross-pipeline-evaluation/evaluate.py"), *args,
                    "--output-root", str((OUT / "eval/cross").resolve())],
                   check=True, cwd=REPO, env=env)  # fmt: skip
    if not {"bernstein", "verifier", "contract", "contract-nf"} & {*ONLY}:
        return
    sys.path[:0] = [str(REPO), str(REPO / "verifier-pipeline-evaluation")]
    sys.dont_write_bytecode = True
    import evaluate as his_eval  # type: ignore[import-not-found]
    from util.similarity import similarity_judge_from_env  # type: ignore[import-not-found]

    os.environ.update(env)
    judge, model = similarity_judge_from_env()
    folders = [(OUT / p / f).resolve() for f in RUN_MODELS.values()
               for p in PIPES[1:] if p in ONLY]  # fmt: skip
    his_eval.evaluate(folders, his_eval.TARGET_DATASET, (OUT / "eval/verifier").resolve(),
                      judge=judge, similarity_model=model)  # fmt: skip


if __name__ == "__main__":
    {"fetch": fetch, "build": build, "eval": evaluate}[sys.argv[1]]()
