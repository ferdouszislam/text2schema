from pathlib import Path

from t2s.data import rschema
from t2s.eval.report import score_run, write_scores
from t2s.gold import gold_contract
from t2s.model import ItemRecord, RunRecord

FIXTURE = Path(__file__).parent / "fixtures" / "rschema_3.jsonl"


def test_score_gold_run(tmp_path: Path) -> None:
    items = rschema.load(FIXTURE)
    recs = [
        ItemRecord(item_id=i.item_id, rounds=[], final_schema=i.gold_schema, status="pass",
                   contract=gold_contract(i.gold_schema).model_copy(update={"source": "llm"}))
        for i in items
    ]  # fmt: skip
    recs.append(ItemRecord(item_id=items[0].item_id, rounds=[], status="error"))
    run = RunRecord(
        run_id="g", config={"configuration": "C2"}, git_hash="h", items=recs, metrics={}
    )
    scores = score_run(run, items, None)
    s = scores["summary"]
    assert s["scored"] == 3 and s["match"]["attr_f1"] == 1.0
    assert s["contract"]["gold_pass_rate"] == 0.75 and s["extraction"]["recall"] == 1.0
    assert s["status"] == {"pass": 3, "error": 1}
    assert write_scores(scores, tmp_path).exists()
