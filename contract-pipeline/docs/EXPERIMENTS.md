# Experiment scripts

One row for each script. "current" scripts are in `scripts/`; "archive" scripts are in `scripts/archive/` (see its README). The docstring at the top of each script has the full description and the command. This file is made by `scripts/make_experiments_index.py`; do not edit it by hand.

| Script | Where | Purpose | Results in `results/summaries/` |
|---|---|---|---|
| `ar_metric.py` | archive | Autoresearch metric (T44): strict gold pass of one run on the tuning split. |  |
| `attr_prf.py` | current | Attribute precision, recall, F1, and table accuracy (in the style of the RSchema paper). |  |
| `er_map.py` | current | Map a conceptual model (entities and relationships) to a contract, with a table policy. |  |
| `m5_gates.py` | archive | T23: M5 sanity gates before the m5 tag. |  |
| `record_fixtures.py` | current | Record real LLM responses for the three-item fixture into tests/fixtures/llm_cache. |  |
| `review_page.py` | archive | Build the two-reviewer review page from the review sheet (T14). |  |
| `review_sheet.py` | archive | Review sheet of failing items for human labels (grading check). |  |
| `solver_timing.py` | current | M3: report solver time per item at K = 2 and K = 3 on all gold schemas. |  |
| `t22_loop_direction.py` | archive | T22: does each revision move the schema toward or away from gold? | 1 file(s): `t22_loop_direction.md` |
| `t24_queries.py` | archive | T24: exploratory queries on runs.db. |  |
| `t26_name_drift.py` | archive | T26: contract-to-schema name drift: contract rules that round 0 cannot check. | 2 file(s): `t26_name_drift.md` ... |
| `t26_reasoning_stats.py` | archive | T26: cost and failure statistics of the reasoning runs, from runs.db and run results. | 2 file(s): `t26_name_drift.md` ... |
| `t27_contract_fv.py` | current | T27: two formal checks in the contract layer, on cached results (no new LLM calls). | 1 file(s): `t27_contract_fv.md` |
| `t28_metric_check.py` | current | T28: which contract metric predicts end-to-end gold_pass_no_nn? | 1 file(s): `t28_metric_check.md` |
| `t29_gepa.py` | current | T29: optimize the contract instruction with DSPy GEPA. | 1 file(s): `t29_gepa.md` |
| `t29_report.py` | archive | T29 report: re-score every GEPA candidate on the 50 validation items with the T28 metric. | 1 file(s): `t29_gepa.md` |
| `t30_compile_contract.py` | current | T30: compile each cached LLM contract straight to a schema (no schema call, no loop). | 1 file(s): `t30_compile_contract.md` |
| `t31_gaps.py` | archive | T31: rules of the LLM contract that the compiled DDL cannot state, checked against gold. | 1 file(s): `t31_gaps.md` |
| `t32_disambiguate.py` | current | T32: ask about rules with Z3 counterexamples, gold as the oracle (upper bound of asking). | 1 file(s): `t32_disambiguate.md` |
| `t33_ask_llm.py` | archive | T33: can an LLM answer the T32 counterexample questions? | 1 file(s): `t33_ask_llm.md` |
| `t34_missing_cols.py` | current | T34: why gold columns go missing (strict gold pass needs every gold column matched). | 3 file(s): `t34_missing_cols.md` ... |
| `t34_scorer_check.py` | archive | T34: gold pass with name-only table matching vs content matching, per configuration. | 3 file(s): `t34_missing_cols.md` ... |
| `t35_fewshot.py` | current | T35: retrieval few-shot contract extraction, compiled (T30), scored with both table matchers. | 1 file(s): `t35_fewshot.md` |
| `t36_er.py` | archive | T36: ER-first contracts: the LLM writes entities and relationships, code maps them. | 1 file(s): `t36_er.md` |
| `t37_unique.py` | archive | T37: drop non-primary UNIQUE keys at compile time, measured on the tuning split only. | 1 file(s): `t37_unique.md` |
| `t38_priors.py` | archive | T38: attribute P/R/F1 per contract set, and convention priors (columns added by rule). | 1 file(s): `t38_priors.md` |
| `t39_mutants.py` | archive | T39: mutation score of LLM contracts (after nl2postcond, Endres et al., FSE 2024). | 1 file(s): `t39_mutants.md` |
| `t40_event_key.py` | current | T40: event-key rule at compile time, measured on the tuning split. | 1 file(s): `t40_event_key.md` |
| `t41_stack.py` | archive | T41: GEPA prompt alone and with few-shot, each with and without the event-key rule. | 2 file(s): `t41_stack_heldout.md` ... |
| `t42_heldout_tests.py` | archive | T42: paired tests on the held-out contracts of T41 against the base prompt. | 1 file(s): `t42_heldout_tests.md` |
| `t43_final.py` | current | T43: final comparison of the configurations on the full set, by split. | 1 file(s): `t43_final.md` |
| `t45_gepa_effect.py` | current | T45: where the GEPA prompt helps, and how much of each schema is right. | 1 file(s): `t45_gepa_effect.md` |
| `t46_root_causes.py` | archive | T46: root-cause classes of the strict failures of one run (default final-c5-gepa). | 9 file(s): `t46_root_causes_ar-0da330e_tune.md` ... |
| `t47_matcher_check.py` | archive | T47: how much strict gold pass depends on the column matcher threshold. | 1 file(s): `t47_matcher_check.md` |
| `t50_audit_pack.py` | current | T50: write the audit pack: a fixed sample of strict failures with one line per error unit. | 2 file(s): `t50_audit.md` ... |
| `t50_audit_summary.py` | current | T50: summarize the audit labels (data/audit/t50_labels.jsonl, rubric t50_rubric.md). | 2 file(s): `t50_audit.md` ... |
| `t51_scorer_v2.py` | current | T51: check scorer v2 against the T50 audit labels, then compare v1 and v2 strict per run. | 1 file(s): `t51_scorer_v2_t50_labels.md` |
| `t52_judge.py` | current | T52: rubric judge (prompts/audit_judge.txt, model gpt-oss-120b) for strict failures. | 1 file(s): `t52_judge_check.md` |
| `t53_heldout_pack.py` | current | T53: write the held-out audit pack: 60 strict failures of final-c5-gepa under scorer v2. | 2 file(s): `t53_audit.md` ... |
| `t54_semantic.py` | current | T54: validate semantic pass (t2s.eval.semantic) against the audit verdicts. | 3 file(s): `t54_semantic_dev.md` ... |
| `t55_judge.py` | current | T55: validate a rubric judge as an item-level metric (prompts/audit_judge_v2.txt). | 7 file(s): `t55_judge_dev_gemma-4-31b_medium_v1.md` ... |
| `t56_rschema_metric.py` | current | T56: score runs with the RSchema paper metric (src/t2s/eval/rschema_metric.py). | 1 file(s): `t56_rschema_metric.md` |
| `t57_z3_value.py` | current | T57: what does the Z3 feedback loop change? | 1 file(s): `t57_z3_value.md` |
| `t58_conventions.py` | current | T58: convention rules (src/t2s/conventions.py) on C5-GEPA contracts, tuning split only. | 2 file(s): `t58_conventions_measure_final-c5-gepa.md` ... |
| `t59_coverage.py` | current | T59: coverage repair of C5-GEPA contracts (prompts/coverage.txt), tuning split only. | 1 file(s): `t59_coverage_final-c5-gepa.md` |
| `t60_per_table.py` | archive | T60: is the per-item reading of the paper PK and FK accuracy harsher than per table? | 1 file(s): `t60_per_table.md` |
| `t61_agreement.py` | archive | T61: do independent runs agree with each other more than with gold? | 2 file(s): `t61_agreement_configs.md` ... |
| `t62_consensus.py` | current | T62: consensus pick over 5 sampled C5-GEPA contracts, tuning split only. | 1 file(s): `t62_consensus_final-c5-gepa.md` |
| `t63_restyle.py` | archive | T63: restyle C5-GEPA contracts to the style of gold examples (restyle-v1), tuning split only. | 1 file(s): `t63_restyle_final-c5-gepa.md` |
| `t64_equiv_ceiling.py` | current | T64: ceiling of a metric that passes an item modulo proved design equivalence. | 1 file(s): `t64_equiv_ceiling.md` |
| `t65_ask.py` | archive | T65: upper bound of clarifying questions on disputed tables, tuning split only. | 1 file(s): `t65_ask_final-c5-gepa.md` |
| `t67_select.py` | current | T67: pick one of 5 sampled designs with scores that use no gold; tuning split only. | 1 file(s): `t67_select_final-c5-gepa.md` |
| `t68_diverse.py` | current | T68: designs that differ on purpose, and the best-of-set ceiling; tuning split only. | 1 file(s): `t68_diverse_final-c5-gepa.md` |
| `t69_requirements.py` | current | T69: validate the requirement check (t2s.eval.requirements) against the audit verdicts. | 2 file(s): `t69_requirements_dev_gpt-oss-120b_medium.md` ... |
| `t70_judge_pack.py` | current | T70: a pack to audit the requirement-check judge (T69) by hand, and the audit summary. | 2 file(s): `t70_judge_pack.md` ... |
| `t72_loop.py` | current | T72: keep-or-discard loop on schema quality; tuning split only. | 18 file(s): `t72_loop_base.md` ... |
| `t73_mutation.py` | current | T73: what does the Z3 two-sided check detect? | 1 file(s): `t73_mutation.md` |
| `t74_disputes.py` | current | T74: Z3 instances that tell two designs apart, and a judge that decides each one; tuning. | 2 file(s): `t74_disputes_disputes.md` ... |
| `t75_normal.py` | current | T75: Boyce-Codd normal form check from extracted dependencies; the algorithm decides; tuning. | 2 file(s): `t75_normal_normal.md` ... |
| `t76_properties.py` | archive | T76: checklist entries as solver properties, proved or refuted with a database; tuning. | 1 file(s): `t76_properties.md` |
| `t78_examples.py` | current | T78: example databases written from the text, as tests of a design; 30 audited tuning items. | 1 file(s): `t78_examples.md` |
| `t79_select.py` | archive | T79: pick one of nine designs with the examples that the model writes from the text; tuning. | 1 file(s): `t79_select_examples.md` |
| `t80_repair.py` | archive | T80: change one rule of a design for each example that it fails; tuning. | 1 file(s): `t80_repair_repair.md` |
| `t81_agree.py` | current | T81: do the nine designs of an item agree under Z3, and is a right design among them? | 1 file(s): `t81_agree.md` |
| `t82_ask.py` | current | T82: pick one of nine designs by questions on the Z3 instances that tell them apart; tuning. | 1 file(s): `t82_ask.md` |
| `t83_oracle.py` | current | T83: a simulated user answers questions on the Z3 instances between designs. | 2 file(s): `t83_oracle.md` ... |
| `t84_base_gepa.py` | current | T84: why C5-base passes the rubric judge more often than C5-GEPA on the held-out split. | 1 file(s): `t84_base_gepa.md` |
| `t85_exact.py` | current | T85: the bounded Z3 check against an exact implication checker, and the effect of k. | 1 file(s): `t85_exact.md` |
| `t86_halving.py` | archive | T86: elicitation by halving, with the exact implication checker (T85) as the judge of rules. | 1 file(s): `t86_halving.md` |
| `t87_lean_diff.py` | current | T87: differential test of the Lean compiler (lean/T2S/Compile.lean) against compile.py. | 1 file(s): `t87_lean_diff.md` |
| `t88_grounded.py` | current | T88: the questions of T83 answered without gold: a least-commitment default, and quotes. | 3 file(s): `t88_grounded_A.md` ... |
| `t89_noisy.py` | current | T89: how right must the user be? | 1 file(s): `t89_noisy.md` |
| `t90_votes.py` | current | T90: elicitation that tolerates wrong answers (vote thresholds, as in PICK, ECOOP 2026). | 2 file(s): `t90_votes.md` ... |
| `t91_normal.py` | current | T91: Z3-guided normal-form repair (src/t2s/normal.py) on the stored C5-GEPA contracts. | 4 file(s): `t91_normal_nf.md` ... |
| `t92_nf_metric.py` | current | T92: normal-form violation metric of a schema, on the two splits. | 1 file(s): `t92_nf_metric.md` |
| `t93_fd_pack.py` | current | T93: a pack to label the FDs that the model lists (the input of T91 and T92), and its summary. | 4 file(s): `t93_fd_gate.md` ... |
| `t96_teammate.py` | current | T96: the teammate's pipeline (github.com/ferdouszislam/text2schema) scored with our judge. | 1 file(s): `t96_teammate.md` |
| `t97_combined.py` | current | T97: the teammate's Z3 verifier (T96) as a check on our contracts, with a revision loop. | 1 file(s): `t97_combined.md` |
| `t98_cleaned_gold.py` | current | T98: our main results on the teammate's cleaned RSchema gold (375 items). | 1 file(s): `t98_cleaned_gold.md` |
| `t99_teammate_fk.py` | current | T99: the teammate's pipeline (T96) with foreign keys asked for in its table prompt. | 1 file(s): `t99_teammate_fk.md` |
| `t100_combined_v2.py` | current | T100: version 2 of T97 (our contract, the teammate's verifier, a revision loop). | 1 file(s): `t100_combined_v2.md` |
| `t101_judge_recheck.py` | current | T101: a second look at the frozen rubric judge (T55) before the final evaluations. | 3 file(s): `t101_judge_check.md` ... |
| `t102_calibrate.py` | current | T102: the headline metric: the share of correct schemas, from the judge and a person's labels. | 3 file(s): `t102_calibrate.md` ... |
| `t104_latency.py` | current | T104: latency, tokens and quality of three pipelines on the cleaned dataset, one open model. | 2 file(s): `t104_latency.md` ... |
| `t105_from_his.py` | current | T105: three ideas from the pipeline of Ferdous Islam, each tried on our contract; tuning. | 1 file(s): `t105_from_his.md` |
| `t106_his_baselines.py` | current | T106: baselines from the saved run of Ferdous Islam's pipeline: one-shot and Bernstein. |  |
| `t107_his_metrics.py` | current | T107: our pipelines and his baselines scored with the evaluation of Ferdous Islam. |  |
