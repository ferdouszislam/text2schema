"""Executable check: load solver instances into SQLite with the generated DDL (section 4.11).

A too-weak instance violates the contract. When SQLite accepts it, it counts as accepted
invalid. A too-strong instance satisfies the contract. When SQLite rejects it, it counts
as rejected valid. Primary-key columns get NOT NULL, because SQLite allows NULL in a
non-INTEGER primary key and assigns a rowid to a NULL INTEGER PRIMARY KEY.
"""

import sqlite3

from t2s.ddl import to_ddl
from t2s.model import Contract, Instance, NotNull, Schema, Table, Violation
from t2s.verify.encode import NULL


def as_schema(contract: Contract) -> Schema:
    """Build a schema with the tables, attributes, and constraints of a contract.

    FDs have no DDL form and are left out.

    Args:
        contract: The contract.

    Returns:
        The schema.
    """
    names = list(dict.fromkeys(a.table for a in contract.attributes))
    return Schema(
        tables=[
            Table(
                name=t,
                attributes=[a for a in contract.attributes if a.table == t],
                keys=[k for k in contract.keys if k.table == t],
                inclusions=[i for i in contract.inclusions if i.from_table == t],
                not_nulls=[n for n in contract.not_nulls if n.table == t],
            )
            for t in names
        ]
    )


def _pk_not_null(schema: Schema) -> Schema:
    tables = []
    for t in schema.tables:
        have = {n.attr for n in t.not_nulls}
        pk = [a for k in t.keys if k.primary for a in k.attrs if a not in have]
        extra = [NotNull(table=t.name, attr=a) for a in dict.fromkeys(pk)]
        tables.append(t.model_copy(update={"not_nulls": [*t.not_nulls, *extra]}))
    return Schema(tables=tables)


def ddl_error(schema: Schema) -> str | None:
    """Build the schema in an empty SQLite database and return the error, or None.

    SQLite reports some DDL errors only when a table is used, for example a foreign key to
    a column that is not a key ("foreign key mismatch"). So each table is also read and its
    foreign keys are checked.

    Args:
        schema: The schema.

    Returns:
        The SQLite error message, or None when the schema builds.
    """
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(to_ddl(_pk_not_null(schema)))
        for t in schema.tables:
            conn.execute(f'SELECT * FROM "{t.name}"')
            conn.execute(f'PRAGMA foreign_key_check("{t.name}")')
        return None
    except sqlite3.DatabaseError as e:
        return str(e)
    finally:
        conn.close()


def accepts(schema: Schema, instance: Instance) -> bool:
    """Return True when SQLite accepts all rows of the instance under the schema DDL.

    Foreign keys are checked at commit, so the insert order does not matter.

    Args:
        schema: The schema.
        instance: The rows. -1 is inserted as NULL.

    Returns:
        True when every insert and the commit succeed.
    """
    conn = sqlite3.connect(":memory:", isolation_level=None)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(to_ddl(_pk_not_null(schema)))
        conn.execute("BEGIN")
        conn.execute("PRAGMA defer_foreign_keys = ON")
        for table, rows in instance.rows.items():
            for row in rows:
                cols = ", ".join(f'"{c}"' for c in row)
                marks = ", ".join("?" * len(row))
                vals = [None if v == NULL else v for v in row.values()]
                conn.execute(f'INSERT INTO "{table}" ({cols}) VALUES ({marks})', vals)
        conn.execute("COMMIT")
        return True
    except sqlite3.DatabaseError:  # constraint failure, or a foreign key mismatch in the DDL
        return False
    finally:
        conn.close()


def sqlite_check(schema: Schema, instances: list[Violation]) -> tuple[int, int]:
    """Load each violation instance into SQLite with the schema DDL.

    Args:
        schema: The checked schema, over the same attributes as the instances.
        instances: The violations from the two-sided check.

    Returns:
        The accepted-invalid count and the rejected-valid count.
    """
    accepted_invalid = sum(
        accepts(schema, v.instance) for v in instances if v.direction == "too_weak"
    )
    rejected_valid = sum(
        not accepts(schema, v.instance) for v in instances if v.direction == "too_strong"
    )
    return accepted_invalid, rejected_valid
