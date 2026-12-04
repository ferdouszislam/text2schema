"""Run the Z3 verifier on the reference schemas under the FDs that a model extracted.

The verifier pipeline asks the model to satisfy 2NF, 3NF, lossless join and
dependency preservation under its own FDs. This script asks whether the RSchema
reference design would satisfy the same tests under those FDs. No LLM is called.

Reference columns are matched to the model's attributes with the evaluator's
rule: identical, then lowercase, then lowercase without underscores. A reference
column with no match is handled in two ways:
  keep  the column stays in the schema, with no FD about it;
  drop  the column is removed, and a table left with no columns is removed.
For `drop`, each FD X -> Y with X inside the reference columns becomes
X -> (closure of X under all model FDs) restricted to the reference columns.
FDs whose left side uses an unmatched model attribute are left out.

Usage (from the repository root):
  python verifier-pipeline-evaluation/reference_check.py qwen3.8-27b-q8_0 [more models]
Writes verifier-pipeline-evaluation/results/reference-check/<model>.json and
prints a summary table. "Three checks" counts schemas that pass 2NF, 3NF and
dependency preservation, without lossless join. A second table gives the same
counts for the final schemas of the verifier, Bernstein and contract pipelines
(contract: the run with feedback), read from their results.csv.
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

try:
    from tqdm import tqdm
except ImportError:  # progress bar only
    def tqdm(items, **_):
        return items

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "verifier-pipeline-evaluation")]
from saved_runs import TARGET_DATASET, read_targets  # noqa: E402
from verifier.verify import verify_schema  # noqa: E402

CHECKS = ("2NF", "3NF", "lossless_decomposition", "dependency_preservation")
FD = re.compile(r"\[([^\[\]]*)\]\s*->\s*\[([^\[\]]*)\]")
NORMALIZE = (lambda n: n, str.lower, lambda n: n.replace("_", "").lower())


def names(text):
    return [n.strip() for n in text.split(",") if n.strip()]


def extractions(model):
    """First extraction row per spec: (attributes, list of (lhs, rhs))."""
    csv.field_size_limit(64 * 1024 * 1024)
    path = ROOT / "verifier-pipeline/results" / model / "results.csv"
    out = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if row["stage"] != "extraction" or row["spec_id"] in out or not row["attributes"]:
                continue
            fds = [(names(m[1]), names(m[2])) for line in json.loads(row["functional_dependencies"] or "[]")
                   if (m := FD.fullmatch(line.strip()))]
            out[row["spec_id"]] = (json.loads(row["attributes"]), fds)
    return out


def match(reference_columns, attributes):
    """Map each reference column to one model attribute, or to None."""
    mapping = {}
    for column in reference_columns:
        for normalize in NORMALIZE:
            hits = [a for a in attributes if normalize(a) == normalize(column)]
            if len(hits) == 1:
                mapping[column] = hits[0]
                break
        else:
            mapping[column] = None
    return mapping


def closure(attrs, fds):
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if set(lhs) <= result and not set(rhs) <= result:
                result |= set(rhs)
                changed = True
    return result


def build(target, attributes, fds, rule):
    """Return (relational schema text, FD lines, matched count, column count)."""
    columns = {c for cols in target.values() for c in cols}
    mapping = match(sorted(columns), attributes)
    lines, kept = [], set()
    for table, cols in target.items():
        new = []
        for c in cols:
            name = mapping[c] or (c if rule == "keep" else None)
            if name and name not in new:
                new.append(name)
        if new:
            lines.append(f"{table}({', '.join(new)})")
            kept |= set(new)
    fd_lines = []
    for lhs, _ in fds:
        if set(lhs) <= kept:
            rhs = sorted((closure(lhs, fds) & kept) - set(lhs))
            if rhs:
                fd_lines.append(f"[{', '.join(lhs)}] -> [{', '.join(rhs)}]")
    matched = sum(v is not None for v in mapping.values())
    return "\n".join(lines), sorted(set(fd_lines)), matched, len(columns)


def main(models):
    targets = read_targets(TARGET_DATASET)
    out_dir = ROOT / "verifier-pipeline-evaluation/results/reference-check"
    out_dir.mkdir(parents=True, exist_ok=True)
    print("| Model | Rule | Specs | Pass all four | Three checks | 2NF | 3NF | Lossless join | Dep. preservation | Errors | Columns matched |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for model in models:
        ex = extractions(model)
        records = []
        for spec_id in tqdm(sorted(ex), desc=model, file=sys.stderr):
            if spec_id not in targets:
                continue
            attributes, fds = ex[spec_id]
            record = {"spec_id": spec_id}
            for rule in ("keep", "drop"):
                schema, fd_lines, matched, total = build(targets[spec_id], attributes, fds, rule)
                record["matched_columns"], record["reference_columns"] = matched, total
                try:
                    result = verify_schema(schema, fd_lines)
                    record[rule] = {"verified": result["verified"],
                                    **{c: result["checks"][c]["passed"] for c in CHECKS}}
                except (ValueError, RuntimeError) as error:
                    record[rule] = {"error": str(error)[:200]}
            records.append(record)
        (out_dir / f"{model}.json").write_text(json.dumps(records, indent=1), encoding="utf-8")
        cols = sum(r["matched_columns"] for r in records), sum(r["reference_columns"] for r in records)
        for rule in ("keep", "drop"):
            ok = [r[rule] for r in records if "error" not in r[rule]]
            n = Counter(c for r in ok for c in ("verified", *CHECKS) if r[c])
            three = sum(all(r[c] for c in THREE) for r in ok)
            print(f"| {model} | {rule} | {len(records)} | {n['verified']} | {three} | {n['2NF']} | {n['3NF']} | "
                  f"{n['lossless_decomposition']} | {n['dependency_preservation']} | {len(records) - len(ok)} | "
                  f"{cols[0]}/{cols[1]} ({100 * cols[0] / cols[1]:.1f}%) |")

    print("\n| Pipeline | Model | Specs | Pass all four | Three checks |")
    print("|---|---|---:|---:|---:|")
    for model in models:
        for name, folder in PIPELINES.items():
            path = ROOT / folder.format(m=model) / "results.csv"
            if not path.exists():
                continue
            final = {}
            with path.open(encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    if row["stage"] == "schema":
                        final[row["spec_id"]] = row
            checks = [{c: v.get("passed") for c, v in json.loads(row["verification"]).get("checks", {}).items()}
                      for row in final.values() if row.get("verification")]
            print(f"| {name} | {model} | {len(final)} | {sum(all(c.get(k) for k in CHECKS) for c in checks)} | "
                  f"{sum(all(c.get(k) for k in THREE) for c in checks)} |")


THREE = ("2NF", "3NF", "dependency_preservation")
PIPELINES = {"Verifier": "verifier-pipeline/results/{m}",
             "Bernstein": "bernstein-pipeline/results/{m}-from-verifier",
             "Contract": "contract-pipeline/results/{m}-contract-nf"}

if __name__ == "__main__":
    main(sys.argv[1:] or ["qwen3.8-27b-q8_0"])
