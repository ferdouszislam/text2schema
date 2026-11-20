"""Counterexample judge for the refinement loop (exploration E).

The two-sided check gives one small instance per violation. A judge model, which is not the
model that wrote the schema, reads the requirements and the instance and says if the text
allows the data. The answer decides which side is wrong:
- too weak (the schema allows the data, the contract forbids it): allowed data means that the
  contract rule is wrong, so the rule leaves the contract.
- too strong (the contract allows the data, the schema forbids it): forbidden data means that
  the schema rule is right, so the rule joins the contract.
Other answers change nothing, and the violation goes to the feedback as before.
"""

import re
from pathlib import Path
from typing import Protocol

from t2s.dispute import Amendments
from t2s.feedback import rule, table_text, tables_of
from t2s.llm import LLMResponse, load_prompt
from t2s.model import Violation

_VERDICT = re.compile(r"\b(ALLOWED|FORBIDDEN)\b")


class Client(Protocol):
    """The part of LLMClient that the judge uses."""

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        """Return the completion for a prompt."""
        ...


def verdict(text: str) -> str | None:
    """Return the last ALLOWED or FORBIDDEN in a response, or None when it has none."""
    found = _VERDICT.findall(text)
    return found[-1] if found else None


def quoted(text: str, quote: str) -> bool:
    """Return True when the quote has 3 or more words and is in the text word for word.

    Case, punctuation and spacing are ignored. This is the evidence gate: an answer of a
    model counts only when the text has the words that the model gives as its reason.
    """
    words = re.findall(r"\w+", quote.lower())
    return (
        len(words) >= 3
        and f" {' '.join(words)} " in f" {' '.join(re.findall(r'\w+', text.lower()))} "
    )


def judge(
    violations: list[Violation], description: str, client: Client, prompts: Path, limit: int
) -> Amendments:
    """Ask the judge about the first violations and return the contract changes.

    Args:
        violations: The violations of one check.
        description: The requirements text.
        client: The LLM client. The purpose judge selects the judge model.
        prompts: The prompt directory.
        limit: The maximum number of judge calls.

    Returns:
        The rules to add to and drop from the contract, with one note per call.
    """
    version, template = load_prompt(prompts / "judge.txt")
    out = Amendments()
    # ponytail: first `limit` violations only; rank by type if the cap cuts useful ones
    for v in violations[:limit]:
        data = "\n\n".join(table_text(v.instance, t) for t in tables_of(v.constraint))
        prompt = template.format(description=description, data=data)
        said = verdict(client.complete(prompt, version, "judge").content)
        if v.direction == "too_weak" and said == "ALLOWED":
            out.drop.append(v.constraint)
        elif v.direction == "too_strong" and said == "FORBIDDEN":
            out.add.append(v.constraint)
        out.notes.append(f"judge: {v.direction} {rule(v.constraint)} -> {said}")
    return out
