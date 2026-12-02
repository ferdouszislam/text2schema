"""Build the two-reviewer review page from the review sheet (T14). Run after review_sheet.py:
uv run python scripts/archive/review_page.py [run_id]

Fills scripts/review_page.html with the items of results/review/<run_id>.md and .csv and writes
results/review/<run_id>.html. The page is published as a private Artifact; each reviewer's
labels are kept in its database (collection labels, one document per reviewer). The output
quotes RSchema texts, so it stays in results/ (not committed).
"""

import csv
import json
import re
import sys
from pathlib import Path

run_id = sys.argv[1] if len(sys.argv) > 1 else "final-c2_f2"
md = Path(f"results/review/{run_id}.md").read_text()
rows = list(csv.DictReader(Path(f"results/review/{run_id}.csv").read_text().splitlines()))
items = []
for sec in md.split("\n## ")[1:]:
    iid, rest = sec.split("\n", 1)
    gold, gen = re.findall(r"```sql\n(.*?)```", rest, re.S)[:2]
    dis = [{"n": int(r["n"]), "text": r["disagreement"], "judge": r["judge"], "reason": r["reason"]}
           for r in rows if r["item_id"] == iid.strip()]  # fmt: skip
    items.append({"id": iid.strip(), "desc": rest.split("\nReference:")[0].strip(),
                  "gold": gold.strip(), "gen": gen.strip(), "dis": dis})  # fmt: skip
data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
page = Path("scripts/review_page.html").read_text().replace("__DATA__", data)
Path(f"results/review/{run_id}.html").write_text(page)
print(f"{len(items)} items, {sum(len(i['dis']) for i in items)} disagreements")
