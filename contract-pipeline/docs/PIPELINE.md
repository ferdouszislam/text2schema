# The pipeline, step by step

This page follows one benchmark item through the pipeline. The item is
`67552f0a13602ec03b41a791`, a tool-management system for a fishing company. To see the same
steps for any item in the browser, run `uv run t2s studio` (see the README).

## Step 1. Input: the requirements text

> ... each tool has a unique tool ID, name, and model. The company needs to record each tool's
> usage, including usage time, user, and location. ...

## Step 2. The contract (the only model call)

Code: `src/t2s/extract.py` (`contract_call`). Prompt: `prompts/contract_gepa.txt`.

The model returns a **contract** as JSON. A contract lists the tables, the columns with their
types, and the rules. It is not SQL. For the `UsageRecord` table of the example:

| Kind of entry | Example |
|---|---|
| Column with a type | `UsageRecord.usage_time`, date |
| Key (the columns that identify one row) | `tool_id` + `usage_time` + `user`, primary |
| Inclusion (a foreign key) | each `UsageRecord.tool_id` is a `Tool.tool_id` |
| NOT NULL | `UsageRecord.location` always has a value |
| FD (functional dependency) not implied by a key | none in this item |

The model makes every design decision in this step. The later steps cannot repair a wrong one.

## Step 3. Compile to SQL (no model)

Code: `src/t2s/compile.py` (`compile_contract`), `src/t2s/ddl.py` (`to_ddl`).

Each rule becomes one SQL clause. The same contract always gives the same SQL.

```sql
CREATE TABLE "UsageRecord" (
  "tool_id" TEXT NOT NULL,
  "usage_time" TEXT NOT NULL,
  "user" TEXT NOT NULL,
  "location" TEXT NOT NULL,
  PRIMARY KEY ("tool_id", "usage_time", "user"),
  FOREIGN KEY ("tool_id") REFERENCES "Tool" ("tool_id")
);
```

An FD that is not a key has no SQL clause, so it is left out. Step 4 reports it.

## Step 4. Z3 checks the SQL against the contract

Code: `src/t2s/verify/encode.py`, `src/t2s/verify/check.py`.

Z3 gives each table 3 rows. Each cell is an unknown whole number (equal numbers mean equal
values, and -1 means NULL). Each rule becomes a condition on the numbers. For each rule, Z3
looks for numbers that make all rules of one side true and that rule of the other side false.

- **Too weak:** the SQL allows data that the contract forbids.
- **Too strong:** the SQL rejects data that the contract allows.
- **No such data (unsat):** the SQL states the rule. This is a proof for tables of 3 rows.

For the example, the contract has 16 rules. Z3 answers unsat to all 32 questions (16 rules,
2 directions), so the SQL states exactly the contract. When the `FOREIGN KEY` line is removed
by hand, Z3 returns a `UsageRecord` row whose `tool_id` is in no `Tool` row.

Two more checks support this step:

- `src/t2s/verify/exact.py` decides the same questions for tables of any size, for keys, FDs
  and one-column foreign keys. It agrees with the 3-row check on all 4,894 rules of the
  stored contracts (T85).
- `lean/` holds Lean proofs that the compiler is sound for every contract (T87).

## Step 5 (optional). Normal-form verification with a revision loop

Code: `src/t2s/nf_loop.py`, `src/t2s/nfverify.py`, `third_party/ferdous_text2schema/`.

This step joins the two halves of the project. The verifier of Ferdous Islam proves 2NF, 3NF,
lossless join and dependency preservation for the contract's tables, for tables of any size.

1. Each column gets the name `Table.column`. A foreign-key column takes the name of the key
   that it references, so `UsageRecord.tool_id` becomes `Tool.tool_id`.
2. The FDs are the keys of the contract, the contract's own FDs, and FDs that one more model
   call extracts from the text (`prompts/fd_extract_teammate.txt`).
3. The verifier checks the tables. Lossless join is checked inside each group of tables that
   foreign keys connect. Tables with no connection give a note, not a failure.
4. A contract with a problem goes back to the model with the problems. A revision that removes
   a column or a foreign key is refused. At most 3 checks.

On the tuning split this step changes 2 of 98 contracts and loses no judged pass (T100). It
adds a formal guarantee; it does not raise the score. Known limit: the guard compares
`Table.column` names, so it also refuses a revision that moves a column to another table.

The module `src/t2s/normal.py` (with `nf_check.py`) is our own Z3 check of BCNF and 3NF with a
Z3 repair that moves columns (T91, T95). It is used by the studio and by the T91 experiments.

## Step 6. Scoring

See [EVALUATION.md](EVALUATION.md).

## What is and is not guaranteed

- **Guaranteed:** the SQL states exactly the contract (steps 3 and 4).
- **Not guaranteed:** that the contract is the right design for the requirements. No formal
  object states the right design, so Z3 has nothing to compare the contract with.
