"""Run one configuration over the dataset (brief sections 2.1 and 2.2).

A run has a run ID. A rerun with the same run ID resumes after the last
completed item and retries the items with an error.
Each completed item goes to runs.db and to results/<run_id>.items.jsonl. The finished run
goes to results/<run_id>.json as a RunRecord.
"""

import json
import random
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from t2s import log, store, tracing
from t2s.config import Settings
from t2s.data import rschema
from t2s.data.rschema import Item
from t2s.ddl import to_ddl
from t2s.llm import LLMClient
from t2s.loop import refine
from t2s.model import ItemRecord, Round, RunRecord, Schema
from t2s.store import RunStore

_log = log.get("run")
Refine = Callable[[Item, Settings, LLMClient], ItemRecord]


def git_info() -> tuple[str, str | None]:
    """Return the git commit hash and the nearest tag, or unknown and None outside git."""
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout
        tag = subprocess.run(
            ["git", "describe", "--tags", "--abbrev=0"], capture_output=True, text=True
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown", None
    return sha.strip(), (tag.stdout.strip() or None) if tag.returncode == 0 else None


def tune_ids(ids: list[str], size: int, seed: int) -> set[str]:
    """Return the item IDs of the tuning split: a seeded random sample of the sorted IDs."""
    return set(random.Random(seed).sample(sorted(ids), min(size, len(ids))))


def select_items(items: list[Item], s: Settings) -> list[Item]:
    """Apply the split, item_ids, and item_limit settings.

    The tuning split is for development of the pipeline. The held-out split is all other
    items, for the final test of a tuned pipeline.
    """
    if s.split != "all":
        tune = tune_ids([i.item_id for i in items], s.split_size, s.split_seed)
        items = [i for i in items if (i.item_id in tune) == (s.split == "tune")]
    if s.item_ids is not None:
        wanted = set(s.item_ids)
        items = [i for i in items if i.item_id in wanted]
    return items[: s.item_limit] if s.item_limit is not None else items


def _size(schema: Schema | None) -> dict[str, int]:
    if schema is None:
        return {"n_tables": 0, "n_attrs": 0, "n_keys": 0, "n_fks": 0}
    return {
        "n_tables": len(schema.tables), "n_attrs": len(schema.attributes()),
        "n_keys": sum(len(t.keys) for t in schema.tables),
        "n_fks": sum(len(t.inclusions) for t in schema.tables),
    }  # fmt: skip


def _round_row(r: Round, cost_per_1k: float) -> dict[str, Any]:
    weak = [v for v in (r.check.violations if r.check else []) if v.direction == "too_weak"]
    n_viol = len(r.check.violations) if r.check else 0
    return {
        "idx": r.index, "prompt_version": r.prompt_version, "prompt": r.prompt,
        "response": r.response, "ddl": to_ddl(r.schema_out) if r.schema_out else None,
        "feedback": r.feedback, "passed": int(r.check.passed) if r.check else None,
        "error": r.error, "n_too_weak": len(weak), "n_too_strong": n_viol - len(weak),
        "solver_time_s": r.check.solver_time_s if r.check else 0.0,
        "tokens_in": r.tokens_in, "tokens_out": r.tokens_out,
        "cost": (r.tokens_in + r.tokens_out) / 1000 * cost_per_1k,
        "timeouts": r.check.timeouts if r.check else 0, "request_json": r.request,
        **_size(r.schema_out),
    }  # fmt: skip


class Runner:
    """Run items in parallel and write every result to the store and the results directory."""

    def __init__(self, s: Settings, client: LLMClient, refine_fn: Refine = refine) -> None:
        """Prepare a run.

        Args:
            s: The settings. run_id None makes a new run ID from the config name and time.
            client: The LLM client.
            refine_fn: The per-item function. Tests replace it.
        """
        self.s, self.client, self.refine_fn = s, client, refine_fn
        self.run_id = s.run_id or f"{s.name}-{time.strftime('%Y%m%d-%H%M%S')}"
        self.git_hash, self.tag = git_info()
        s.results_dir.mkdir(parents=True, exist_ok=True)
        self.store = RunStore(s.results_dir / "runs.db")
        self.items_path = s.results_dir / f"{self.run_id}.items.jsonl"
        self.lock = threading.Lock()
        self.records: list[ItemRecord] = []
        self.stopped = False

    def _base(self) -> dict[str, Any]:
        return {"run_id": self.run_id, "git_hash": self.git_hash}

    def _save(self, item: Item, rec: ItemRecord) -> None:
        cost = self.s.cost_per_1k_tokens
        rows = [_round_row(r, cost) for r in rec.rounds]
        for row in rows:
            self.store.insert("rounds", {**self._base(), "item_id": item.item_id, **row})
        for r in rec.rounds:
            for v in r.check.violations if r.check else []:
                self.store.insert("violations", {
                    **self._base(), "item_id": item.item_id, "round": r.index,
                    "direction": v.direction, "constraint_type": type(v.constraint).__name__,
                    "constraint_json": v.constraint.model_dump(), "instance_json": v.instance.rows,
                })  # fmt: skip
        extra = [rec.extraction] if rec.extraction else []
        tin = sum(r.tokens_in for r in rec.rounds + extra)
        tout = sum(r.tokens_out for r in rec.rounds + extra)
        self.store.insert("items", {
            **self._base(), "item_id": item.item_id, "status": rec.status,
            "rounds": len(rec.rounds), "error": rec.error, "description": item.description,
            "gold_ddl": to_ddl(item.gold_schema),
            "final_ddl": to_ddl(rec.final_schema, native=True) if rec.final_schema else None,
            "tokens_in": tin, "tokens_out": tout, "cost": (tin + tout) / 1000 * cost,
            "solver_time_s": sum(r["solver_time_s"] for r in rows), "duration_s": rec.duration_s,
            "timeouts": sum(r["timeouts"] for r in rows),
        }, replace=True)  # fmt: skip
        with self.lock, self.items_path.open("a", encoding="utf-8") as f:
            f.write(rec.model_dump_json() + "\n")

    def _one(self, item: Item) -> ItemRecord:
        token = store.current.set(
            store.Context(self.store, self.run_id, self.git_hash, item.item_id, 0)
        )
        log.bind(run_id=self.run_id, item_id=item.item_id, round=0)
        try:
            with tracing.tracer().start_as_current_span("item") as span:
                span.set_attribute("item_id", item.item_id)
                rec = self.refine_fn(item, self.s, self.client)
                span.set_attribute("status", rec.status)
            self._save(item, rec)
            return rec
        finally:
            store.current.reset(token)

    def _resume(self, items: list[Item]) -> list[Item]:
        done = self.store.done_items(self.run_id)
        self.store.clear_partial(self.run_id)
        if self.items_path.exists():
            for line in self.items_path.read_text().splitlines():
                rec = ItemRecord.model_validate_json(line)
                seen = {r.item_id for r in self.records}
                if rec.status != "error" and rec.item_id in done and rec.item_id not in seen:
                    self.records.append(rec)
        if done:
            _log.info("run_resumed", completed=len(done))
        return [i for i in items if i.item_id not in done]

    def _progress(self, total: int) -> None:
        n = len(self.records)
        if n % self.s.summary_every and n != total:
            return
        passed = sum(r.status == "pass" for r in self.records)
        errors = sum(r.status == "error" for r in self.records)
        rounds = sum(len(r.rounds) for r in self.records) / max(n, 1)
        line = f"[{self.run_id}] {n}/{total} items | pass {passed / max(n, 1):.0%} | "
        line += f"mean rounds {rounds:.2f} | failures {errors}"
        print(line, file=sys.stderr, flush=True)

    def _should_stop(self) -> bool:
        n = len(self.records)
        if n != self.s.fail_stop_window:
            return False
        rate = sum(r.status == "error" for r in self.records) / n
        if rate <= self.s.fail_stop_rate:
            return False
        _log.error("failure_rate_high", rate=rate, window=n)
        if sys.stdin.isatty():
            answer = input(f"Failure rate {rate:.0%} in the first {n} items. Continue? [y/N] ")
            return answer.strip().lower() != "y"
        return True

    def run(self, items: list[Item]) -> RunRecord:
        """Run all items that this run has not completed, then write the RunRecord.

        Args:
            items: The items to run.

        Returns:
            The run record over all completed items.
        """
        self.store.insert("runs", {
            **self._base(), "tag": self.tag, "name": self.s.name,
            "configuration": self.s.configuration, "feedback_level": self.s.feedback_level,
            "model": self.s.model, "config_json": self.s.public_dump(),
            "started_at": time.time(), "status": "running",
        }, replace=True)  # fmt: skip
        todo = self._resume(items)
        total = len(items)
        with ThreadPoolExecutor(max_workers=self.s.workers) as pool:
            futures: list[Future[ItemRecord]] = [pool.submit(self._one, i) for i in todo]
            for fut in as_completed(futures):
                self.records.append(fut.result())
                self._progress(total)
                if self._should_stop():
                    self.stopped = True
                    for f in futures:
                        f.cancel()
                    break
        return self._finish(total)

    def _finish(self, total: int) -> RunRecord:
        from t2s.eval.summary import run_metrics

        status = "stopped" if self.stopped else "done"
        self.store.conn.execute(
            "UPDATE runs SET finished_at = ?, status = ? WHERE run_id = ?",
            (time.time(), status, self.run_id),
        )
        self.store.conn.commit()
        order = {r.item_id: r for r in self.records}
        record = RunRecord(
            run_id=self.run_id, config=self.s.public_dump(), git_hash=self.git_hash, tag=self.tag,
            items=list(order.values()), metrics=run_metrics(list(order.values()), total),
        )  # fmt: skip
        path = self.s.results_dir / f"{self.run_id}.json"
        path.write_text(record.model_dump_json(indent=1))
        print(f"[{self.run_id}] {status}. Results: {path}", file=sys.stderr)
        return record


def run_config(s: Settings) -> RunRecord:
    """Load the processed dataset and run one configuration.

    Args:
        s: The settings.

    Returns:
        The run record.

    Raises:
        DataError: The processed dataset is missing.
        ConfigError: The API key is not set.
    """
    s.require_api_key()
    log.configure("info", Path("logs") / "t2s.jsonl")
    tracing.configure(Path("logs") / "spans.jsonl")
    items = select_items(rschema.read_processed(s.data_dir / "processed" / "rschema.jsonl"), s)
    runner = Runner(s, LLMClient(s))
    _log.info("run_started", run_id=runner.run_id, items=len(items))
    return runner.run(items)


def dump(record: RunRecord) -> str:
    """Return the metrics of a run record as pretty JSON."""
    return json.dumps(record.metrics, indent=1)
