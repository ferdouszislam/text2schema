#!/usr/bin/env python3
"""Build one-shot + Bernstein results from saved verifier runs (no LLM call).

For each specification, the verifier run is cut at its first schema proposal. The extraction
call's attribute types and FDs go through Bernstein's 3NF synthesis (bernstein.py); a relation
takes the name of the first proposal's table with the same primary key. The verifier checks the
synthesized relations with the extracted FDs, as in the verifier pipeline.
"""

import argparse
import csv
import json
from pathlib import Path
import shutil
import sys
import time

import z3

PIPELINE = Path(__file__).resolve().parent
ROOT = PIPELINE.parent
VERIFIER_RESULTS = ROOT / "verifier-pipeline" / "results"
BERNSTEIN_RESULTS = PIPELINE / "results"
sys.path[:0] = [str(ROOT), str(PIPELINE)]

from bernstein import create_queries, from_extraction, relational_text  # noqa: E402
from verifier.verify import verify_schema  # noqa: E402


def passed(report):
    return bool(report) and all(c["passed"] for c in report["checks"].values())


def first_proposal(rows):
    """Keep each specification's rows up to its first schema row (its pipeline total summed)."""
    by = {}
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


def bernstein_rows(rows):
    """Replace each first schema row with Bernstein's schema of the extraction row."""
    by = {}
    for r in rows:
        by.setdefault(r["spec_id"], []).append(r)
    out = []
    for rs in by.values():
        first = next((r for r in rs if r["stage"] == "schema"), None)
        if first is None or rs[0]["stage"] != "extraction":  # extraction error: as the run
            out += rs
            continue
        t0 = time.perf_counter()
        tables = from_extraction(rs[0]["attribute_types"], rs[0]["functional_dependencies"],
                                 first["relational_schema"])
        if tables is None:
            out += [*rs[:-1], dict(first) | {"status": "error"}]
            continue
        text = relational_text(tables)
        ddl = create_queries(tables)
        t1 = time.perf_counter()
        z3.z3._main_ctx = None  # a new Z3 context, so the example rows depend only on this input
        try:
            report = verify_schema(text, json.loads(rs[0]["functional_dependencies"] or "[]"))
        except (ValueError, RuntimeError):
            report = None
        t2 = time.perf_counter()
        extra = t2 - t0
        out += [r for r in rs if r["stage"] != "schema"] + [dict(first) | {
            "status": "verified" if passed(report) else "early-stop",
            "relational_schema": text,
            "feedback": "Verified." if passed(report) else "",
            "create_queries": json.dumps(ddl),
            "verification": json.dumps(report) if report else "",
            "elapsed_seconds": float(first["elapsed_seconds"] or 0) + extra,
            "verification_seconds": t2 - t1,
            "pipeline_total_seconds": float(first["pipeline_total_seconds"] or 0) + extra,
        }]
    return out


def build(source, destination):
    with (source / "results.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header, rows = reader.fieldnames, list(reader)
    out = bernstein_rows(first_proposal(rows))
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "results.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, header)
        writer.writeheader()
        writer.writerows(out)
    if (source / "extraction_results.csv").exists():
        shutil.copyfile(source / "extraction_results.csv", destination / "extraction_results.csv")
    last = {r["spec_id"]: r["status"] for r in out}
    return {s: list(last.values()).count(s) for s in sorted(set(last.values()))}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="*", help="Verifier run folders (default: all).")
    parser.add_argument("--source-dir", type=Path, default=VERIFIER_RESULTS)
    parser.add_argument("--output-dir", type=Path, default=BERNSTEIN_RESULTS)
    args = parser.parse_args(argv)
    csv.field_size_limit(sys.maxsize)
    names = args.models or sorted(d.name for d in args.source_dir.iterdir()
                                  if (d / "results.csv").exists())
    for name in names:
        destination = args.output_dir / f"{name}-from-verifier"
        counts = build(args.source_dir / name, destination)
        print(f"Wrote {destination}: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
