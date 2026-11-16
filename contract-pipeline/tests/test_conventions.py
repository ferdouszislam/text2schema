from t2s.conventions import apply
from t2s.model import Attribute, Contract, Inclusion, Key, NotNull


def contract() -> Contract:
    a = [Attribute(table=t, name=n, dtype=d) for t, n, d in [
        ("user", "user_id", "int"), ("user", "name", "text"), ("post", "post_id", "int"),
        ("visit", "user_id", "int"), ("visit", "post_id", "int"), ("visit", "visit_time", "date"),
        ("visit", "visit_id", "int")]]  # fmt: skip
    return Contract(
        attributes=a,
        keys=[Key(table="user", attrs=["user_id"], primary=True),
              Key(table="post", attrs=["post_id"], primary=True),
              Key(table="visit", attrs=["visit_id"], primary=True)],
        inclusions=[Inclusion(from_table="visit", from_attrs=["post_id"], to_table="post",
                              to_attrs=["post_id"])],
        not_nulls=[NotNull(table="user", attr="name")],
        source="llm",
    )  # fmt: skip


def test_refs_add_the_missing_key_and_not_null_follows_foreign_keys() -> None:
    c = apply(contract(), ("refs", "not_null"))
    assert {(i.from_table, i.from_attrs[0], i.to_table) for i in c.inclusions} == {
        ("visit", "post_id", "post"), ("visit", "user_id", "user")}  # fmt: skip
    assert {(n.table, n.attr) for n in c.not_nulls} == {("visit", "post_id"), ("visit", "user_id")}


def test_event_keys_use_foreign_keys_and_time() -> None:
    c = apply(contract(), ("refs", "event_keys"))
    pk = next(k for k in c.keys if k.table == "visit" and k.primary)
    assert pk.attrs == ["post_id", "user_id", "visit_time"]
