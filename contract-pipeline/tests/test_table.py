import json
from pathlib import Path

from t2s.eval.table import MATCH_KEYS, build, mcnemar


def test_mcnemar() -> None:
    a = {"1": True, "2": True, "3": False, "4": True}
    b = {"1": True, "2": False, "3": False, "4": False, "5": True}
    assert mcnemar(a, b) == (2, 0, 0.5)
    assert mcnemar({}, {}) == (0, 0, 1.0)


def _scores(passes: list[bool]) -> dict[str, object]:
    summary = {
        "items": len(passes), "status": {"pass": sum(passes)},
        "match": dict.fromkeys(MATCH_KEYS, 1.0),
        "contract": {"gold_pass_rate": 0.5, "gold_pass_rate_no_nn": 0.5,
                     "too_weak_rate_no_nn": 0.0, "too_strong_rate_no_nn": 0.0},
        "sqlite": {"accepted_invalid": 0, "rejected_valid": 1},
        "extraction": {"precision": None},
        "cost": {"rounds": 1.0, "tokens_in": 10, "tokens_out": 5},
    }  # fmt: skip
    items = [
        {"item_id": str(i), "status": "pass", "contract": {"gold_pass_no_nn": p}}
        for i, p in enumerate(passes)
    ]
    return {"summary": summary, "items": items}


def test_build(tmp_path: Path) -> None:
    (tmp_path / "summaries").mkdir()
    for run, passes in (("a", [True, False]), ("b", [True, True])):
        (tmp_path / "summaries" / f"{run}.scores.json").write_text(json.dumps(_scores(passes)))
        (tmp_path / f"{run}.json").write_text(json.dumps({"metrics": {"convergence": [0.5]}}))
    text = build([("A", "a"), ("B", "b")], tmp_path)
    assert "| A | 2 | pass 1 | 0.50 |" in text and "| B | 2 | pass 2 |" in text
    assert "- B: passes only here 1, only in A 0, p = 1.0000" in text
