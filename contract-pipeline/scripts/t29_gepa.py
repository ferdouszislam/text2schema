"""T29: optimize the contract instruction with DSPy GEPA. The Z3 contract metric gives the
score and the feedback text.

Run: source scripts/env.sh && uv run --group opt python scripts/t29_gepa.py --reasoning medium
Writes prompts/contract_gepa.txt (the best instruction as a pipeline prompt) and results/gepa/.
Only the tuning split is used: 50 items to train on, 50 to select the best candidate.
Every LLM call goes through LLMClient, so the key handling, cache, and llm_calls log are ours.
"""

import argparse
import random
import re
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any

import dspy

from t2s import log
from t2s.config import load_settings
from t2s.data import rschema
from t2s.errors import LLMResponseError
from t2s.eval.contract_score import score_contract
from t2s.extract import parse_json, validate_contract
from t2s.llm import LLMClient
from t2s.run import select_items

SEED_PROMPT = Path("prompts/contract.txt")
OUT = Path("prompts/contract_gepa.txt")


class GatewayLM(dspy.BaseLM):  # type: ignore[misc]
    """A DSPy LM that sends each call through LLMClient with one purpose label."""

    def __init__(self, client: LLMClient, purpose: str) -> None:
        super().__init__(model=f"t2s/{purpose}", cache=False)
        self.client, self.purpose = client, purpose

    def forward(self, prompt: str | None = None, messages: list[dict[str, Any]] | None = None,
                **kwargs: Any) -> NS:  # fmt: skip
        text = prompt or "\n\n".join(str(m["content"]) for m in messages or [])
        r = self.client.complete(text, "dspy-v1", self.purpose)
        usage = {"prompt_tokens": r.tokens_in, "completion_tokens": r.tokens_out,
                 "total_tokens": r.tokens_in + r.tokens_out}  # fmt: skip
        choice = NS(message=NS(content=r.content, tool_calls=None), finish_reason="stop")
        return NS(choices=[choice], usage=usage, model=self.client.s.model)


class RawAdapter(dspy.Adapter):  # type: ignore[misc]
    """One user message: the instruction, then the requirements. The answer is kept as is.

    The pipeline prompt that OUT holds is the same text, so the optimized prompt and the
    pipeline prompt do not differ.
    """

    def format(self, signature: Any, demos: Any, inputs: dict[str, Any]) -> list[dict[str, str]]:
        return [{"role": "user", "content": render(signature.instructions, inputs["description"])}]

    def parse(self, signature: Any, completion: str) -> dict[str, str]:
        return {"contract_json": completion}


def render(instruction: str, description: str) -> str:
    return f"{instruction}\n\nRequirements:\n{description}"


def seed_instruction() -> str:
    """Return the base contract prompt without its version line and requirements block."""
    body = SEED_PROMPT.read_text().split("\n", 1)[1]
    body = re.sub(r"\nRequirements:\n\{description\}\n", "", body)
    return body.replace("{{", "{").replace("}}", "}").strip()


class Contract(dspy.Signature):  # type: ignore[misc]
    """(The instruction is set from the seed prompt.)"""

    description: str = dspy.InputField()
    contract_json: str = dspy.OutputField()


EMBED = None  # set in main


def metric(gold: Any, pred: Any, trace: Any = None, pred_name: Any = None,
           pred_trace: Any = None) -> Any:  # fmt: skip
    """Score one answer with the Z3 contract metric. GEPA reads the feedback text."""
    try:
        c, _ = validate_contract(parse_json(pred.contract_json))
    except (LLMResponseError, KeyError, TypeError, ValueError):
        return dspy.Prediction(score=0.0, feedback="The answer is not one valid JSON contract.")
    s = score_contract(c, gold.gold_schema, EMBED)
    return dspy.Prediction(score=s.score, feedback=s.feedback())


def examples() -> tuple[list[Any], list[Any]]:
    s = load_settings(split="tune")
    items = select_items(rschema.read_processed(s.data_dir / "processed" / "rschema.jsonl"), s)
    ex = [dspy.Example(description=i.description, gold_schema=i.gold_schema, item_id=i.item_id)
          .with_inputs("description") for i in items]  # fmt: skip
    random.Random(664).shuffle(ex)
    return ex[:50], ex[50:]


def export(instruction: str) -> None:
    text = instruction.replace("{", "{{").replace("}", "}}")
    OUT.write_text(f"contract-gepa1\n{render(text, '{description}')}\n")


def main() -> None:
    global EMBED
    ap = argparse.ArgumentParser()
    ap.add_argument("--reasoning", default=None)
    ap.add_argument("--budget", type=int, default=400)
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    log.configure("warning", Path("logs/t29_gepa.log"))
    task = LLMClient(load_settings(contract_reasoning=a.reasoning))
    reflect = LLMClient(load_settings(judge_model="qwen35-122b", judge_reasoning="low"))
    EMBED = task.embed
    dspy.configure(lm=GatewayLM(task, "contract"), adapter=RawAdapter())
    student = dspy.Predict(Contract.with_instructions(seed_instruction()))
    train, val = examples()
    gepa = dspy.GEPA(
        metric=metric,
        max_metric_calls=a.budget,
        reflection_lm=GatewayLM(reflect, "reflect"),
        num_threads=a.threads,
        track_stats=True,
        log_dir="results/gepa",
        seed=664,
    )
    best = gepa.compile(student, trainset=train, valset=val)
    export(best.signature.instructions)
    print("best val score:", max(best.detailed_results.val_aggregate_scores))


if __name__ == "__main__":
    main()
