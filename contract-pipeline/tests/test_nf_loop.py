import json

from t2s.model import Attribute, Contract, Inclusion, Key
from t2s.nf_loop import fds, groups, names, normalize, note, problems, relations, shape
from t2s.nfverify import extracted_fds, verify_schema


def contract(cols: dict[str, list[str]], pks: dict[str, list[str]],
             refs: list[tuple[str, str, str, str]] = ()) -> Contract:  # type: ignore[assignment]  # fmt: skip
    """Return a contract with the columns, the primary keys and the foreign keys."""
    return Contract(
        attributes=[Attribute(table=t, name=n, dtype="int") for t, ns in cols.items() for n in ns],
        keys=[Key(table=t, attrs=a, primary=True) for t, a in pks.items()],
        inclusions=[
            Inclusion(from_table=s, from_attrs=[x], to_table=d, to_attrs=[y]) for s, x, d, y in refs
        ],
        source="llm",
    )


TOOLS = contract({"Tool": ["tool_id", "name"], "Usage": ["tool_id", "time", "user"]},
                 {"Tool": ["tool_id"], "Usage": ["tool_id", "time", "user"]},
                 [("Usage", "tool_id", "Tool", "tool_id")])  # fmt: skip


def test_a_foreign_key_column_takes_the_name_of_the_key_it_references() -> None:
    n = names(TOOLS)
    assert n["Usage.tool_id"] == "Tool.tool_id" and n["Usage.time"] == "Usage.time"
    assert relations(TOOLS, n).splitlines() == [
        "Tool(<u>Tool.tool_id</u>, Tool.name)",
        "Usage(<u>Tool.tool_id</u>, <u>Usage.time</u>, <u>Usage.user</u>)"]  # fmt: skip


def test_two_references_to_one_table_keep_their_own_names() -> None:
    c = contract({"Team": ["tid"], "Match": ["id", "home", "away"]},
                 {"Team": ["tid"], "Match": ["id"]},
                 [("Match", "home", "Team", "tid"), ("Match", "away", "Team", "tid")])  # fmt: skip
    n = names(c)
    assert n["Match.home"] == "Team.tid" and n["Match.away"] == "Match.away"


def test_fds_come_from_keys_and_from_extracted_fds_that_match_one_column() -> None:
    n = names(TOOLS)
    got = fds(TOOLS, n, [(["Tool_Id"], ["Name"]), (["Tool_Id"], ["Phone"]), (["user"], ["time"])])
    assert got == ["[Tool.tool_id] -> [Tool.name]", "[Usage.user] -> [Usage.time]"]


def test_a_clean_contract_has_no_problem_and_is_verified() -> None:
    assert problems(TOOLS, []) == ([], 1)
    final, rounds, stop = normalize(TOOLS, [], lambda h, d: None)
    assert final == TOOLS and stop == "verified" and rounds == [{"problems": 0, "fds": 1}]


def test_unconnected_tables_give_a_note_and_not_a_lossless_join_failure() -> None:
    c = contract({"Tool": ["tool_id", "name"], "Staff": ["sid", "phone"]},
                 {"Tool": ["tool_id"], "Staff": ["sid"]})  # fmt: skip
    assert groups(c) == [["Tool"], ["Staff"]]
    found, _ = problems(c, [])
    assert len(found) == 1 and "no reference between them" in found[0]


def test_a_transitive_fd_is_a_3nf_problem() -> None:
    c = contract({"Emp": ["eid", "dept", "dept_name"]}, {"Emp": ["eid"]})
    found, n = problems(c, [(["dept"], ["dept_name"])])
    assert n == 2 and any(x.startswith("3NF: Emp") for x in found)


def test_the_loop_refuses_a_revision_that_drops_a_column() -> None:
    c = contract({"Emp": ["eid", "dept", "dept_name"]}, {"Emp": ["eid"]})
    smaller = contract({"Emp": ["eid", "dept"]}, {"Emp": ["eid"]})
    final, _, stop = normalize(c, [(["dept"], ["dept_name"])], lambda h, d: smaller)
    assert final == c and stop == "guard"


def test_the_loop_stops_on_the_same_contract_and_takes_a_good_revision() -> None:
    c = contract({"Emp": ["eid", "dept", "dept_name"]}, {"Emp": ["eid"]})
    extracted = [(["dept"], ["dept_name"])]
    assert normalize(c, extracted, lambda h, d: c)[2] == "same"
    # The guard compares table.column names, so a revision must keep each column in its table.
    split = contract(
        {"Emp": ["eid", "dept", "dept_name"], "Dept": ["dept", "dept_name"]},
        {"Emp": ["eid"], "Dept": ["dept"]},
        [("Emp", "dept", "Dept", "dept")],
    )
    seen: list[str] = []

    def revise(history: list[tuple[Contract, list[str]]], deps: list[str]) -> Contract:
        seen.append(note(history, deps))
        return split

    final, rounds, stop = normalize(c, extracted, revise, checks=2)
    assert final == split and stop == "verified" and len(rounds) == 2
    assert "Attempt 1, contract:" in seen[0] and "[Emp.dept] -> [Emp.dept_name]" in seen[0]
    assert shape(split)[0] >= shape(c)[0]


def test_the_verifier_door_and_the_extraction_parser() -> None:
    r = verify_schema("R(<u>A</u>, B, C)", ["[A] -> [B, C]", "[B] -> [C]"])
    assert not r["verified"] and not r["checks"]["3NF"]["passed"]
    ok = {"attribute_types": {"A": "INTEGER", "B": "TEXT"},
          "functional_dependencies": ["[A] -> [B]", "[A] -> []"]}  # fmt: skip
    assert extracted_fds(f"```json\n{json.dumps(ok)}\n```") == [(["A"], ["B"])]
    assert extracted_fds(json.dumps({**ok, "functional_dependencies": ["[A] -> [Z]"]})) == []
    assert extracted_fds("not json") == [] and extracted_fds(json.dumps({"x": 1})) == []


def test_the_report_does_not_depend_on_earlier_calls() -> None:
    lossy = ("R(<u>A</u>, B)\nS(<u>C</u>, B)", ["[A] -> [B]", "[C] -> [B]"])
    first = verify_schema(*lossy)["feedback"]
    for n in range(3):
        verify_schema(
            f"T(<u>K{n}</u>, V{n}, W{n})", [f"[K{n}] -> [V{n}, W{n}]", f"[V{n}] -> [W{n}]"]
        )
    assert "spurious" in first and verify_schema(*lossy)["feedback"] == first
