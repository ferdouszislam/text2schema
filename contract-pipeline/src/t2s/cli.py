"""Command line entry point: t2s prepare | run | report | dashboard | studio."""

import argparse
import sys
from pathlib import Path

from t2s import log
from t2s.config import load_settings
from t2s.data import rschema
from t2s.errors import T2SError


def _prepare(args: argparse.Namespace) -> None:
    s = load_settings(args.config)
    raw = rschema.download(s.data_dir / "raw" / "rschema")
    items = rschema.load(raw)
    out = s.data_dir / "processed" / "rschema.jsonl"
    rschema.save(items, out)
    repaired = sum(bool(i.issues) for i in items)
    print(f"{len(items)} items written to {out}. {repaired} items have repairs.")
    if len(items) != rschema.EXPECTED_COUNT:
        print(f"warning: expected {rschema.EXPECTED_COUNT} items", file=sys.stderr)


def _run(args: argparse.Namespace) -> None:
    from t2s.run import dump, run_config

    overrides = {"run_id": args.run_id} if args.run_id else {}
    if args.limit is not None:
        overrides["item_limit"] = args.limit
    record = run_config(load_settings(args.config, **overrides))
    print(dump(record))


def _report(args: argparse.Namespace) -> None:
    from t2s.model import RunRecord

    record = RunRecord.model_validate_json(args.path.read_text())
    print(f"run {record.run_id} at {record.git_hash[:8]} ({record.tag})")
    for k, v in record.metrics.items():
        print(f"  {k}: {v}")


def _table(args: argparse.Namespace) -> None:
    from t2s.eval.table import build

    runs = [(r.split("=", 1)[0], r.split("=", 1)[-1]) for r in args.runs]
    text = build(runs, Path("results"))
    out = Path("results/summaries") / f"{args.name}.md"
    out.write_text(text)
    print(text + f"\nwritten to {out}")


def _score(args: argparse.Namespace) -> None:
    import os

    from t2s.eval.report import score_run, write_scores
    from t2s.llm import LLMClient
    from t2s.model import RunRecord

    record = RunRecord.model_validate_json(args.path.read_text())
    s = load_settings(None, **{k: v for k, v in record.config.items() if k != "api_key"})
    items = rschema.read_processed(s.data_dir / "processed" / "rschema.jsonl")
    embed = LLMClient(s).embed if os.environ.get("ALEPH_API_KEY") else None
    scores = write_scores(score_run(record, items, embed), s.results_dir)
    print(f"scores written to {scores}")


def _dashboard(args: argparse.Namespace) -> None:
    import subprocess

    app = Path(__file__).parent / "dashboard" / args.app
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app)], check=False)


def main(argv: list[str] | None = None) -> None:
    """Parse the command line and run one command.

    Args:
        argv: The arguments. None means sys.argv.
    """
    parser = argparse.ArgumentParser(prog="t2s")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="download and process RSchema")
    p.add_argument("--config", type=Path, default=None)
    p.set_defaults(func=_prepare)
    r = sub.add_parser("run", help="run one configuration")
    r.add_argument("--config", type=Path, required=True)
    r.add_argument("--run-id", default=None, help="resume or name a run")
    r.add_argument("--limit", type=int, default=None, help="run only the first N items")
    r.set_defaults(func=_run)
    rep = sub.add_parser("report", help="print the metrics of a results JSON file")
    rep.add_argument("path", type=Path)
    rep.set_defaults(func=_report)
    sc = sub.add_parser("score", help="score a finished run against gold")
    sc.add_argument("path", type=Path)
    sc.set_defaults(func=_score)
    t = sub.add_parser("table", help="results table and paired tests across scored runs")
    t.add_argument("runs", nargs="+", help="label=run_id; the first run is the reference")
    t.add_argument("--name", default="table1", help="output file name in results/summaries")
    t.set_defaults(func=_table)
    d = sub.add_parser("dashboard", help="start the Streamlit dashboard on runs.db")
    d.set_defaults(func=_dashboard, app="app.py")
    st = sub.add_parser("studio", help="start the pipeline studio: steps, own text, grading")
    st.set_defaults(func=_dashboard, app="studio.py")
    args = parser.parse_args(argv)
    log.configure("info", Path("logs/t2s.jsonl"))
    try:
        args.func(args)
    except T2SError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
