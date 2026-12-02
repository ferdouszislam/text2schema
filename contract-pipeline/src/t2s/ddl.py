"""Parse SQL DDL into a Schema, and write a Schema as DDL (brief section 4.2)."""

from dataclasses import dataclass, field

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from t2s.errors import DDLParseError
from t2s.model import Attribute, Dtype, Inclusion, Key, NotNull, Schema, Table, constraint_refs

_TYPE_MAP: dict[str, Dtype] = {
    "INT": "int", "INTEGER": "int", "BIGINT": "int", "SMALLINT": "int", "TINYINT": "int",
    "MEDIUMINT": "int", "SERIAL": "int", "BIGSERIAL": "int", "UINT": "int", "UBIGINT": "int",
    "FLOAT": "real", "DOUBLE": "real", "DECIMAL": "real", "NUMERIC": "real", "REAL": "real",
    "MONEY": "real", "BIGDECIMAL": "real",
    "DATE": "date", "DATETIME": "date", "TIMESTAMP": "date", "TIME": "date", "YEAR": "date",
    "TIMESTAMPTZ": "date", "DATETIME64": "date", "INTERVAL": "date",
    "BOOLEAN": "bool", "BOOL": "bool", "BIT": "bool",
}  # fmt: skip
DDL_TYPE: dict[Dtype, str] = {
    "int": "INTEGER", "text": "TEXT", "real": "REAL", "date": "DATE", "bool": "BOOLEAN",
}  # fmt: skip
# SQLite has no date or boolean type: a date is TEXT (ISO 8601) and a boolean is INTEGER (0, 1).
SQLITE_TYPE: dict[Dtype, str] = DDL_TYPE | {"date": "TEXT", "bool": "INTEGER"}


def canonical_type(dtype: exp.DataType | None) -> Dtype:
    """Map a SQL type to the canonical set. Unknown types map to text.

    Args:
        dtype: The sqlglot type node, or None when the column has no type.

    Returns:
        One of int, text, real, date, bool.
    """
    if dtype is None:
        return "text"
    return _TYPE_MAP.get(dtype.this.name, "text")


@dataclass
class _Draft:
    name: str
    attributes: list[Attribute] = field(default_factory=list)
    pk: list[str] = field(default_factory=list)
    uniques: list[list[str]] = field(default_factory=list)
    # (from_attrs, to_table, to_attrs); empty to_attrs means the target's primary key.
    fks: list[tuple[list[str], str, list[str]]] = field(default_factory=list)
    not_null: list[str] = field(default_factory=list)


def _names(nodes: list[exp.Expression]) -> list[str]:
    return [n.name for n in nodes]


def _ref(ref: exp.Reference) -> tuple[str, list[str]]:
    target = ref.this
    if isinstance(target, exp.Schema):
        return target.this.name, _names(target.expressions)
    return target.name, []


def _column(draft: _Draft, col: exp.ColumnDef) -> None:
    name = col.name
    draft.attributes.append(Attribute(table=draft.name, name=name, dtype=canonical_type(col.kind)))
    for c in col.constraints:
        kind = c.kind
        if isinstance(kind, exp.PrimaryKeyColumnConstraint):
            draft.pk.append(name)
        elif isinstance(kind, exp.UniqueColumnConstraint):
            draft.uniques.append([name])
        elif isinstance(kind, exp.NotNullColumnConstraint) and not kind.args.get("allow_null"):
            draft.not_null.append(name)
        elif isinstance(kind, exp.Reference):
            table, attrs = _ref(kind)
            draft.fks.append(([name], table, attrs))


def _table_constraint(draft: _Draft, node: exp.Expression) -> None:
    if isinstance(node, exp.PrimaryKey):
        draft.pk = _names(node.expressions)
    elif isinstance(node, exp.UniqueColumnConstraint) and isinstance(node.this, exp.Schema):
        draft.uniques.append(_names(node.this.expressions))
    elif isinstance(node, exp.ForeignKey):
        table, attrs = _ref(node.args["reference"])
        draft.fks.append((_names(node.expressions), table, attrs))


def _draft(create: exp.Create) -> _Draft:
    schema = create.this
    if not isinstance(schema, exp.Schema):
        raise DDLParseError("CREATE TABLE has no column list")
    draft = _Draft(name=schema.this.name)
    for node in schema.expressions:
        if isinstance(node, exp.ColumnDef):
            _column(draft, node)
        else:
            _table_constraint(draft, node)
    return draft


def _drafts(sql: str) -> list[_Draft]:
    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except SqlglotError as e:
        raise DDLParseError(f"DDL does not parse: {e}") from e
    creates = [s for s in statements if isinstance(s, exp.Create) and s.kind == "TABLE"]
    if not creates:
        raise DDLParseError("DDL has no CREATE TABLE statement")
    return [_draft(c) for c in creates]


