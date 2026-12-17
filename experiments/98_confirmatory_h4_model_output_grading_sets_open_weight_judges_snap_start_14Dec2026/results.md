# Exp 98 results ledger (live)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/results.md>

**Status (12-16-2026, 19:44 PST).** All seven registered judges completed the pilot forecasts. The [audit](pilot/forecast_progress_12-16-2026.json) checked all **6,160 rows** against the frozen inputs and model pins. Each judge covered all 880 unique tasks. All 21 judge and dataset combinations met the 0.5 median candidate-token mass requirement. The lowest median was 0.999375. The frozen CPU pilot analysis ran 12-16 (see Pilot results below): decision PILOT_PASSED_non_dominant_on_all_three_sets. The primary run has not started.

The first judge failed during cuDNN loading. A later startup hook wrote to the pin check and aborted before inference. The [recovery](CKPT_recovery.md) isolates the installed libraries and keeps the registered code and prompts fixed.

## Phase table

| Phase | State | Evidence |
|---|---|---|
| Protocol draft v0 and review | DONE | PROTOCOL.md, REVIEW.md |
| Data fetched, hash-verified, 4,452-task manifest frozen (pilot 880 / analysis 3,572) | DONE | FREEZE_MANIFEST_12-15-2026.md, commit 22ecbea; re-verified 12-15: five raw hashes match, manifest rebuilds byte-identical, full-manifest sha ec05c846... |
| Pilot package: runner, dry-run mode, label-token extraction, metric code, schema, cost estimate, checklist, launch file | Prepared | pilot/, scripts/run_exp98_pilot.py, scripts/exp98_pilot_lib.py, scripts/exp98_hf_judge.py |
| Tests | DONE | tests/pytest_log_pilot_12-15-2026.txt (see counts in the commit message and corr_report) |
| Freeze of prompt wording, model revisions (pins), registration commit | DONE 12-15 (AT-4162) | REGISTRATION.md and REGISTRATION.json; pins `frozen: true` (all seven re-checked against the Hub 12-15); prompt version `exp98-prompts-v1-frozen-2026-12-15`; registration commit 82de366 |
| Model access and tokenizer checks | Passed for seven judges at the 18:13 PST launch | Recheck at each launch. This does not establish GPU memory feasibility. |
| SNAP connection and empty device | Passed | One H200 on skampere2. The recovery ran for 21 min 26 s, exited 0 and released the GPU. |
| Pilot forecasts, 7 judges x 880 tasks | Complete | [Model predictions](pilot/forecasts_12-16-2026/) cover 206 HelpSteer2, 320 SummEval and 354 MT-Bench items per judge. |
| Pilot dominance gate (2,000 draws, seed 20261298, 90%) | DONE 12-16: non-dominant on all three sets | [pilot/results/PILOT_TABLE.md](pilot/results/PILOT_TABLE.md), [pilot/results/pilot_results.json](pilot/results/pilot_results.json) |
| Primary runner `scripts/run_exp98.py` | DONE (CPU only) 12-15 (AT-4162) | selftest on synthetic data plus 20 new tests (`tests/test_run_exp98.py`); `pilot/LAUNCH_COMMANDS_PRIMARY.sh` guarded by the go note and a passed pilot |
| Primary run and confirmatory verdict | PENDING (NOT RUN) | needs a passed pilot gate and a second word from Brando |

## What the dry run shows (SYNTHETIC, not a result)

`run_exp98_pilot.py dry-run` ran the whole pipeline on 20 invented tasks (7 / 7 / 6) with 7 fake judges and invented vote counts: forecast extraction through the real label-token code, elicitation gate, metric panel (RPS, CE, TVD first; Spearman, Pearson second), frozen dominance gate at 2,000 draws, schema validation, an independent recomputation of all five metrics (max absolute error about 3e-16), and the label-in-prompt copy control (20 of 20). Output: `pilot/dry_run_output/`. These numbers describe a random generator and say nothing about any judge or dataset. What it verifies is the plumbing and the metric code.

## Pilot cost estimate (ESTIMATE, not a measurement)

About 0.6 GPU-hours central (range 0.3 to 1.7; 0.8 central if every judge must be downloaded) on one empty H200-class GPU, 0 plan calls, USD 0, about 3 CPU minutes for the analysis; assumptions are listed in `pilot/PILOT_COST_ESTIMATE.md`. Longest prompt of all 4,452 tasks: 4,641 tokens on three open tokenizers (cap 16,384). The optional Codex secondary on all 4,452 tasks would exceed the protocol's 2,000,000-token cap (about 150 calls at 30 tasks per call).

