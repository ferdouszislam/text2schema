"""T24: exploratory queries on runs.db. Run (after scripts/t22_loop_direction.py):
uv run python scripts/archive/t24_queries.py

Builds results/analysis.db with two tables that runs.db does not have: scores (per run and
item, from results/summaries/*.scores.json) and gold_rounds (gold violations per round, from
results/summaries/t22_rows.csv). runs.db is attached as r. Each analysis/q*.sql then writes
results/summaries/t24/<name>.csv and <name>.html (an Altair chart).
"""

import json
import sqlite3
from pathlib import Path

import altair as alt
import pandas as pd

SUM = Path("results/summaries")
OUT = SUM / "t24"
DB = Path("results/analysis.db")


def _score_rows() -> list[tuple[object, ...]]:
    rows = []
    for f in sorted(SUM.glob("*.scores.json")):
        run_id = f.name.removesuffix(".scores.json")
        for i in json.loads(f.read_text())["items"]:
            c, m, e = i.get("contract", {}), i.get("match", {}), i.get("extraction", {})
            viol = {f"{d}:{k}": n for d in ("too_weak", "too_strong")
                    for k, n in c.get(d, {}).items() if k != "NotNull"}  # fmt: skip
            rows.append((run_id, i["item_id"], m.get("attr_f1"), c.get("gold_pass_no_nn"),
                         c.get("gold_pass_full"), sum(viol.values()) if c else None,
                         json.dumps(viol), e.get("llm_fds")))  # fmt: skip
    return rows


def build() -> sqlite3.Connection:
    """Create results/analysis.db from the score files and the T22 rows, and attach runs.db."""
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE scores (run_id, item_id, attr_f1, gold_pass_no_nn, gold_pass_full,"
                " n_gold_no_nn, gold_viol, llm_fds)")  # fmt: skip
    con.executemany("INSERT INTO scores VALUES (?, ?, ?, ?, ?, ?, ?, ?)", _score_rows())
    pd.read_csv(SUM / "t22_rows.csv").to_sql("gold_rounds", con, index=False)
    con.commit()
    con.execute("ATTACH 'results/runs.db' AS r")
    return con


def chart(name: str, df: pd.DataFrame) -> alt.Chart | alt.FacetChart:
    """Return the chart for one query result."""
    c = alt.Chart(df)
    if name.startswith("q1"):
        return (
            c.mark_line(point=True)
            .encode(
                x="round:O", y="per_schema:Q", color="constraint_type:N", strokeDash="direction:N"
            )
            .facet(column="run_id:N")
        )
    if name.startswith("q2"):
        return c.mark_bar().encode(x="n:Q", y=alt.Y("pattern:N", sort="-x"), color="kind:N")
    if name.startswith("q3"):
        return c.transform_filter("datum.item_id != null").mark_bar().encode(
            x="attr_f1:Q", y=alt.Y("item_id:N", sort="-x"), color="grp:N")  # fmt: skip
    if name.startswith("q4"):
        long = df.melt("run", ["toward", "away", "same"], "move", "revisions_n")
        return alt.Chart(long).mark_bar().encode(x="run:N", y="revisions_n:Q", color="move:N")
    if name.startswith("q5"):
        return c.mark_bar().encode(x="run_id:N", y="constraints:Q", color="constraint_type:N",
                                   column="direction:N")  # fmt: skip
    if name.startswith("q6"):
        return c.mark_bar().encode(x="fds:O", xOffset="run_id:N", y="pass_rate:Q",
                                   color="run_id:N", tooltip=["items"])  # fmt: skip
    return c.mark_bar().encode(x="run:N", y="tokens_per_removed:Q")


def main() -> None:
    con = build()
    OUT.mkdir(parents=True, exist_ok=True)
    for sql in sorted(Path("analysis").glob("q*.sql")):
        df = pd.read_sql_query(sql.read_text(), con)
        df.to_csv(OUT / f"{sql.stem}.csv", index=False)
        chart(sql.stem, df).properties(title=sql.stem).save(str(OUT / f"{sql.stem}.html"))
        print(f"## {sql.stem}\n{df.to_string(index=False)}\n")


if __name__ == "__main__":
    main()
