from t2s.eval.requirements import check, dedupe, describe, grounding, limits
from t2s.model import Attribute, Inclusion, Key, Schema, Table


def _table(name: str, cols: list[str], pk: list[str], fks: dict[str, str]) -> Table:
    return Table(
        name=name,
        attributes=[Attribute(table=name, name=c, dtype="int") for c in cols],
        keys=[Key(table=name, attrs=pk, primary=True)],
        inclusions=[
            Inclusion(from_table=name, from_attrs=[c], to_table=t, to_attrs=["id"])
            for c, t in fks.items()
        ],
    )


SCHEMA = Schema(tables=[
    _table("User", ["id", "email", "age"], ["id"], {}),
    _table("Post", ["id", "user_id", "title"], ["id"], {"user_id": "User"}),
    _table("Likes", ["user_id", "post_id"], ["user_id", "post_id"],
           {"user_id": "User", "post_id": "Post"}),
])  # fmt: skip
THINGS = [{"kind": "thing", "thing": "User"}, {"kind": "thing", "thing": "Post"}]
HOMES = [{"at": ["user"]}, {"at": ["Post"]}]


def _run(req: dict, where: dict) -> str:  # type: ignore[type-arg]
    return check([*THINGS, req], [*HOMES, where], SCHEMA)[2]


def test_store_and_field() -> None:
    assert _run({"kind": "field", "thing": "User", "field": "email"}, {"at": ["User.EMAIL"]}) == ""
    assert _run({"kind": "field", "thing": "User", "field": "name"}, {"at": []}) == "not stored"
    assert _run({"kind": "thing", "thing": "Tag"}, {"at": ["Tag"]}) == ""


def test_relations() -> None:
    one = {"kind": "one", "thing": "Post", "to": "User"}
    assert _run(one, {"at": ["Post.user_id"]}) == ""
    assert _run(one, {"at": []}) == ""
    two = {"kind": "one", "thing": "User", "to": "Tag"}
    tags = [*THINGS, {"kind": "thing", "thing": "Tag"}, two]
    lone = SCHEMA.model_copy(update={"tables": [*SCHEMA.tables, _table("Tag", ["id"], ["id"], {})]})
    for at, want in ((["User.age"], "stored without a foreign key"), ([], "not stored")):
        assert check(tags, [*HOMES, {"at": ["Tag"]}, {"at": at}], lone)[3] == want
    assert _run({"kind": "link", "thing": "Post", "to": "Tag"}, {"at": ["Post.title"]}) == ""
    many = {"kind": "many", "thing": "User", "to": "Post"}
    assert _run(many, {"at": ["Likes.user_id"], "to": ["Likes.post_id"]}) == ""


def test_limits() -> None:
    key = {"kind": "key", "thing": "Like", "fields": ["user", "post"]}
    at = {"at": ["Likes.user_id", "Likes.post_id"]}
    assert limits([], [], SCHEMA) == []
    seen = SCHEMA.model_copy(deep=True)
    seen.tables[2].attributes.append(Attribute(table="Likes", name="note", dtype="text"))
    assert limits([], [], seen) == ["Likes"]
    assert limits([key], [at], seen) == []
    assert _run(key, {"at": []}) == ""


def test_grounding_and_describe() -> None:
    where = [{"at": ["User.email"]}, {"at": ["Post.title"]}]
    assert grounding(where, ["", "not stored"], SCHEMA) == 1 / 3
    assert describe({"kind": "many", "thing": "A", "to": "B", "repeat": True}).endswith("once.")


def test_dedupe() -> None:
    one = {"kind": "one", "thing": "Post", "to": "User"}
    many = {"kind": "many", "thing": "user", "to": "post"}
    field = {"kind": "field", "thing": "User", "field": "Email"}
    assert dedupe([*THINGS, one, many, field, dict(field)]) == [*THINGS, one, field]
