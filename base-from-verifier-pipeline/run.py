#!/usr/bin/env python3
"""Build the baseline from the first schema proposals in saved verifier runs."""

import argparse
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


PIPELINE = Path(__file__).resolve().parent
VERIFIER_RESULTS = PIPELINE.parent / "verifier-pipeline" / "results"
BASELINE_RESULTS = PIPELINE / "results"


def extract_first_iteration(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as directory:
        staged = Path(directory) / destination.name
        with source.open(encoding="utf-8-sig", newline="") as source_file, staged.open(
            "w", encoding="utf-8", newline=""
        ) as output_file:
            reader = csv.reader(source_file, strict=True)
            header = next(reader, [])
            if "iteration" not in header:
                raise ValueError(f"{source} is missing the iteration column.")
            iteration = header.index("iteration")
            writer = csv.writer(output_file)
            writer.writerow(header)

            count = 0
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"{source}:{reader.line_num}: CSV row does not match its header.")
                if row[iteration] == "1":
                    writer.writerow(row)
                    count += 1
        staged.replace(destination)
    return count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=VERIFIER_RESULTS, help="Verifier results directory.")
    parser.add_argument("--output-dir", type=Path, default=BASELINE_RESULTS, help="Baseline results directory.")
    args = parser.parse_args(argv)

    if args.source_dir.resolve() == args.output_dir.resolve():
        parser.error("The source and output directories must differ.")

    csv.field_size_limit(max(csv.field_size_limit(), 64 * 1024 * 1024))
    try:
        sources = sorted(args.source_dir.glob("*/results.csv"))
        if not sources:
            raise ValueError(f"No model results.csv files found in {args.source_dir}.")
        for source in sources:
            destination = args.output_dir / source.parent.name / source.name
            count = extract_first_iteration(source, destination)
            print(f"Wrote {count} iteration 1 rows to {destination}")
    except (OSError, ValueError, csv.Error) as error:
        print(f"Baseline extraction failed. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
