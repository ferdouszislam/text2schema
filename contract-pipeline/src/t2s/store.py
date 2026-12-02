"""Run store: one SQLite file, results/runs.db, as the query layer (brief section 2.2)."""

import json
import sqlite3
import threading
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from t2s.errors import T2SError

_COMMON = "run_id TEXT NOT NULL, git_hash TEXT NOT NULL"
_TABLES = {
    "runs": "run_id TEXT PRIMARY KEY, git_hash TEXT NOT NULL, tag TEXT, name TEXT, "
    "configuration TEXT, feedback_level TEXT, model TEXT, config_json TEXT, "
    "started_at REAL, finished_at REAL, status TEXT",
    "items": f"{_COMMON}, item_id TEXT NOT NULL, status TEXT, rounds INTEGER, error TEXT, "
    "description TEXT, gold_ddl TEXT, final_ddl TEXT, tokens_in INTEGER, tokens_out INTEGER, "
    "cost REAL, llm_latency_s REAL, solver_time_s REAL, duration_s REAL, retries INTEGER, "
    "timeouts INTEGER, metrics_json TEXT, PRIMARY KEY (run_id, item_id)",
    "rounds": f"{_COMMON}, item_id TEXT NOT NULL, idx INTEGER NOT NULL, prompt_version TEXT, "
    "prompt TEXT, response TEXT, ddl TEXT, feedback TEXT, passed INTEGER, error TEXT, "
    "n_too_weak INTEGER, n_too_strong INTEGER, solver_time_s REAL, llm_latency_s REAL, "
    "tokens_in INTEGER, tokens_out INTEGER, cost REAL, retries INTEGER, timeouts INTEGER, "
    "n_tables INTEGER, n_attrs INTEGER, n_keys INTEGER, n_fks INTEGER, request_json TEXT",
    "llm_calls": f"{_COMMON}, item_id TEXT, round INTEGER, purpose TEXT, model TEXT, "
    "prompt_version TEXT, cached INTEGER, outcome TEXT, latency_s REAL, tokens_in INTEGER, "
    "tokens_out INTEGER, retries INTEGER, request_json TEXT",
    "solver_queries": f"{_COMMON}, item_id TEXT, round INTEGER, direction TEXT, "
    "constraint_type TEXT, constraint_json TEXT, result TEXT, time_s REAL",
    "violations": f"{_COMMON}, item_id TEXT, round INTEGER, direction TEXT, "
    "constraint_type TEXT, constraint_json TEXT, instance_json TEXT",
}


class StoreError(T2SError):
    """The run store cannot be read or written."""


class RunStore:
    """Write and read rows in runs.db."""

    def __init__(self, path: Path) -> None:
        """Open the database and create the tables when they do not exist.

        Args:
            path: The SQLite file.

        Raises:
            StoreError: The file cannot be opened.
        """
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = sqlite3.connect(path, check_same_thread=False, timeout=30)
            self.conn.execute("PRAGMA journal_mode = WAL")
            self.lock = threading.Lock()
            for name, cols in _TABLES.items():
                self.conn.execute(f"CREATE TABLE IF NOT EXISTS {name} ({cols})")
            self.conn.commit()
        except (OSError, sqlite3.Error) as e:
            raise StoreError(f"cannot open run store {path}: {e}") from e

    def insert(self, table: str, row: dict[str, Any], replace: bool = False) -> None:
        """Insert one row. Dict and list values are stored as JSON text.

        Args:
            table: The table name.
            row: Column names to values.
            replace: Replace a row with the same primary key.

        Raises:
            StoreError: The insert fails.
        """
        if table not in _TABLES:
            raise StoreError(f"unknown table {table}")
        vals = [json.dumps(v) if isinstance(v, dict | list) else v for v in row.values()]
        verb = "INSERT OR REPLACE" if replace else "INSERT"
        sql = f"{verb} INTO {table} ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})"
        try:
            with self.lock:
                self.conn.execute(sql, vals)
                self.conn.commit()
        except sqlite3.Error as e:
            raise StoreError(f"cannot insert into {table}: {e}") from e

    def done_items(self, run_id: str) -> set[str]:
        """Return the IDs of the items that a run completed. An item with an error is not done."""
        cur = self.conn.execute(
            "SELECT item_id FROM items WHERE run_id = ? AND status IS NOT 'error'", (run_id,)
        )
        return {r[0] for r in cur}

    def clear_partial(self, run_id: str) -> None:
        """Delete the rows of items that the run did not complete, so a rerun retries them."""
        self.conn.execute("DELETE FROM items WHERE run_id = ? AND status = 'error'", (run_id,))
        for t in ("rounds", "llm_calls", "solver_queries", "violations"):
            self.conn.execute(
                f"DELETE FROM {t} WHERE run_id = ? AND item_id NOT IN "
                "(SELECT item_id FROM items WHERE run_id = ?)",
                (run_id, run_id),
            )
        self.conn.commit()


@dataclass
class Context:
    """The store and position that call records attach to."""

    store: RunStore
    run_id: str
    git_hash: str
    item_id: str | None = None
    round: int | None = None


current: ContextVar[Context | None] = ContextVar("t2s_store_context", default=None)


def record(table: str, row: dict[str, Any]) -> None:
    """Write a row for the current item and round. Do nothing when no run is active.

    Args:
        table: The table name, for example llm_calls or solver_queries.
        row: The columns other than run_id, git_hash, item_id, and round.
    """
    ctx = current.get()
    if ctx is None:
        return
    base = {"run_id": ctx.run_id, "git_hash": ctx.git_hash}
    ctx.store.insert(table, {**base, "item_id": ctx.item_id, "round": ctx.round, **row})