## Paper check: TMLR draft v2.1 against the frozen manifest (15 Dec 2026)

Result: no statement in v2.1 is contradicted by the frozen Exp 98 manifest, and no `.tex` or `.bib` file was changed (no rebuild needed). The draft names no Exp 98 result and no Exp 98 design detail. Touchpoints checked:
1. Limitations, "None of the tasks grades LLM outputs": true for Exp 94 and 96; Exp 98 is the planned test and has no results.
2. Methods, Exp 94 judge list (7 models): equals the Exp 98 pool.
3. Exp 96 (Codex `gpt-6.3-astra`, low effort, 300-item subsets): the Exp 98 secondary reuses the same pin; the 300 cap is Exp 96's and does not appear in Exp 98.
4. The draft states no MT-Bench scale, no SummEval article source and no set counts, so the three protocol corrections (MT-Bench has three vote labels; SummEval articles come from CNN/DailyMail; exact counts) touch nothing in the paper.
5. Wording gap, not a contradiction: the paper's methods say next-token probabilities use "the bare digit and its leading-space variant"; Exp 94 AMENDMENT_01 (reused here) reaches the leading-space variant through a most-likely whitespace-only token for SentencePiece-style tokenizers, and PROTOCOL section 5 of Exp 98 says "sum unique single-token bare/leading-space digit variants". The code implements the AMENDMENT_01 two-step rule. Brando may want the protocol sentence and the paper sentence aligned; I changed neither.
Only `paper_latex_and_notes/TMLR_evals_proper_scores_vs_corr_14Dec2026/STATUS.md` got a one-line pointer to Exp 98.

## Pilot results (12-16-2026, CPU analysis, pilot split only, no verdict)

Harness: launcher `pilot/launch_pilot.sh` plus runner `scripts/run_exp98_pilot.py` (registration commit 82de366); analysis `run_exp98_pilot.py analyze` on CPU with the private human counts, on corr main 186ffca forecasts (6,160 of 6,160, all 21 probability-mass checks passed, forecast file hashes matched the snapshot). Judges (7, open-weight, one forward pass, no tools): Llama-3.1-8B-Instruct, gemma-3-12b-it, Qwen2.5-7B-Instruct, Qwen2.5-1.5B-Instruct, Phi-3.5-mini-instruct, Mistral-7B-Instruct-v0.3, gemma-3-27b-it. Full tables with 95% group-bootstrap intervals, RPS, CE, TVD first and Spearman, Pearson second: [PILOT_TABLE.md](pilot/results/PILOT_TABLE.md). Raw: [pilot_results.json](pilot/results/pilot_results.json).

Decision: **PILOT_PASSED_non_dominant_on_all_three_sets.** No single judge is best on RPS, Spearman and Pearson together in 90% of bootstrap draws on any set (top joint share: HelpSteer2 0.011, SummEval consistency 0.317, MT-Bench human 0.191). The primary run needs Brando's second word.

Best judge per set by each metric (point estimates):

| Set | Best by RPS | Best by CE | Best by TVD | Best by Spearman | Best by Pearson |
|---|---|---|---|---|---|
| HelpSteer2 (206 tasks) | Llama-3.1-8B (0.184) | Llama-3.1-8B (2.680) | Llama-3.1-8B (0.533) | Qwen2.5-7B (0.444) | gemma-3-27b (0.565) |
| SummEval consistency (320) | gemma-3-27b (0.044) | Phi-3.5-mini (1.169) | gemma-3-27b (0.122) | gemma-3-27b (0.518) | gemma-3-27b (0.816) |
| MT-Bench human (354) | Llama-3.1-8B (0.261) | Qwen2.5-1.5B (1.378) | gemma-3-12b (0.444) | gemma-3-12b (0.556) | gemma-3-12b (0.524) |

Contrast worth noting (pilot, in-sample, not a claim): on HelpSteer2 the best judge by the proper scores (Llama-3.1-8B, RPS 0.184) is not the best by either correlation (Qwen2.5-7B by Spearman, gemma-3-27b by Pearson); gemma-3-27b has the best Pearson (0.565) but the worst CE (7.632). Several judges are worse than the uniform reference on RPS (HelpSteer2, MT-Bench), and the MT-Bench pool base rate equals the uniform reference.

## Remaining work

Primary run: needs Brando's second word. The confirmatory run and optional secondary have not started.
