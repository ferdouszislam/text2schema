"""T41: GEPA prompt alone and with few-shot, each with and without the event-key rule.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t41_stack.py [split]
split "tune" (default) or "heldout". GEPA trained on 50 tuning items and selected on the
other 50, so tuning numbers are optimistic; only held-out numbers are a fair test. Few-shot
examples always come from the tuning split (leave one out on tuning).
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t35_fewshot
from t30_compile_contract import EMBED
from t35_fewshot import ITEMS as TUNE
from t35_fewshot import example, neighbours, scores
from t40_event_key import event_keys

from t2s.config import load_settings
from t2s.data import rschema
from t2s.errors import LLMError, LLMResponseError
from t2s.extract import parse_json, validate_contract
from t2s.llm import LLMClient, load_prompt
from t2s.model import Contract
from t2s.run import select_items

SPLIT = sys.argv[1] if len(sys.argv) > 1 else "tune"
S = load_settings(split=SPLIT)
ITEMS = select_items(rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl"), S)
CLIENT = LLMClient(S)
PROMPTS = {"gepa": load_prompt(Path("prompts/contract_gepa.txt")),
           "gepa + few-shot": load_prompt(Path("prompts/contract_gepa_fewshot.txt")),
           "base prompt": load_prompt(Path("prompts/contract.txt")),
           "base + few-shot": load_prompt(Path("prompts/contract_fewshot.txt"))}  # fmt: skip


def _vecs(texts: list[str]) -> list[list[float]]:
    return [v for k in range(0, len(texts), 32) for v in EMBED(texts[k : k + 32])]


def examples(i: int, pool: list[list[float]], q: list[list[float]]) -> str:
    idx = neighbours(pool, i) if SPLIT == "tune" else neighbours([*pool, q[i]], len(pool))
    return "\n\n----\n\n".join(example(j) for j in idx)


def one(name: str, i: int, pool: list[list[float]], q: list[list[float]]) -> Contract | None:
    version, template = PROMPTS[name]
    kw = {"examples": examples(i, pool, q)} if "few-shot" in name else {}
    try:
        r = CLIENT.complete(template.format(description=ITEMS[i].description, **kw), version,
                            "contract")  # fmt: skip
        return validate_contract(parse_json(r.content))[0]
    except (LLMError, LLMResponseError, KeyError, TypeError, ValueError):
        return None


def main() -> None:
    t35_fewshot.ITEMS = ITEMS  # scores() reads gold from this list
    pool = _vecs([it.description for it in TUNE])
    q = pool if SPLIT == "tune" else _vecs([it.description for it in ITEMS])
    names = list(PROMPTS) if SPLIT == "heldout" else ["gepa", "gepa + few-shot"]
    lines = [f"# T41 GEPA and few-shot stack ({SPLIT}, compiled, {len(ITEMS)} items)", "",
             "| contracts | no_nn name | full name | no_nn content | full content | T28 score |",
             "|---|---|---|---|---|---|"]  # fmt: skip
    keep = {}
    for name in names:
        with ThreadPoolExecutor(4) as ex:
            cs = list(ex.map(lambda i, n=name: one(n, i, pool, q), range(len(ITEMS))))
        keep[name] = [c.model_dump() if c else None for c in cs]
        for tag, fix in (("", False), (" + event keys", True)):
            s = [scores(event_keys(c) if fix and c else c, i) for i, c in enumerate(cs)]
            means = [sum(r[j] for r in s) / len(s) for j in range(5)]
            lines.append(f"| {name}{tag} | " + " | ".join(f"{x:.3f}" for x in means) + " |")
        lines.append(f"| ({name}: {sum(c is None for c in cs)} failed) | | | | | |")
    Path(f"results/t41_contracts_{SPLIT}.json").write_text(json.dumps(keep))
    Path(f"results/summaries/t41_stack_{SPLIT}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
