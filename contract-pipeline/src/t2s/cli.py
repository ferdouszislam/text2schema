"""Command line entry point: t2s prepare | run | report | dashboard."""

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
    args = parser.parse_args(argv)
    log.configure("info", Path("logs/t2s.jsonl"))
    try:
        args.func(args)
    except T2SError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
