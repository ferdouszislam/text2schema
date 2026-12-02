from pathlib import Path
from typing import Any

from test_loop import CONTRACT, ITEM, Mock

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.llm import LLMResponse
from t2s.loop import refine
from t2s.model import FD, Attribute, Contract, Inclusion, Key, NotNull


def _inc(f: str, fa: str, t: str, ta: str) -> Inclusion:
    return Inclusion(from_table=f, from_attrs=[fa], to_table=t, to_attrs=[ta])


def _c() -> Contract:
    names = (("dept", "id"), ("emp", "id"), ("emp", "email"), ("emp", "dept"), ("emp", "zip"),
             ("emp", "city"))  # fmt: skip
    return Contract(
        attributes=[Attribute(table=t, name=n, dtype="int") for t, n in names],
        keys=[Key(table="dept", attrs=["id"], primary=True),
              Key(table="emp", attrs=["id"], primary=True)],
        fds=[FD(table="emp", lhs=["email"], rhs=["id"]),
             FD(table="emp", lhs=["zip"], rhs=["city"])],
        inclusions=[_inc("emp", "dept", "dept", "id"), _inc("emp", "zip", "dept", "id"),
                    _inc("dept", "id", "emp", "city")],
        not_nulls=[NotNull(table="emp", attr="email")],
        source="llm",
    )  # fmt: skip


def test_compile_states_what_sql_can_state() -> None:
    dept, emp = compile_contract(_c()).tables
    assert [(k.attrs, k.primary) for k in emp.keys] == [(["id"], True), (["email"], False)]
    assert [i.from_attrs for i in emp.inclusions] == [["dept"], ["zip"]]
    assert dept.inclusions == []  # emp.city is not a key, so no FOREIGN KEY
    assert [n.attr for n in emp.not_nulls] == ["email"]


def test_c5_compiles_and_validates_without_a_schema_call() -> None:
    client = Mock([])
    s5 = load_settings(prompts_dir=Path("prompts"), configuration="C5")
    rec = refine(ITEM, s5, client)  # type: ignore[arg-type]
    assert rec.status == "pass" and len(rec.rounds) == 1
    assert rec.rounds[0].prompt_version == "compile-v1"
    assert [p for p, _ in client.prompts] == ["contract"]
    bad = dict(CONTRACT, fds=[{"table": "dept", "lhs": ["name"], "rhs": ["name"]}],
               inclusions=[{"from_table": "dept", "from_attrs": ["id"], "to_table": "dept",
                            "to_attrs": ["name"]}])  # fmt: skip
    rec = refine(ITEM, s5, Mock([], bad))  # type: ignore[arg-type]
    assert rec.status == "fail" and rec.rounds[0].check is not None


class _Flaky(Mock):
    """Sample 0 returns broken JSON, sample 1 the contract."""

    def complete(self, prompt: str, prompt_version: str, purpose: str, sample: int = 0) -> Any:
        if sample == 0:
            self.prompts.append((purpose, prompt))
            return LLMResponse('```json\n{"attributes": [\n```', 10, 20)
        return super().complete(prompt, prompt_version, purpose)


def test_c5_retries_a_broken_contract_and_fails_an_empty_one() -> None:
    s5 = load_settings(prompts_dir=Path("prompts"), configuration="C5", contract_retries=1)
    rec = refine(ITEM, s5, _Flaky([]))  # type: ignore[arg-type]
    assert rec.status == "pass"
    empty = Mock([], dict(CONTRACT, attributes=[], keys=[], fds=[], inclusions=[], not_nulls=[]))
    s0 = load_settings(prompts_dir=Path("prompts"), configuration="C5")
    assert refine(ITEM, s0, empty).status == "error"  # type: ignore[arg-type]


def test_c5_puts_the_table_list_in_the_contract_prompt() -> None:
    s5 = load_settings(prompts_dir=Path("prompts"), configuration="C5",
                       inventory_prompt="inventory", contract_prompt="contract_ar_f4")  # fmt: skip
    client = Mock(["Order_Detail: Order_ID, Quantity"])
    assert refine(ITEM, s5, client).status == "pass"  # type: ignore[arg-type]
    (p1, _), (p2, contract) = client.prompts
    assert (p1, p2) == ("inventory", "contract") and "Order_Detail: Order_ID" in contract


def test_fd_over_the_whole_table_is_no_key_without_a_primary_key() -> None:
    # T87: rows can repeat, so a -> b on R(a, b) does not make a UNIQUE (Lean proof)
    attrs = [Attribute(table="R", name=n, dtype="int") for n in "ab"]
    fd = FD(table="R", lhs=["a"], rhs=["b"])
    assert compile_contract(Contract(attributes=attrs, fds=[fd], source="llm")).tables[0].keys == []
    pk = Key(table="R", attrs=["b"], primary=True)
    keyed = compile_contract(Contract(attributes=attrs, keys=[pk], fds=[fd], source="llm"))
    assert [k.attrs for k in keyed.tables[0].keys] == [["b"], ["a"]]
