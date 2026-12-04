"""Score an LLM contract against the gold schema by entailment, with feedback text.

The gold contract is renamed to the LLM names (the same alignment that scoring uses). Z3
then checks both directions on the matched attributes. A missing rule is a gold rule that
the LLM contract does not imply. An extra rule is an LLM rule, FDs included, that the gold
contract does not imply. This counts meaning, not spelling: an FD email -> user_id is an
extra key claim, and a key that gold implies is not an error. NotNull is left out, like
gold_pass_no_nn, because gold NOT NULL is partial.
"""

from collections.abc import Callable
from dataclasses import dataclass, field

from t2s.align import align, project_with_drops, restrict
from t2s.feedback import rule
from t2s.gold import gold_contract
from t2s.loop import contract_tables
from t2s.model import Contract, NotNull, Schema
from t2s.verify.check import check_contracts

Embed = Callable[[list[str]], list[list[float]]]


@dataclass
class ContractScore:
    """The result of one contract against one gold schema."""

    passed: bool  # no missing or extra rule (NotNull left out) and no gold attribute missing
    graded: float  # 1 - errors / checked rules, times the gold attribute coverage
    coverage: float
    missing: list[str] = field(default_factory=list)
    extra: list[str] = field(default_factory=list)
    unmatched: list[str] = field(default_factory=list)

    @property
    def score(self) -> float:
        """Return the optimizer score: half graded, half all-rules-right times coverage squared.

        On the cached tuning runs (T28) it ranks contract prompts like the full pipeline does
        (Spearman 0.91) and separates passing from failing items (AUC 0.84). The coverage
        factor stops a contract from scoring by leaving out columns that hide its errors.
        """
        rules_right = float(not self.missing and not self.extra)
        return 0.5 * self.graded + 0.5 * rules_right * self.coverage**2

    def feedback(self) -> str:
        """Return the errors as text for a prompt optimizer."""
        if self.passed:
            return "Correct: the contract states the same rules as the reference."
        parts = [f"Missing rule (the reference states it): {m}" for m in self.missing]
        parts += [f"Extra rule (the reference allows data that breaks it): {e}" for e in self.extra]
        if self.unmatched:
            parts.append("Reference columns with no match: " + ", ".join(self.unmatched[:10]))
        return "\n".join(parts)


def score_contract(
    contract: Contract, gold: Schema, embed: Embed | None, k: int = 3, timeout_s: float = 10.0
) -> ContractScore:
    """Return the entailment score of contract against the gold schema."""
    gen = contract_tables(contract)
    al = align(gen, gold, embed)
    spec, _ = project_with_drops(gold_contract(gold), al, gen)
    impl, _ = restrict(contract, {p for p, _ in al.pairs})
    res = check_contracts(impl, spec, k, timeout_s)
    errs = [v for v in res.violations if not isinstance(v.constraint, NotNull)]
    n = sum(not isinstance(c, NotNull) for c in [*spec.constraints(), *impl.constraints()])
    n_gold = len(gold.attributes())
    coverage = (n_gold - len(al.missing)) / n_gold if n_gold else 1.0
    graded = (1 - len(errs) / n if n else 1.0) * coverage
    return ContractScore(
        passed=not errs and res.timeouts == 0 and not al.missing,
        graded=graded,
        coverage=coverage,
        missing=[rule(v.constraint) for v in errs if v.direction == "too_weak"],
        extra=[rule(v.constraint) for v in errs if v.direction == "too_strong"],
        unmatched=al.missing,
    )
