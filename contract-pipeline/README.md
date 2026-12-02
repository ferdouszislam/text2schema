# text2schema

Turn a plain-language description of a system into a relational schema, and use the Z3 solver to
check it.

CMPUT 664, University of Alberta, Fall 2026. Ferdous Zeaul Islam, Tanzim Hossain Romel.

## The idea in one paragraph

An LLM reads the description and writes a **contract**: the tables and their columns, the keys,
the functional dependencies, the foreign keys and the NOT NULL rules. Plain Python code then
**compiles** the contract to SQL `CREATE TABLE` statements. **Z3** checks that the SQL enforces
the contract. It does this by searching for a small database (up to 3 rows per table) that one
side allows and the other rejects. Such a database is a counterexample. "Too weak" means the SQL
allows data that the contract forbids. "Too strong" means the SQL rejects data that the contract
allows.

## The pipeline (configuration C5, the main system)

```mermaid
flowchart TD
    A[Description text] --> B["Contract call<br/>(LLM, prompts/contract_gepa.txt)"]
    B --> C["compile_contract<br/>(src/t2s/compile.py, no LLM)"]
    C --> D["Z3 two-sided check<br/>(src/t2s/verify/check.py)"]
    D --> E[Schema as SQL DDL]
    E --> F["Scoring against gold<br/>(src/t2s/eval/)"]
```

| Step | What happens | Code |
|---|---|---|
| 1. Contract call | One LLM call returns the contract as JSON | `extract.py` (`contract_call`) |
| 2. Compile | Each key becomes PRIMARY KEY or UNIQUE. An inclusion becomes a FOREIGN KEY only when its target is a key | `compile.py` |
| 3. Check | Z3 compares the SQL with the contract and reports any rule that SQL cannot state | `verify/encode.py`, `verify/check.py` |
| 4. Score | Compare with the gold schema of the item | `eval/metrics.py`, `align.py` |

`loop.py` runs one item through these steps (`_run_c5`).

An optional fifth step proves normal forms for the contract and sends problems back to the
model (`nf_loop.py`, with the Z3 verifier of Ferdous Islam in `third_party/`).

More detail, with one item followed through every step: [docs/PIPELINE.md](docs/PIPELINE.md).
How schemas are scored: [docs/EVALUATION.md](docs/EVALUATION.md).
Every experiment script: [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md).

## Configurations

Each configuration is one YAML file in `configs/`.

| Name | What it does | Config |
|---|---|---|
| C1 | The LLM writes the schema once. No check | `c1.yaml` |
| C2 | The LLM writes a schema and a contract. Z3 checks the schema against the contract, and the counterexamples go back to the LLM for up to 4 rounds. F1, F2 and F3 set how much feedback the LLM gets | `c2_f*.yaml` |
| C3 | Same as C2, with the gold contract. This is an upper bound, not a real system | `c3.yaml` |
| C4 | Bernstein 3NF synthesis from the contract (classic algorithm, no LLM loop) | `c4.yaml`, `c4plus.yaml` |
| C5 | Contract, compile, check (the pipeline above) | `c5_base.yaml`, `c5_gepa.yaml`, `c5_stack.yaml` |

`c5_gepa.yaml` is the frozen main system. Its prompt was tuned with DSPy GEPA (`scripts/t29_gepa.py`).

## Where to start reading

Read these files in this order. Together they hold the whole C5 path.

1. `src/t2s/model.py`: the data types: `Schema`, `Contract`, `Key`, `Inclusion`, `NotNull`, and the check results.
2. `src/t2s/extract.py`: how the LLM writes the contract, and how its JSON is parsed.
3. `src/t2s/compile.py`: contract to schema.
4. `src/t2s/verify/encode.py` and `src/t2s/verify/check.py`: the Z3 encoding and the two-sided check.
5. `src/t2s/loop.py`: how one item runs, for every configuration.
6. `src/t2s/run.py` and `src/t2s/cli.py`: how a run over the dataset is started and stored.

## Code map

```
src/t2s/
  model.py          data types (Pydantic)
  extract.py        LLM calls that write a schema or a contract
  compile.py        contract -> schema (C5)
  verify/           Z3 encoding and the two-sided check; exact.py decides it for any table size
  nf_loop.py        normal-form verification of a contract with a guarded revision loop
  nfverify.py       the only door to the third-party verifier in third_party/
  normal.py         our Z3 repair to BCNF or 3NF (moves columns); nf_check.py is its Z3 check
  fds.py            FDs that a model lists, the name filter and the evidence gate
  loop.py           one item through C1-C5; the C2 refinement loop
  feedback.py       turns counterexamples into feedback text (F1-F3)
  baselines/        Bernstein 3NF synthesis (C4)
  align.py          matches generated columns to gold columns (names, then bge-m3 embeddings)
  gold.py           gold contract from the gold DDL
  ddl.py            SQL text <-> Schema
  eval/             metrics, the RSchema paper metric, the requirement check, results tables,
                    calibrate.py (judged pass corrected with a person's labels)
  llm.py            LLM client: disk cache, retries, call log
  run.py, store.py  run a configuration; store results in results/runs.db
  dashboard/        Streamlit dashboard and pipeline studio
  agents/           LangGraph and edit-agent variants of the C2 loop (explorations)
scripts/            one script per experiment, named tNN_*.py (see docs/EXPERIMENTS.md)
scripts/archive/    early and dead-end experiments, kept so that their numbers can be made again
third_party/        the normal-form verifier of Ferdous Islam, copied with no change (MIT)
docs/               the pipeline step by step, the evaluation, the list of experiments
lean/               Lean proofs about the compiler
prompts/            every prompt, as plain text files
configs/            run configurations; tune/ and heldout/ hold variants per split
tests/              unit tests (no LLM calls)
results/            run outputs; results/summaries/ holds the reported tables
data/               RSchema (not in git; made by `t2s prepare`) and audit labels
```

