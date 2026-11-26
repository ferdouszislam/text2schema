"""Write docs/EXPERIMENTS.md: one row for each script, from the first line of its docstring.

Run: uv run python scripts/make_experiments_index.py
The purpose is the first sentence of the docstring. The results are the files in
results/summaries/ whose name starts with the task id of the script (tNN_). Run this again
after you add or move a script.
"""

import ast
import re
from pathlib import Path

OUT = Path("docs/EXPERIMENTS.md")


def row(path: Path) -> tuple[int, str]:
    """Return the sort key and the table row of one script."""
    doc = ast.get_docstring(ast.parse(path.read_text())) or ""
    first = re.split(r"(?<=[.?])\s", " ".join(doc.split("\n\n")[0].split()))[0]
    m = re.match(r"t(\d+)_", path.name)
    task = int(m[1]) if m else 0
    found = sorted(Path("results/summaries").glob(f"t{task}_*.md")) if m else []
    res = (
        f"{len(found)} file(s): `{found[0].name}`" + (" ..." if len(found) > 1 else "")
        if found
        else ""
    )
    where = "archive" if path.parent.name == "archive" else "current"
    return task, f"| `{path.name}` | {where} | {first.replace('|', '/')} | {res} |"


def main() -> None:
    paths = [*Path("scripts").glob("*.py"), *Path("scripts/archive").glob("*.py")]
    rows = sorted(row(p) for p in paths if p.name != Path(__file__).name)
    text = ["# Experiment scripts", "",
            "One row for each script. \"current\" scripts are in `scripts/`; \"archive\" scripts "
            "are in `scripts/archive/` (see its README). The docstring at the top of each script "
            "has the full description and the command. This file is made by "
            "`scripts/make_experiments_index.py`; do not edit it by hand.", "",
            "| Script | Where | Purpose | Results in `results/summaries/` |", "|---|---|---|---|",
            *[r for _, r in rows], ""]  # fmt: skip
    OUT.write_text("\n".join(text))
    print(f"{len(rows)} scripts -> {OUT}")


if __name__ == "__main__":
    main()
