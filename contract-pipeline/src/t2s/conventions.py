"""Convention rules (T58): contract changes applied before compile, learned from tuning gold.

  not_null    NOT NULL on foreign-key columns only. Tuning gold marks 149 of 149 foreign-key
              columns and 0 of 1463 data columns NOT NULL.
  event_keys  a table with two or more foreign keys and a time or date column gets the
              primary key (its foreign-key columns, its first time column), unless another
              table references its current primary key (T40).
  refs        a column with no foreign key whose name equals the single-column primary key
              of another table gets a foreign key to that table (rubric rule R3: a kept
              reference needs a key).
The rules change only what the text leaves open (not_null, event_keys) or add a missing
reference (refs); none adds or removes a column.
"""

import re

from t2s.model import Contract, Inclusion, Key, NotNull

RULES = ("not_null", "event_keys", "refs")


def _norm(name: str) -> str:
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    return "".join(w for w in re.split(r"[^a-z0-9]+", spaced.lower()) if w)


def not_null(c: Contract) -> Contract:
    """Return the contract with NOT NULL on exactly the foreign-key columns."""
    cols = dict.fromkeys((i.from_table, a) for i in c.inclusions for a in i.from_attrs)
    return c.model_copy(update={"not_nulls": [NotNull(table=t, attr=a) for t, a in cols]})


def event_keys(c: Contract) -> Contract:
    """Return the contract with event tables keyed by their foreign keys and time (T40)."""
    keys = list(c.keys)
    referenced = {(i.to_table, tuple(i.to_attrs)) for i in c.inclusions}
    for t in dict.fromkeys(a.table for a in c.attributes):
        incs = [i for i in c.inclusions if i.from_table == t]
        times = [a.name for a in c.attributes if a.table == t
                 and any(w in a.name.lower() for w in ("time", "date"))]  # fmt: skip
        pk = next((k for k in keys if k.table == t and k.primary), None)
        if len(incs) < 2 or not times or (pk and (t, tuple(pk.attrs)) in referenced):
            continue
        cols = list(dict.fromkeys([a for i in incs for a in i.from_attrs] + times[:1]))
        keys = [k for k in keys if not (k.table == t and k.primary)]
        keys.append(Key(table=t, attrs=cols, primary=True))
    return c.model_copy(update={"keys": keys})


def refs(c: Contract) -> Contract:
    """Return the contract with a foreign key for each column named like another table's key."""
    pks = {_norm(k.attrs[0]): k for k in c.keys if k.primary and len(k.attrs) == 1}
    has = {(i.from_table, a) for i in c.inclusions for a in i.from_attrs}
    new = list(c.inclusions)
    for a in c.attributes:
        k = pks.get(_norm(a.name))
        if k and k.table != a.table and (a.table, a.name) not in has:
            new.append(Inclusion(from_table=a.table, from_attrs=[a.name], to_table=k.table,
                                 to_attrs=k.attrs))  # fmt: skip
            has.add((a.table, a.name))
    return c.model_copy(update={"inclusions": new})


def apply(c: Contract, rules: tuple[str, ...]) -> Contract:
    """Return the contract after the named rules, in the order of RULES (refs before not_null).

    Args:
        c: The contract.
        rules: Names from RULES.

    Returns:
        The changed contract.
    """
    for name in ("refs", "event_keys", "not_null"):
        if name in rules:
            c = {"refs": refs, "event_keys": event_keys, "not_null": not_null}[name](c)
    return c
