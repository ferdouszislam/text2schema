from t2s.judge import verdict


def test_verdict_takes_the_last_label() -> None:
    assert verdict("It is not FORBIDDEN by size.\nALLOWED") == "ALLOWED"
    assert verdict("unclear") is None


def test_quoted_needs_the_words_of_the_text() -> None:
    from t2s.judge import quoted

    text = "Each order is placed by one customer.\nA customer has a name."
    assert quoted(text, "each order is placed  by one Customer")
    assert not quoted(text, "each order has one customer")
    assert not quoted(text, "customer") and not quoted(text, "")