def _resolve_fk(
    draft: _Draft, fk: tuple[list[str], str, list[str]], by_name: dict[str, _Draft]
) -> Inclusion:
    from_attrs, to_table, to_attrs = fk
    target = by_name.get(to_table)
    if target is None:
        raise DDLParseError(f"{draft.name}: foreign key names unknown table {to_table}")
    attrs = to_attrs or target.pk
    return Inclusion(
        from_table=draft.name, from_attrs=from_attrs, to_table=to_table, to_attrs=attrs
    )


def _table(draft: _Draft, by_name: dict[str, _Draft]) -> Table:
    keys = [Key(table=draft.name, attrs=draft.pk, primary=True)] if draft.pk else []
    keys += [Key(table=draft.name, attrs=u, primary=False) for u in draft.uniques]
    return Table(
        name=draft.name,
        attributes=draft.attributes,
        keys=keys,
        inclusions=[_resolve_fk(draft, fk, by_name) for fk in draft.fks],
        not_nulls=[NotNull(table=draft.name, attr=a) for a in draft.not_null],
    )


def parse_ddl(sql: str) -> Schema:
    """Parse DDL text into a Schema.

    Read PRIMARY KEY, UNIQUE, FOREIGN KEY, NOT NULL, and column types, at column or table level.

    Args:
        sql: One or more CREATE TABLE statements.

    Returns:
        The schema.

    Raises:
        DDLParseError: The text does not parse, or a constraint names an unknown table or column.
    """
    drafts = _drafts(sql)
    by_name = {d.name: d for d in drafts}
    try:
        schema = Schema(tables=[_table(d, by_name) for d in drafts])
        schema.as_contract()
    except ValueError as e:
        raise DDLParseError(f"DDL is not consistent: {e}") from e
    return schema


def _drop_unknown(t: Table, known: set[str], dropped: list[str]) -> Table:
    def ok(c: Key | Inclusion | NotNull) -> bool:
        bad = [r for r in constraint_refs(c) if r not in known]
        if bad:
            dropped.append(f"{type(c).__name__} on {t.name} names unknown {bad}")
        return not bad

    return t.model_copy(
        update={
            "keys": [k for k in t.keys if ok(k)],
            "inclusions": [i for i in t.inclusions if ok(i)],
            "not_nulls": [n for n in t.not_nulls if ok(n)],
        }
    )


def parse_ddl_lenient(sql: str) -> tuple[Schema, list[str]]:
    """Parse DDL text and drop each constraint that names an unknown table or column.

    Args:
        sql: One or more CREATE TABLE statements.

    Returns:
        The schema, and one message for each dropped constraint.

    Raises:
        DDLParseError: The text does not parse.
    """
    drafts = _drafts(sql)
    by_name = {d.name: d for d in drafts}
    dropped: list[str] = []
    for d in drafts:
        keep = [fk for fk in d.fks if fk[1] in by_name]
        dropped += [
            f"foreign key on {d.name} names unknown table {fk[1]}" for fk in d.fks if fk not in keep
        ]
        d.fks = keep
    tables = [_table(d, by_name) for d in drafts]
    known = {a.qname for t in tables for a in t.attributes}
    tables = [_drop_unknown(t, known, dropped) for t in tables]
    return Schema(tables=tables), dropped


def _q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _qs(names: list[str]) -> str:
    return ", ".join(_q(n) for n in names)


def _table_ddl(t: Table, types: dict[Dtype, str]) -> str:
    nn = {n.attr for n in t.not_nulls}
    lines = [
        f"  {_q(a.name)} {types[a.dtype]}{' NOT NULL' if a.name in nn else ''}"
        for a in t.attributes
    ]
    for k in t.keys:
        lines.append(f"  {'PRIMARY KEY' if k.primary else 'UNIQUE'} ({_qs(k.attrs)})")
    for i in t.inclusions:
        target = f"{_q(i.to_table)} ({_qs(i.to_attrs)})"
        lines.append(f"  FOREIGN KEY ({_qs(i.from_attrs)}) REFERENCES {target}")
    return f"CREATE TABLE {_q(t.name)} (\n" + ",\n".join(lines) + "\n);"


def to_ddl(schema: Schema, dialect: str = "sqlite", native: bool = False) -> str:
    """Write a Schema as DDL.

    Args:
        schema: The schema.
        dialect: The target SQL dialect for sqlglot.
        native: Write only the types that SQLite has (INTEGER, REAL, TEXT): a date becomes
            TEXT and a boolean becomes INTEGER. This is for the final CREATE statements. The
            default keeps DATE and BOOLEAN, so that parse_ddl gives the same schema again.

    Returns:
        One CREATE TABLE statement per table, separated by blank lines.
    """
    types = SQLITE_TYPE if native else DDL_TYPE
    text = "\n\n".join(_table_ddl(t, types) for t in schema.tables)
    if dialect == "sqlite":
        return text
    return ";\n\n".join(sqlglot.transpile(text, read="sqlite", write=dialect)) + ";"