## Data and splits

- **Dataset.** We use RSchema (381 items), from the [LLM4DBdesign repository](https://github.com/hnuGraph/LLM4DBdesign).
- **Splits.** A fixed seed (664) splits the items into 100 **tuning** items and 281 **held-out** items.
- **Protocol.** We change things only on the tuning split. A variant is frozen and committed, and only then is it run once on the held-out split.

## Metrics

| Metric | Meaning |
|---|---|
| Judged pass | A frozen rubric judge (gemma-4-31b, 5 votes) finds no missing table, no missing column and no wrong rule. A model decides; no person has checked it yet |
| Share of correct schemas (planned headline) | Judged pass corrected with a person's labels on 100 items, with an interval (`scripts/t102_calibrate.py`). It waits for the labels |
| Strict | The schema matches gold on every rule. This is a lower bound, because a correct design with a different layout fails |
| no_nn | Strict, with NOT NULL rules left out |
| Attribute F1, table accuracy | The metrics of the RSchema paper, reimplemented, for comparison |

## Results (held-out, 281 items)

| System | Judged pass | Strict |
|---|---|---|
| C5-GEPA (frozen) | 0.758 | 0.178 |
| C5-GEPA with repairs (stack2) | 0.776 (p = 0.18) | 0.167 |
| C5-base (seed prompt) | 0.790 (p = 0.24) | 0.146 |
| Upper bound: two questions answered from gold (T83) | 0.822 (p = 0.004) | |

Source files: `results/summaries/t72_loop_base_test.md`, `t72_loop_stack2_test.md`,
`t55_score_*.md`, `t83_oracle_test.md`.

Later results, all on the 100 tuning items unless a row says held-out (judged pass):

| System | Judged pass | Source |
|---|---|---|
| C5-GEPA (stored) | 0.750 | `t72_loop_base.md` |
| C5-GEPA with normal-form verification and a guarded revision loop | 0.760 (lost 0, gained 1) | `t100_combined_v2.md` |
| The pipeline of Ferdous Islam, as written (no foreign keys) | 0.130 | `t96_teammate.md` |
| The same, with foreign keys asked for in its table prompt | 0.560 | `t99_teammate_fk.md` |
| C5-GEPA on the cleaned gold, held-out (275 items) | 0.764 | `t98_cleaned_gold.md` |

Negative results that the paper reports: no automatic answerer replaces the gold-answering user
of T83 (T82, T88); the FDs that a model lists are mostly false (4 of 60 in hand labels, T93), so
the Z3 normal-form repair changes designs without a gain (T91, T92).

## Lean proofs (T87)

`lean/` holds a Lean 4 model of the rule semantics and of `compile_contract`, with proofs
(core Lean only, no Mathlib):

- **Sound:** every database that meets the contract meets every rule the compiled DDL states
  (`compile_sound`), so the DDL is never too strong.
- **Complete for keys and NOT NULL:** the DDL states every key and NOT NULL of the contract
  (`compile_complete_unique`, `compile_complete_primary`, `compile_complete_nn`).
- **The bug it found:** the rule before T87 made an FD that covers its table UNIQUE. That is
  not sound when rows can repeat, and Lean checks the counterexample (`old_compile_adds_a_rule`).

`scripts/t87_lean_diff.py` runs the Lean compiler on all 11,915 stored contracts and checks that it
gives the same rules as the Python one.

```bash
cd lean && lake build          # checks every proof and builds the Lean compiler
```

## Experiment scripts

Each experiment has a task id (T01 to T102). Its script is `scripts/tNN_*.py` (or
`scripts/archive/tNN_*.py`), and its output is `results/summaries/tNN_*.md`.
[docs/EXPERIMENTS.md](docs/EXPERIMENTS.md) lists them all. The docstring at the top of each script says what it tests and how
to run it. The commit message for each task gives the result.

## Run it

```bash
uv sync                                             # install
source scripts/env.sh                               # sets ALEPH_API_KEY from the macOS Keychain
uv run pytest                                       # unit tests, no LLM calls
uv run t2s prepare                                  # download and process RSchema into data/
uv run t2s run --config configs/c5_gepa.yaml --limit 3   # a small C5 run
uv run t2s score results/<run>.json                 # score a finished run against gold
uv run t2s studio                                   # step through C5 on one item in the browser
```

To run an experiment script:

```bash
source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t72_loop.py base
```

LLM answers are cached on disk, so a script you run again uses the cache and costs nothing.

## Rules for changes

- Every reported number must come from a committed script.
- Never print or log the API key. `scripts/env.sh` is the only place it comes from.
- Before a commit, `ruff`, `mypy --strict` and the secrets scan must pass. They run as pre-commit hooks.
- Do not edit the files in `third_party/`. Import them only through `src/t2s/nfverify.py`.
- After you add or move a script, run `uv run python scripts/make_experiments_index.py`.
- Commit messages start with the task id, for example `T84: ...`.
