# How a schema is scored

All scoring compares a generated schema with the **gold** schema of the item (RSchema). Gold is
one valid design, not the only one, so the metrics differ in how strictly they follow gold.

## Data and splits

- 381 RSchema items with gold SQL. A fixed seed splits them into 100 **tuning** items and 281
  **held-out** items. Variants are developed on tuning only, frozen, then run once on held-out.
- The cleaned gold of Ferdous Islam keeps 375 items. It changes no tuning item (T98). On it,
  the held-out split has 275 items.

## Deterministic metrics (no model decides)

| Metric | Meaning | Code |
|---|---|---|
| Strict | Z3 finds no difference from gold | `src/t2s/eval/metrics.py`, `scripts/t57_z3_value.py` |
| no_nn | Strict, with NOT NULL rules left out | same |
| Rule-level rates | Share of gold rules that the schema enforces, and of its rules that gold allows | `scripts/t45_gepa_effect.py` |
| Paper metrics | Table F1, attribute F1, key accuracy of the RSchema paper | `src/t2s/eval/rschema_metric.py`, `scripts/t56_rschema_metric.py` |

Columns of the two schemas are paired by name and then by bge-m3 embeddings (`src/t2s/align.py`).
The pairing gives the same answer on each run, but a wrong pair shows as a false difference.

Strict is a lower bound. In an audit of 285 differences on held-out, 6% were real errors; the
others were design choices, details that only gold has, or the same thing under another name.

## The rubric judge (a model decides)

Code: `scripts/t55_judge.py`, `scripts/t72_loop.py` (`verdict`). Prompt: `prompts/audit_judge_v2.txt`.

1. Z3 lists each difference from gold as an **error unit**.
2. The judge (gemma-4-31b, medium reasoning, 5 votes) reads the requirements, both schemas and
   the units, and labels each unit: MISS, WRONG, CONV, SCORER or GOLD.
3. The schema passes when no unit is MISS or WRONG. This is **judged pass**.

What is known about the judge:

- It gives the same verdict on 89 of 90 items when it votes again (T101).
- It agrees with the audit labels on 0.87 of 60 held-out items (kappa 0.68, T55).
- **Those audit labels were written by Claude, the experiment agent, not by a person**
  (`data/audit/t50_rubric.md`). So judged pass is a model-judged number until the labels below
  exist.

## The headline metric: the share of correct schemas, corrected with a person's labels

Code: `src/t2s/eval/calibrate.py`, `scripts/t102_calibrate.py`.

Each held-out item is in one group: no difference from gold (correct), no schema (wrong),
differences and the judge passes, differences and the judge fails. A person labels a random
sample of the last two groups. The estimate weights the share of correct labels in each group
by the size of the group, and a bootstrap gives a 95% interval.

To make the number:

1. Label the 100 items of `results/summaries/t101_judge_pack.md` and `t102_pack2.md` in
   `data/audit/t101_labels.jsonl` (`correct` or `error`). A second person labels a copy,
   `data/audit/t101_labels_2.jsonl`.
2. Run `source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t102_calibrate.py calibrate`.

The correction is measured on the stored C5-GEPA designs. To use it for another pipeline, one
must assume that the judge errs at the same rates on that pipeline's schemas.

## Latency (T104)

`scripts/t104_latency.py` runs three pipelines on the 375 cleaned items with one open model,
one item at a time, with no cache: ours (one contract call), ours+nf (with the normal-form
loop of `t2s.nf_loop`) and his (the pipeline of Ferdous Islam). It records the wall-clock time,
the time in model calls, and the tokens of each stage.

The numbers to report come from `scripts/fir_latency.slurm` on Vulcan: the client and Ollama
(`qwen3.8:27b-q8_0`) on one node with one L40S, so no network time is in the numbers. Five
jobs each ran one fifth of the items (`T104_SHARE=5`, `T104_PART=k`) on their own GPU; each
item still ran alone on its GPU. Report: `results/summaries/t104_latency_vulcan.md`
(`T104_TAG=_vulcan T104_MODEL=qwen3.8:27b-q8_0 ... t104_latency.py report`).

| pipeline | model calls per item | median s per item | 90th pct s |
|---|---|---|---|
| ours | 1.00 | 49.6 | 80.2 |
| ours+nf | 2.62 | 98.0 | 190.3 |
| his | 3.41 | 37.5 | 64.0 |

About 98% of the time is in model calls; Z3 and the verifiers take about 1 s per item. The
cost of ours is its output (about 990 tokens per item against 590 for his); his cost is input
(6,800 tokens against 630). `results/summaries/t104_latency.md` is the same run with the client
on a PC and the Aleph gateway; its times include the network and the shared server.

## Three ideas from his pipeline (T105, tuning)

`scripts/t105_from_his.py` tries three parts of the pipeline of Ferdous Islam on our contract
(report: `results/summaries/t105_from_his.md`). Judged pass of base: 0.750.

| variant | judged pass | lost / gained | data-type accuracy |
|---|---|---|---|
| types: his SQLite type list in the GEPA prompt | 0.770 | 3 / 5 | 0.843 (base 0.725) |
| compact: one line per table, KEY/REF/FD lines | 0.380 | 40 / 3 | 0.826 |
| his_cover: his attribute list as a coverage check | 0.760 | 0 / 1 | 0.723 |

His type list raises data-type accuracy by 12 points with no loss in judged pass. On held-out
(281 items, `results/summaries/t105_from_his_test.md`) the gain holds: data-type accuracy
0.696 to 0.818; judged pass 0.758 to 0.747 (lost 17, gained 14, p = 0.72). The compact
format cuts output tokens from about 1,060 to 165 but breaks keys (the model marks one key
column and moves the full key to a KEY line), so it is not usable. The coverage check changes
29 schemas, gains 1 item and lowers strict and no_nn.

