import json

from t2s.fds import gate, list_fds, named, show
from t2s.llm import LLMResponse
from t2s.model import FD, Attribute, Contract, Inclusion, Key

C = Contract(
    attributes=[
        Attribute(table=t, name=n, dtype="int")
        for t, n in [
            ("Order", "order_id"),
            ("Order", "customer_id"),
            ("Order", "customer_name"),
            ("Order", "note"),
            ("Customer", "customer_id"),
        ]
    ],
    keys=[
        Key(table="Order", attrs=["order_id"], primary=True),
        Key(table="Customer", attrs=["customer_id"], primary=True),
    ],
    inclusions=[
        Inclusion(
            from_table="Order",
            from_attrs=["customer_id"],
            to_table="Customer",
            to_attrs=["customer_id"],
        )
    ],
    source="llm",
)
TEXT = "Each order is placed by one customer."


class Fake:
    def __init__(self, answer: object) -> None:
        self.answer, self.prompt = answer, ""

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        self.prompt = prompt
        return LLMResponse(f"```json\n{json.dumps(self.answer)}\n```", 0, 0)


def test_list_fds_keeps_only_fds_on_columns_of_the_table_without_the_key() -> None:
    fake = Fake(
        {
            "fds": [
                {"table": "Order", "lhs": ["customer_id"], "rhs": ["customer_name", "customer_id"]},
                {"table": "Order", "lhs": ["order_id"], "rhs": ["note"]},
                {"table": "Order", "lhs": ["customer_id"], "rhs": ["phone"]},
                "x",
            ]
        }
    )
    fds, n = list_fds(TEXT, C, fake)
    assert n == 3 and fds == [FD(table="Order", lhs=["customer_id"], rhs=["customer_name"])]
    assert show.__name__ and "Order(order_id*, customer_id" in fake.prompt


def test_named_keeps_a_column_that_describes_the_referenced_thing() -> None:
    f = FD(table="Order", lhs=["customer_id"], rhs=["customer_name", "note"])
    assert named(C, f) == FD(table="Order", lhs=["customer_id"], rhs=["customer_name"])
    assert named(C, FD(table="Order", lhs=["customer_id"], rhs=["note"])) is None
    free = FD(table="Order", lhs=["note"], rhs=["customer_name"])
    assert named(C, free) == free


def test_gate_confirms_only_with_a_quote_that_is_in_the_text() -> None:
    f = FD(table="Order", lhs=["order_id"], rhs=["customer_id"])
    yes = {"verdict": "FORBIDDEN", "quote": "each order is placed by one customer"}
    assert gate(TEXT, C, f, Fake(yes))[0] == "confirmed"
    assert gate(TEXT, C, f, Fake({**yes, "quote": "an order has one customer"}))[0] == "no quote"
    assert gate(TEXT, C, f, Fake({"verdict": "UNKNOWN", "quote": ""})) == ("not confirmed", "")
    assert gate(TEXT, C, f, Fake(["bad"]))[0] == "not confirmed"
