# Exp 98 results ledger (live)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/results.md>

**Status:** NOT RUN (pilot package prepared; waiting for Brando's own words "go 98 run"). No model, GPU, SNAP connection or paid key has been used. No Google Doc exists for Exp 98 (Brando: only this file).
**Last updated:** 12-15-2026 9:30 PM PST (AT-4162: registration, primary runner, token location; prepared by ub9sc, Claude Code, claude-sonnet-5-5). Still nothing run on a GPU.

## Phase table

| Phase | State | Evidence |
|---|---|---|
| Protocol draft v0 and review | DONE | PROTOCOL.md, REVIEW.md |
| Data fetched, hash-verified, 4,452-task manifest frozen (pilot 880 / analysis 3,572) | DONE | FREEZE_MANIFEST_12-15-2026.md, commit 22ecbea; re-verified 12-15: five raw hashes match, manifest rebuilds byte-identical, full-manifest sha ec05c846... |
| Pilot package: runner, dry-run mode, label-token extraction, metric code, schema, cost estimate, checklist, launch file | DONE (CPU only, untested against any real model) | pilot/, scripts/run_exp98_pilot.py, scripts/exp98_pilot_lib.py, scripts/exp98_hf_judge.py |
| Tests | DONE | tests/pytest_log_pilot_12-15-2026.txt (see counts in the commit message and corr_report) |
| Freeze of prompt wording, model revisions (pins), registration commit | DONE 12-15 (AT-4162) | REGISTRATION.md and REGISTRATION.json; pins `frozen: true` (all seven re-checked against the Hub 12-15); prompt version `exp98-prompts-v1-frozen-2026-12-15`; the hash of the registering commit is recorded in REGISTRATION.md |
| Access to gated models (Llama-3.1-8B, gemma-3-12b, gemma-3-27b), 16k memory check | PARTLY (token located, not validated) | 12-15 full key listing on skampere1 (37 names, same 37 in ~/keys and /dfs/scratch0/brando9/keys): `master_hf_token.txt` exists; `~/.cache/huggingface/token` exists (37 bytes) and `HF_TOKEN` is set in the host environment. Names and sizes only: no value read. Whether that account accepted the three licences is unchecked (the assistant may not read or send a token off the host); `launch_pilot.sh MODE=check` tests it on the host. Brando's 1Password not searched (no headless route) |
| SNAP connection, empty-GPU check, per-device approval, 5-minute baseline | PENDING | needs the go |
| Pilot forecasts, 7 judges x 880 tasks | PENDING (NOT RUN) | |
| Pilot dominance gate (2,000 draws, seed 20261298, 90%) | PENDING (NOT RUN) | |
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

## Open items for Brando

1. "go 98 run": does it cover the pilot only (my default) or also the primary after a passed gate?
2. Hugging Face token: one exists on skampere1 (see phase table); say "go 98 run" and the check step tests it on the host and reports which of the three licences are missing. Prompt wording and pins are now frozen (registration).
3. SNAP connection-rule text is inconsistent (REVIEW.md: one connection an hour; skill: 10-minute shared interval); confirm which applies.
4. Whether the Codex secondary should run on a subset or with a higher token cap (the full set does not fit the protocol cap).
5. The protocol's 1 to 3 wall-hours for the pilot is above my estimate; I kept 3 wall-hours as the stop rule.

**TLDR-end:** [corr vs ce: Exp 98 results ledger] NOT RUN; pilot package (runner, dry run, cost estimate 0.6 GPU-hours, checklist, launch file) is ready on main and the paper v2.1 has no statement contradicted by the manifest; one word "go 98 run" plus the Hugging Face token, frozen prompts/pins and SNAP approvals starts the pilot.
