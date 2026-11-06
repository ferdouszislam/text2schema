from t2s.judge import verdict


def test_verdict_takes_the_last_label() -> None:
    assert verdict("It is not FORBIDDEN by size.\nALLOWED") == "ALLOWED"
    assert verdict("unclear") is None
