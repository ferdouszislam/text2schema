"""Z3 encoding of a contract over bounded instances (brief section 4.6, decision D3).

Each table has k rows. Each cell is a z3.Int. The value -1 is null. Every formula is
quantifier-free over the k rows, so each query is in QF_LIA.
With live cells (T85), each table also has a cell "table.#" per row, and a row is in the table
only when that cell is 1. A table then has 0 to k rows. Without live cells every table has
exactly k rows, and then a key and a foreign key can force two tables to the same size: the
check then reports rules as implied that are not (for example the reverse of a foreign key).
"""

from dataclasses import dataclass

import z3

from t2s.model import FD, Attribute, Constraint, Contract, Inclusion, Key, NotNull

NULL = -1
LIVE = "#"
Cells = dict[str, list[z3.ArithRef]]


@dataclass
class Encoding:
    """The cells, the domain formula, and one formula per constraint."""

    cells: Cells
    domain: z3.BoolRef
    formulas: list[tuple[Constraint, z3.BoolRef]]

    def formula(self) -> z3.BoolRef:
        """Return the conjunction of the domain and all constraint formulas."""
        return z3.And(self.domain, *[f for _, f in self.formulas])


def make_cells(
    attributes: list[Attribute], k: int, ctx: z3.Context | None = None, live: bool = False
) -> Cells:
    """Make k integer cells for each attribute.

    Args:
        attributes: The attributes.
        k: The number of rows per table.
        ctx: The Z3 context. None is the default context. Formulas over the cells take their
            context from the cells.
        live: Also make one cell "table.#" per row of each table; the row is in the table when
            the cell is 1. False gives exactly k rows per table.

    Returns:
        A map from table.attribute to its k cells.
    """
    names = [a.qname for a in attributes]
    names += [f"{t}.{LIVE}" for t in dict.fromkeys(a.table for a in attributes)] if live else []
    return {q: [z3.Int(f"{q}#{i}", ctx) for i in range(k)] for q in names}


def _ctx(cells: Cells) -> z3.Context:
    """Return the context of the cells. And() and Or() need it when they get no arguments."""
    return next((col[0].ctx for col in cells.values() if col), z3.main_ctx())


def _col(cells: Cells, table: str, attr: str) -> list[z3.ArithRef]:
    return cells[f"{table}.{attr}"]


def _agree(cells: Cells, table: str, attrs: list[str], i: int, j: int) -> z3.BoolRef:
    return z3.And(
        *[_col(cells, table, a)[i] == _col(cells, table, a)[j] for a in attrs], _ctx(cells)
    )


def _not_null(cells: Cells, table: str, attrs: list[str], i: int) -> z3.BoolRef:
    return z3.And(*[_col(cells, table, a)[i] != NULL for a in attrs], _ctx(cells))


def _on(cells: Cells, table: str, *rows: int) -> z3.BoolRef:
    """Return that each of the rows is in the table (always true without live cells)."""
    col = cells.get(f"{table}.{LIVE}")
    return z3.And(*[col[i] == 1 for i in rows] if col else [], _ctx(cells))


def _pairs(k: int) -> list[tuple[int, int]]:
    return [(i, j) for i in range(k) for j in range(i + 1, k)]


def encode_key(c: Key, cells: Cells, k: int) -> z3.BoolRef:
    """Encode a key. A primary key has no null and no two rows agree on it.

    A UNIQUE key (primary=False) follows SQL: two rows conflict only when both have no null.
    """
    t, on = c.table, _on
    if c.primary:
        distinct = [z3.Implies(on(cells, t, i, j), z3.Not(_agree(cells, t, c.attrs, i, j)))
                    for i, j in _pairs(k)]  # fmt: skip
        nn = [z3.Implies(on(cells, t, i), _not_null(cells, t, c.attrs, i)) for i in range(k)]
        return z3.And(*nn, *distinct, _ctx(cells))
    return z3.And(
        *[
            z3.Implies(
                z3.And(
                    on(cells, t, i, j),
                    _not_null(cells, t, c.attrs, i),
                    _not_null(cells, t, c.attrs, j),
                ),
                z3.Not(_agree(cells, t, c.attrs, i, j)),
            )
            for i, j in _pairs(k)
        ],
        _ctx(cells),
    )


def encode_fd(c: FD, cells: Cells, k: int) -> z3.BoolRef:
    """Encode X -> Y: two rows that agree on X also agree on Y."""
    return z3.And(
        *[
            z3.Implies(
                z3.And(_on(cells, c.table, i, j), _agree(cells, c.table, c.lhs, i, j)),
                _agree(cells, c.table, c.rhs, i, j),
            )
            for i, j in _pairs(k)
        ],
        _ctx(cells),
    )


def encode_inclusion(c: Inclusion, cells: Cells, k: int) -> z3.BoolRef:
    """Encode R[A] in S[B]. A row with a null in A satisfies it (SQL MATCH SIMPLE)."""
    ctx, rows = _ctx(cells), []
    for i in range(k):
        src = [_col(cells, c.from_table, a)[i] for a in c.from_attrs]
        has_null = z3.Or(*[v == NULL for v in src], ctx)
        found = z3.Or(
            *[
                z3.And(
                    _on(cells, c.to_table, j),
                    *[
                        s == _col(cells, c.to_table, b)[j]
                        for s, b in zip(src, c.to_attrs, strict=True)
                    ],
                )
                for j in range(k)
            ],
            ctx,
        )
        rows.append(z3.Or(z3.Not(_on(cells, c.from_table, i)), has_null, found))
    return z3.And(*rows, ctx)


def encode_not_null(c: NotNull, cells: Cells, k: int) -> z3.BoolRef:
    """Encode that no row has a null in the attribute."""
    return z3.And(
        *[
            z3.Implies(_on(cells, c.table, i), _col(cells, c.table, c.attr)[i] != NULL)
            for i in range(k)
        ],
        _ctx(cells),
    )


def encode_constraint(c: Constraint, cells: Cells, k: int) -> z3.BoolRef:
    """Encode one constraint over the cells.

    Args:
        c: The constraint.
        cells: The cells of all attributes that c names.
        k: The number of rows per table.

    Returns:
        The formula.
    """
    match c:
        case Key():
            return encode_key(c, cells, k)
        case FD():
            return encode_fd(c, cells, k)
        case Inclusion():
            return encode_inclusion(c, cells, k)
        case NotNull():
            return encode_not_null(c, cells, k)


def encode(
    contract: Contract, k: int, cells: Cells | None = None, ctx: z3.Context | None = None
) -> Encoding:
    """Encode a contract over k rows per table.

    Args:
        contract: The contract.
        k: The number of rows per table.
        cells: Cells to share with another encoding. None makes new cells.
        ctx: The Z3 context of the cells. None takes it from the cells. Give it when there can
            be no cells, for example when no attribute is aligned.

    Returns:
        The cells, the domain formula (every cell is -1 or more), and one formula per
        constraint, so that a check can negate one constraint at a time.
    """
    cells = cells if cells is not None else make_cells(contract.attributes, k)
    domain = z3.And(*[v >= NULL for col in cells.values() for v in col], ctx or _ctx(cells))
    formulas = [(c, encode_constraint(c, cells, k)) for c in contract.constraints()]
    return Encoding(cells=cells, domain=domain, formulas=formulas)
