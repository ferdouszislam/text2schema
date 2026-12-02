"""T62: consensus pick over 5 sampled C5-GEPA contracts, tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t62_consensus.py
Sample 0 is the stored final-c5-gepa contract (temperature 0). Samples 1 to 4 are new answers
to the same prompt (vote temperature, own seed and cache entry). Each is compiled. The
similarity of two schemas is the mean of the paper table F1, attribute F1, pk_tab and fk_tab
(exact and substring names), in both directions; no gold is used. Variants:
  sample0    the stored contract
  sample1    one sampled contract
  consensus  the sample with the highest mean similarity to the other samples
  oracle     a sample that passes strict when one exists, else sample 0 (the ceiling)
Then: strict of sample 0 by how much the samples agree (is agreement a confidence signal?).
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from t30_compile_contract import ITEMS
from t57_z3_value import NONE, S, scores
from t58_conventions import contracts
from t59_coverage import CLIENT, table

from t2s.compile import compile_contract
from t2s.errors import LLMError
from t2s.eval.rschema_metric import rschema_scores
from t2s.extract import contract_call
from t2s.loop import _Sample
from t2s.model import Schema

K, RUN, PROMPT = 5, "final-c5-gepa", "contract_gepa"
SIM = ("table_f1", "attr_f1", "pk_tab", "fk_tab")


def sample(iid: str, k: int) -> Schema | None:
    try:
        c = contract_call(ITEMS[iid].description, _Sample(CLIENT, k), S.prompts_dir, PROMPT).value
    except LLMError:
        return None
    return compile_contract(c) if c and c.attributes else None


def sim(a: Schema | None, b: Schema | None) -> float:
    if a is None or b is None:
        return 0.0
    r = [rschema_scores(x, y, NONE) for x, y in ((a, b), (b, a))]
    return sum(x[m] for x in r for m in SIM) / (2 * len(SIM))


def agree(ss: list[Schema | None]) -> list[float]:
    """Return, per sample, its mean similarity to the other samples."""
    return [sum(sim(a, b) for j, b in enumerate(ss) if j != i) / (len(ss) - 1)
            for i, a in enumerate(ss)]  # fmt: skip


def main() -> list[str]:
    ks = contracts(RUN)
    with ThreadPoolExecutor(8) as ex:
        new = list(ex.map(lambda p: sample(*p), [(i, k) for i in ks for k in range(1, K)]))
    out: dict[str, dict[str, Schema | None]] = {
        v: {} for v in ("sample0", "sample1", "consensus", "oracle")
    }
    rows = []
    for n, (i, c) in enumerate(ks.items()):
        ss = [compile_contract(c) if c else None, *new[n * (K - 1) : (n + 1) * (K - 1)]]
        ag = agree(ss)
        ok = [scores(s.model_dump() if s else None, i)[0] for s in ss]
        out["sample0"][i], out["sample1"][i] = ss[0], ss[1]
        out["consensus"][i] = ss[ag.index(max(ag))]
        out["oracle"][i] = ss[ok.index(1.0)] if 1.0 in ok else ss[0]
        rows.append((sum(ag) / K, ok[0], sum(ok)))
    rows.sort()
    third = len(rows) // 3
    conf = ["", "## Agreement of the 5 samples as a confidence signal", "",
            "| items by mean agreement | items | mean agreement | strict of sample 0 "
            "| items where a sample passes strict |", "|---|---|---|---|---|"]  # fmt: skip
    for name, part in (("lowest third", rows[:third]), ("middle third", rows[third : 2 * third]),
                       ("highest third", rows[2 * third :])):  # fmt: skip
        conf.append(f"| {name} | {len(part)} | {sum(r[0] for r in part) / len(part):.3f} | "
                    f"{sum(r[1] for r in part) / len(part):.3f} | "
                    f"{sum(r[2] > 0 for r in part)} |")  # fmt: skip
    dist = [sum(r[2] == n for r in rows) for n in range(K + 1)]
    return [
        *table(out),
        *conf,
        "",
        f"Items by number of samples that pass strict (0 to {K}): {dist}.",
    ]


if __name__ == "__main__":
    text = "\n".join([f"# T62 consensus pick over {K} samples: {RUN}, tuning split (100 items)",
                      "", *main(), ""])  # fmt: skip
    Path(f"results/summaries/t62_consensus_{RUN}.md").write_text(text)
    print(text)
