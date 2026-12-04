"""Dispute channel for the refinement loop (tuning candidate "no loosening without proof").

The feedback numbers each violation (R1, R2, ...). In its revision, the model can answer
with a JSON block:
- "keep": a too-strong rule that the requirements support. The rule joins the contract.
- "dispute": a too-weak rule that the requirements contradict. The rule leaves the contract.
Each entry needs a quote that occurs in the requirements text, else it has no effect. So the
loop does not force the schema to fit a contract that the text shows to be wrong.
"""

import json
import re
from dataclasses import dataclass, field
from typing import Any

from t2s.model import Constraint, Contract, Violation, constraint_refs

_JSON = re.compile(r"```json\s*\n(.*?)```", re.S | re.I)
_WORD = re.compile(r"[^a-z0-9]+")
MIN_QUOTE_WORDS = 2


def _norm(text: str) -> str:
    return " ".join(_WORD.sub(" ", text.lower()).split())


def quote_ok(quote: Any, description: str) -> bool:
    """Return True when the quote has 2 or more words and occurs in the description.

    Case, punctuation, and spaces do not count.
    """
    if not isinstance(quote, str):
        return False
    q = _norm(quote)
    return len(q.split()) >= MIN_QUOTE_WORDS and q in _norm(description)


def parse_answer(text: str) -> dict[str, list[dict[str, Any]]]:
    """Return the keep and dispute entries of the first JSON block. Bad input gives none."""
    m = _JSON.search(text)
    try:
        data = json.loads(m.group(1)) if m else {}
    except json.JSONDecodeError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    return {k: [e for e in data.get(k, []) if isinstance(e, dict)] for k in ("keep", "dispute")}


@dataclass
class Amendments:
    """The contract changes that the model proved with quotes, in generated names."""

    add: list[Constraint] = field(default_factory=list)
    drop: list[Constraint] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def take_notes(self) -> list[str]:
        """Return and clear the log lines of the last update."""
        out, self.notes = self.notes, []
        return out

    def update(self, text: str, violations: list[Violation], description: str) -> list[str]:
        """Apply the keep and dispute entries of a revision answer.

        Args:
            text: The revision response.
            violations: The violations that the feedback numbered R1, R2, ...
            description: The requirements text, for the quote check.

        Returns:
            One log line per entry, accepted or not.
        """
        lines = []
        for kind, direction, target in (("keep", "too_strong", self.add),
                                         ("dispute", "too_weak", self.drop)):  # fmt: skip
            for e in parse_answer(text)[kind]:
                n = e.get("rule")
                v = violations[n - 1] if isinstance(n, int) and 0 < n <= len(violations) else None
                ok = (
                    v is not None
                    and v.direction == direction
                    and quote_ok(e.get("quote"), description)
                )
                if ok and v is not None and v.constraint not in target:
                    target.append(v.constraint)
                lines.append(f"dispute channel: {kind} R{n} {'accepted' if ok else 'rejected'}")
        self.notes += lines
        return lines

    def apply(self, spec: Contract) -> Contract:
        """Return the contract with the kept rules added and the disputed rules removed."""
        known = {a.qname for a in spec.attributes}
        cs = [c for c in spec.constraints() if c not in self.drop]
        cs += [c for c in self.add if c not in cs and set(constraint_refs(c)) <= known]
        by = {f: [c for c in cs if type(c).__name__ == t]
              for f, t in (("keys", "Key"), ("fds", "FD"), ("inclusions", "Inclusion"),
                           ("not_nulls", "NotNull"))}  # fmt: skip
        return Contract(attributes=spec.attributes, source=spec.source, **by)
