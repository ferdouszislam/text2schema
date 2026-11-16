"""Two-sided check of a schema against a contract (brief section 4.7, paper section 3.5).

Too weak: for each c in the contract, solve S and not c. A model is an instance that the
schema accepts and the contract rejects. Too strong: for each s in the schema, solve C and
not s. A model is an instance that the contract accepts and the schema rejects.
"""

import time

import z3

from t2s import log, store, tracing
from t2s.model import (
    Attribute,
    CheckResult,
    Constraint,
    Contract,
    Direction,
    Instance,
    Schema,
    Violation,
)
from t2s.verify.encode import LIVE, Cells, Encoding, encode, make_cells

_log = log.get("check")


def _instance(model: z3.ModelRef, cells: Cells, k: int) -> Instance:
    rows: dict[str, list[dict[str, int]]] = {}
    tables: dict[str, list[str]] = {}
    for qname in cells:
        table, attr = qname.split(".", 1)
        tables.setdefault(table, []).append(attr)
    for table, attrs in tables.items():
        rows[table] = [
            {
                a: model.eval(cells[f"{table}.{a}"][i], model_completion=True).as_long()
                for a in attrs
            }
            for i in range(k)
        ]
        if LIVE in attrs:  # keep only the rows that are in the table, without the live cell
            rows[table] = [{a: v for a, v in r.items() if a != LIVE}
                           for r in rows[table] if r[LIVE] == 1]  # fmt: skip
    return Instance(rows=rows)


def _query(
    solver: z3.Solver, base: Encoding, other: Encoding, direction: Direction, k: int
) -> tuple[list[Violation], int]:
    violations: list[Violation] = []
    timeouts = 0
    solver.push()
    solver.add(base.formula())
    for c, f in other.formulas:
        solver.push()
        solver.add(z3.Not(f))
        start = time.monotonic()
        result = solver.check()
        elapsed = time.monotonic() - start
        _record(direction, c, str(result), elapsed)
        if result == z3.sat:
            inst = _instance(solver.model(), base.cells, k)
            violations.append(Violation(direction=direction, constraint=c, instance=inst))
        elif result == z3.unknown:
            timeouts += 1
            _log.warning("solver_timeout", direction=direction, reason=solver.reason_unknown())
        solver.pop()
    solver.pop()
    return violations, timeouts


def _record(direction: str, c: Constraint, result: str, elapsed: float) -> None:
    _log.debug("solver_query", direction=direction, constraint=c.model_dump(), result=result)
    store.record(
        "solver_queries",
        {"direction": direction, "constraint_type": type(c).__name__,
         "constraint_json": c.model_dump(), "result": result, "time_s": elapsed},
    )  # fmt: skip


def _union(a: list[Attribute], b: list[Attribute]) -> list[Attribute]:
    seen = {x.qname for x in a}
    return a + [x for x in b if x.qname not in seen]


def check_contracts(
    implementation: Contract, specification: Contract, k: int, timeout_s: float, live: bool = False
) -> CheckResult:
    """Run the two-sided check between two contracts over the same attributes.

    Args:
        implementation: The constraints of the schema, from Schema.as_contract().
        specification: The contract.
        k: The number of rows per table.
        timeout_s: The timeout per solver query.
        live: A table has 0 to k rows (T85). False: exactly k rows, as in all runs before T85.

    Returns:
        One violation per satisfiable query, the total solver time, and the timeout count.
    """
    with tracing.tracer().start_as_current_span("solver_check") as span:
        start = time.monotonic()
        # A new context per check: threads do not share Z3 state, and a model (the counterexample
        # data in F3 feedback) depends only on the two contracts, not on earlier checks.
        ctx = z3.Context()
        attrs = _union(implementation.attributes, specification.attributes)
        cells = make_cells(attrs, k, ctx, live)
        s_enc, c_enc = encode(implementation, k, cells, ctx), encode(specification, k, cells, ctx)
        solver = z3.SolverFor("QF_LIA", ctx=ctx)
        solver.set("timeout", int(timeout_s * 1000))
        weak, t1 = _query(solver, s_enc, c_enc, "too_weak", k)
        strong, t2 = _query(solver, c_enc, s_enc, "too_strong", k)
        elapsed = time.monotonic() - start
        span.set_attributes({"solver_time_s": elapsed, "violations": len(weak) + len(strong)})
    return CheckResult(violations=weak + strong, solver_time_s=elapsed, bound_k=k, timeouts=t1 + t2)


def check(schema: Schema, contract: Contract, k: int, timeout_s: float = 10.0) -> CheckResult:
    """Check a schema against a contract in both directions.

    Args:
        schema: The generated schema.
        contract: The contract over the same attribute names.
        k: The number of rows per table.
        timeout_s: The timeout per solver query.

    Returns:
        The check result. No violations and no timeouts means pass at bound k.
    """
    return check_contracts(schema.as_contract(), contract, k, timeout_s)