## The metrics of Ferdous Islam (T107)

`scripts/t107_his_metrics.py` runs his evaluation (`pipeline-evaluation/evaluate.py`, read
only, as it is) on five pipelines, all qwen3.8-27b-q8_0 with thinking off, on the 375 cleaned
items. His similarity judge is his own (gpt-6-luna); its cache starts with the decisions of his
run, and his full run gives his published numbers. Output: `results/his_eval/<UTC time>/`
(his JSON, charts and tables); inputs: `results/his_eval/runs/`. The latest run, `2026-11-27_17-00-12-954570Z`, has all seven
pipelines in one set of charts: his five run folders (with gpt-4o-mini and the thinking run) and ours.

| pipeline | verified (his 4 checks) | table match exact / similar | column match exact / similar | tokens per item | s per item |
|---|---|---|---|---|---|
| his full loop (up to 10 proposals) | 119 | 53.7 / 73.2 | 33.5 / 67.9 | 26,705 | 75.7 |
| his one-shot | 85 | 54.8 / 73.5 | 34.1 / 68.5 | 2,206 | 33.1 |
| his extraction + Bernstein | 370 | 51.0 / 70.5 | 31.7 / 65.4 | 1,179 | 22.9 |
| ours (one contract call) | 153 | 54.8 / 77.5 | 43.5 / 69.4 | 1,620 | 53.3 |
| ours + normal-form loop | 161 | 54.8 / 77.5 | 43.6 / 69.5 | 5,463 | 110.5 |

Seconds: his rows are his run (his hardware); ours are T104 on one Vulcan L40S. Bernstein
passes his checks by construction (that is the theorem), so "verified" does not measure
quality there; its names and keys come from FDs, not from the text, and it matches gold less.
Of the items that his checks fail, most fail lossless join on the whole schema: 232 for his
full loop, 185 for ours + nf.

## Names from the words of the text (T108, tuning)

`scripts/t108_names.py` adds a naming rule to the type-list prompt
(`prompts/contract_gepa_names.txt`: name tables and columns with the words of the requirements,
in their order, not shortened). One contract call, qwen38-27b, 100 tuning items; his metrics with
his judge, and ours (report: `results/summaries/t108_names.md`).

| variant | table exact | column exact | judged pass | lost / gained | strict |
|---|---|---|---|---|---|
| base (GEPA) | 50.2 | 41.0 | 0.820 | | 0.170 |
| types | 40.6 | 33.8 | 0.790 | 6 / 3 | 0.160 |
| names | 61.5 | 48.3 | 0.640 | 19 / 1 (p = 4e-5) | 0.150 |
| tnames: base, table names only from the text, ID and key columns kept | 62.9 | 51.4 | 0.760 | 7 / 1 (p = 0.07) | 0.160 |
| types_tnames: types with the tnames rule | 62.7 | 51.6 | 0.810 | 4 / 3 (p = 1) | 0.180 |

The rule raises his exact match by 7 to 11 points but loses 19 items on our judge, so it is
not used. Most lost items miss an ID or foreign-key column that the text does not name (for
example, `Consultation_Record` loses `Doctor_ID` and `Patient_ID` and takes the time as its
key): the rule makes the model keep only the words of the text.

The narrower rule (tnames) asks for the words of the text only in table names and keeps every
ID and key column. On the type-list prompt (types_tnames) it raises exact table match by 12.5
points and exact column match by 10.6 (25 / 2 and 44 / 6 items better / worse than base); judged
pass is 0.810 against 0.820 (lost 4, gained 3, p = 1) and strict rises to 0.180. On base GEPA the
same rule loses 7 items (p = 0.07), so only types_tnames is a candidate for held-out.

## Z3 key witnesses (T110, tuning)

`scripts/t110_key_witness.py` asks whether an event table should be keyed by its references and
time instead of an ID. T46 (held-out) found that 22% of key errors are a gold key that we dropped.
Candidate: a table with a foreign key whose primary key is one column the text does not name; the
candidate key is its foreign-key, date and time columns. Z3 (the two-sided check, k=3) builds rows
that the contract accepts and the candidate key rejects; the contract model (qwen35-122b) reads
the text and the rows and answers YES (they can occur) or NO (adopt the candidate). Frozen
C5-GEPA contracts, 100 tuning items (report: `results/summaries/t110_key_witness.md`).

| variant | strict | no_nn | PK acc | FK acc | strict lost / gained |
|---|---|---|---|---|---|
| base | 0.170 | 0.480 | 0.070 | 0.060 | |
| always (every candidate) | 0.130 | 0.410 | 0.070 | 0.060 | 4 / 0 (p = 0.13) |
| judged | 0.150 | 0.450 | 0.070 | 0.060 | 2 / 0 (p = 0.50) |

Negative: not used. 24 candidates in 19 items; the judge said NO for 15. The premise fails on
these tables: the gold keeps an ID in nearly all of them (`Rental_record` by `Record_ID`,
`Credit_change_record` by `Record_ID`, `Orders` by `Order_ID`), and only `purchase_records`
(gold key `Supplier_ID, Product_ID, Purchase_Time`) matches the candidate. The judge also leans to
NO: asked if two rows with the same customer and time can exist, it answers that each combination
is unique, which is true but does not make it the key the gold uses. So the dropped gold keys of
T46 are not mainly event tables that we keyed by an ID; the cause must be found first (next: list
the T46 "gold key dropped" tables with their gold and generated keys).

## Labels made by a person so far

| File | What | Who |
|---|---|---|
| `data/audit/t93_labels.jsonl` | 60 model-listed FDs: true, false or unclear | Tanzim |
| `data/audit/t101_labels.jsonl` | 100 schemas: correct or error | open |
