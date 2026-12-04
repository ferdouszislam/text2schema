"""Shared workspace: the current schema that agents change with small typed edits.

An edit changes one constraint or adds one column, so a revision cannot retype and break
the parts that it does not touch. Each edit adds one line to the log. A bad edit raises
EditError with a message that the agent can read and correct.
"""

from dataclasses import dataclass, field

from t2s.model import Attribute, Dtype, Inclusion, Key, NotNull, Schema, Table


class EditError(ValueError):
    """The edit names a table or column that does not exist, or changes nothing."""


@dataclass
class Workspace:
    """The schema under revision and the log of edits."""

    schema: Schema
    log: list[str] = field(default_factory=list)

    def _table(self, name: str) -> Table:
        for t in self.schema.tables:
            if t.name.lower() == name.lower():
                return t
        raise EditError(f"no table {name}; tables: {', '.join(t.name for t in self.schema.tables)}")

    def _cols(self, t: Table, cols: list[str]) -> list[str]:
        names = {a.name.lower(): a.name for a in t.attributes}
        missing = [c for c in cols if c.lower() not in names]
        if missing or not cols:
            raise EditError(f"table {t.name} has no column {', '.join(missing) or '(none given)'}")
        return [names[c.lower()] for c in cols]

    def _done(self, line: str) -> str:
        self.log.append(line)
        return f"done: {line}"

    def add_key(self, table: str, columns: list[str], primary: bool) -> str:
        """Add a PRIMARY KEY or UNIQUE key. A new primary key replaces the old one."""
        t = self._table(table)
        cols = self._cols(t, columns)
        if any(set(k.attrs) == set(cols) and k.primary == primary for k in t.keys):
            raise EditError("this key exists already")
        keys = [k for k in t.keys if not (primary and k.primary) and set(k.attrs) != set(cols)]
        t.keys = [*keys, Key(table=t.name, attrs=cols, primary=primary)]
        return self._done(f"{'primary' if primary else 'unique'} key {t.name}({', '.join(cols)})")

    def drop_key(self, table: str, columns: list[str]) -> str:
        """Remove the key on exactly these columns."""
        t = self._table(table)
        cols = set(self._cols(t, columns))
        refs = [i for u in self.schema.tables for i in u.inclusions
                if i.to_table == t.name and set(i.to_attrs) == cols]  # fmt: skip
        if refs:
            raise EditError(f"foreign key {refs[0].from_table}({', '.join(refs[0].from_attrs)}) "
                            "references this key; drop that foreign key first")  # fmt: skip
        keep = [k for k in t.keys if set(k.attrs) != cols]
        if len(keep) == len(t.keys):
            raise EditError("no key on exactly these columns")
        t.keys = keep
        return self._done(f"drop key {t.name}({', '.join(sorted(cols))})")

    def add_foreign_key(
        self, table: str, columns: list[str], ref_table: str, ref_columns: list[str]
    ) -> str:
        """Add FOREIGN KEY (columns) REFERENCES ref_table (ref_columns)."""
        t, r = self._table(table), self._table(ref_table)
        cols, refs = self._cols(t, columns), self._cols(r, ref_columns)
        if len(cols) != len(refs):
            raise EditError("columns and ref_columns must have the same length")
        if not any(set(k.attrs) == set(refs) for k in r.keys):
            raise EditError(f"{r.name}({', '.join(refs)}) is not a key; SQLite needs a "
                            "PRIMARY KEY or UNIQUE key there first")  # fmt: skip
        inc = Inclusion(from_table=t.name, from_attrs=cols, to_table=r.name, to_attrs=refs)
        if inc in t.inclusions:
            raise EditError("this foreign key exists already")
        t.inclusions = [*t.inclusions, inc]
        return self._done(f"foreign key {t.name}({', '.join(cols)}) -> {r.name}({', '.join(refs)})")

    def drop_foreign_key(self, table: str, columns: list[str]) -> str:
        """Remove the foreign keys that start at exactly these columns."""
        t = self._table(table)
        cols = self._cols(t, columns)
        keep = [i for i in t.inclusions if i.from_attrs != cols]
        if len(keep) == len(t.inclusions):
            raise EditError("no foreign key on exactly these columns")
        t.inclusions = keep
        return self._done(f"drop foreign key {t.name}({', '.join(cols)})")

    def set_not_null(self, table: str, column: str, required: bool) -> str:
        """Make a column NOT NULL (required true) or let it be NULL (required false)."""
        t = self._table(table)
        (col,) = self._cols(t, [column])
        has = any(n.attr == col for n in t.not_nulls)
        if has == required:
            raise EditError(f"{t.name}.{col} is {'NOT NULL' if has else 'nullable'} already")
        others = [n for n in t.not_nulls if n.attr != col]
        t.not_nulls = [*others, NotNull(table=t.name, attr=col)] if required else others
        return self._done(f"{t.name}.{col} {'NOT NULL' if required else 'NULL allowed'}")

    def add_column(self, table: str, column: str, dtype: Dtype) -> str:
        """Add a column to a table."""
        t = self._table(table)
        if column.lower() in {a.name.lower() for a in t.attributes}:
            raise EditError(f"table {t.name} has column {column} already")
        t.attributes = [*t.attributes, Attribute(table=t.name, name=column, dtype=dtype)]
        return self._done(f"add column {t.name}.{column} {dtype}")
