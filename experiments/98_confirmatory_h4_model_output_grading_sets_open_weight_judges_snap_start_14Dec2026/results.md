# Exp 98 results ledger (live)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/results.md>

## Primary analysis complete, 12-17-2026 at 16:27 Pacific

**The registered verdict is inconclusive.** Selecting by ranked probability
score (RPS) gave a lower point estimate of held-out RPS regret in all six
comparisons, but three of the six 95% intervals include zero (SummEval
Pearson, MT-Bench Spearman, MT-Bench Pearson). Three passed the six-test Holm
correction at 0.05. Confirmation required all six. Neither condition for
refutation held.

On HelpSteer2, selecting by RPS saved 21.80 skill points against Spearman
and 18.69 against Pearson (both adjusted p = 0.012). On SummEval consistency
the gains were 32.43 against Spearman (p = 0.016) and 5.33 against Pearson
(p = 0.743). On MT-Bench the gains were 2.53 and 1.74 (both p = 0.743).
All p-values here include the correction. On MT-Bench the secondary outcomes
disagreed, and the disagreement is significant, not noise. RPS selection
reduced cross-entropy (CE) regret (+0.649 and +0.595 nats, both Holm p = 0.012)
but increased total variation distance (TVD) regret against both correlation
selectors (-4.10 and -3.82, both Holm p = 0.012). Across all three sets CE
favors RPS selection in 5 of 6 tests, and TVD favors it in 4 of 6 and favors
correlation, significantly, in the 2 MT-Bench tests. The secondary outcomes
cannot rescue the primary verdict (PROTOCOL.md:132).

**Why the two criteria disagree on MT-Bench.** These shares come from the
stored 2,000-draw descriptive dominance gate in `primary_results.json`
(`full_analysis_dominance_gate_descriptive`), not from the 1,000-replicate
selection bootstrap. RPS picks Qwen2.5-7B-Instruct in 83.5% of draws (RPS
0.241, TVD 0.450). Spearman and Pearson pick gemma-3-12b-it in 81.3% and 73.0%
(RPS 0.251, TVD 0.377). So the criteria rank the same two judges in opposite
orders on RPS and TVD. The shares were read back from the stored file and
agree with the independent review; we did not rerun the bootstrap, because the
human vote counts are not in the repository.

**Below-base-rate judges (PROTOCOL.md:155).** On HelpSteer2 every judge's RPS
(best 0.197, Llama-3.1-8B-Instruct) is worse than the in-sample pooled base
rate (0.175), and only Llama beats the uniform reference (0.219). On MT-Bench
the best judge (0.241) only ties the uniform reference (0.242) and the base
rate (0.239). On those two sets, the RPS gain means choosing the least-bad
judge, not a useful one. Only SummEval has judges above the base rate
(gemma-3-12b-it, gemma-3-27b-it, Phi-3.5-mini and Mistral-7B).

[All estimates and 95% intervals](primary_cpu/results_12-17-2026/README.md)
cover the seven fixed judges. Each selection used one rating on each of
100 distinct tasks. We resampled source groups, with 1,000 replicates and
50 splits per replicate on each dataset. The analysis splits contain
3,572 tasks and 9,425 ratings across 416 HelpSteer2 prompts, 80 SummEval
articles and 64 MT-Bench questions. Repeated splits reuse those sources.

The SNAP run and local CPU analysis cost $0. All 25,004 forecasts passed
validation. CPU scoring exited 0. A second implementation reproduced all
105 point estimates to within 1.8 × 10⁻¹⁵. We independently checked the
six Holm adjustments and decision from the saved summaries. We did not
rerun the bootstrap. The [completion hashes](primary_cpu/results_12-17-2026/completed.json)
bind the [original table](primary_cpu/results_12-17-2026/PRIMARY_TABLE.md),
[analysis](primary_cpu/results_12-17-2026/primary_results.json) and validation.
The independent review of 12-18-2026 returned PASS-WITH-FIXES
([REVIEW_PRIMARY.md](REVIEW_PRIMARY.md)): every number matches the stored
results, and the fixes above are wording and status only. The verdict stays
INCONCLUSIVE. The earlier entries below record progress during the run.

### Reading and rebuilding the report

The [dated Google Doc](https://docs.google.com/document/d/1hgCIUd455SJhVS0P1UAGySB28wM3PZMop59uH2TA_IQ/edit?usp=drivesdk)
summarizes the decision. Page 8 of the [working report](primary_cpu/results_12-17-2026/mega_tech_report.pdf)
gives the full comparison. The report includes the previous three sections.
The canonical version remains unchanged pending review.

To reproduce the working report, use a scratch copy of this repository
at `11445892788cdda0f675c5d8a18713e6facd60f4`. Copy the
[report wrapper](primary_cpu/results_12-17-2026/mega_tech_report.tex)
into `paper_latex_and_notes/mega_tech_report/` and the
[Experiment 98 section](primary_cpu/results_12-17-2026/98_primary.tex)
into that folder’s `results/` directory. Run the
[report builder](https://github.com/brando90/agents-config/blob/a39a4c7324db8b49c9e838f9e38575472cddfc99/skills/mega-tech-report/scripts/build_mega_report.py)
from the scratch repository root. The build date can differ.

## Forecasting complete, 12-17-2026

SNAP finished at 15:58:28 Pacific. The [validation receipt](primary_cpu/results_12-17-2026/validation.json)
covers 25,004 forecasts. All seven judges covered the same 3,572 unique tasks.
Each judge had 832 HelpSteer2, 1,280 SummEval consistency and 1,460 MT-Bench
tasks. All 21 elicitation checks passed. The smallest median candidate mass
was 0.99956 against the registered 0.50 minimum. All 14 downloaded files
matched the SNAP checksum manifest, including the ten files checked earlier.
The manifest SHA-256 was `0f57b38a3f64c4a67fbd02b13b3b13c564bb24e485f22f7dac5ee6df1db04680`.

The CPU analysis started on the Mac after that check. At 16:00 Pacific the
log showed 100 of 3,000 source-group bootstrap replicates. Human counts,
task content and per-task forecasts stay outside this repository.

## CPU handoff, 12-17-2026

At 15:18:54 Pacific, 8,402 of 25,004 forecasts passed row checks. The Mac
independently validated all 3,572 rows and the pinned model revision for
each of Qwen2.5-1.5B-Instruct and Phi-3.5-mini-instruct. Qwen2.5-7B-Instruct
had 1,258 rows. These are forecasts. No primary score is available yet.

The [CPU wrapper](primary_cpu/README.md) waits for complete inputs before
running the registered analysis. The Mac session `vb98-cpu-1217` checks
the SNAP terminal receipt and downloads the forecasts. The wrapper then
checks the 14 file hashes, seven revisions and 21 judge-by-dataset cells
before reading any human counts. Three wrapper tests and the original
96 tests passed on Python 3.12.15. The registration remains unchanged.

## Primary forecasts started 12-17-2026

The registered primary started at 15:09:38 Pacific on one idle SNAP H200
(skampere2, GPU 2). The first judge, Qwen2.5-1.5B-Instruct, produced 184 rows
by 15:09:55 and 1,322 distinct rows by 15:10:43. All 1,322 matched the analysis
input IDs and dataset names, had the prescribed number of probabilities and
summed to one within 0.000001. This is a progress check on 25,004 scheduled
forecasts. The primary selection result requires all seven judges and CPU scoring.

The owner authorized this primary directly on 12-17 after the pilot passed.
The [launcher](pilot/launch_primary.sh) ran against the clean registered checkout
at `82de36696d3ee2a998145ce018542406b6f2a11e` with a ten-hour limit, no paid API
and no secondary run. The pilot status and cuDNN checks passed. The two candidate
devices were idle. The launcher selects one free device for each judge. It uses
the persistent session `vb98-primary-1217` under the pilot workspace on skampere2.
Check its status and output before any recovery. The frozen analysis input SHA-256
is `fa78ca8aaef6900a6d3077d16185e184955484b1604c72a8af9f6bbf4c74b1fc`.
Human counts stayed on the CPU host.

All 96 tests passed twice in Python 3.12.15. On Python 3.11.6 the pilot cost
estimate test alone failed on last-digit differences in floating-point sums.
The pinned scripts and cost fixture remain unchanged.

## Pilot history

**Status (12-16-2026, 20:35 PST).** All seven registered judges completed the pilot forecasts. The [audit](pilot/forecast_progress_12-16-2026.json) checked all **6,160 rows** against the frozen inputs and model pins. Each judge covered all 880 unique tasks. All 21 judge and dataset combinations met the 0.5 median candidate-token mass requirement. The lowest median was 0.999375. The frozen CPU pilot analysis ran 12-16 (see Pilot results below): decision PILOT_PASSED_non_dominant_on_all_three_sets. The primary started on 12-17 after this pilot.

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
| Primary run and confirmatory verdict | DONE 12-17, INCONCLUSIVE (3 of 6 comparisons pass Holm 0.05) | see the primary analysis section at the top; independent review 12-18: PASS-WITH-FIXES, [REVIEW_PRIMARY.md](REVIEW_PRIMARY.md) |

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

The seven open-weight judges used the registered [runner](scripts/run_exp98_pilot.py) at 82de366. Each batch used two forward passes. The [extractor](scripts/exp98_pilot_lib.py) evaluated label tokens directly and after the most likely whitespace token. Every forecast recorded a whitespace token and positive mass along that path. No judge used tools.

The CPU analysis joined the [6,160 forecasts](pilot/forecasts_12-16-2026/) to the private vote counts. See the [model results and 95% group-bootstrap intervals](pilot/results/PILOT_TABLE.md) and [machine-readable results](pilot/results/pilot_results.json).

**Pilot passed.** The test asks how often a single judge leads on ranked probability score (RPS), Spearman and Pearson in the same group-bootstrap draw. The highest share was 21/2,000 (1.05%) on HelpSteer2, 633/2,000 (31.65%) on SummEval and 382/2,000 (19.10%) on MT-Bench. All fell below 90%. These are pilot selection checks. The confirmatory analysis remains unopened.

| Set | Best by RPS | Best by CE | Best by TVD | Best by Spearman | Best by Pearson |
|---|---|---|---|---|---|
| HelpSteer2 (206 tasks) | Llama-3.1-8B (0.184) | Llama-3.1-8B (2.680) | Llama-3.1-8B (0.533) | Qwen2.5-7B (0.444) | gemma-3-27b (0.565) |
| SummEval consistency (320) | gemma-3-27b (0.044) | Phi-3.5-mini (1.169) | gemma-3-27b (0.122) | gemma-3-27b (0.518) | gemma-3-27b (0.816) |
| MT-Bench human (354) | Llama-3.1-8B (0.261) | Qwen2.5-1.5B (1.378) | gemma-3-12b (0.444) | gemma-3-12b (0.556) | gemma-3-12b (0.524) |

On the HelpSteer2 pilot, Llama-3.1-8B led the judges on RPS (0.184), cross-entropy (2.680 nats) and total variation distance (0.533). Qwen2.5-7B led on Spearman (0.444). Gemma-3-27B had the highest Pearson correlation (0.565) and the highest cross-entropy (7.632 nats).

On MT-Bench, the in-sample pooled base rate had RPS 0.222616 and the uniform reference had RPS 0.223125. Both round to 0.223. Their cross-entropies were 1.097064 and 1.098612 nats, respectively.

## Remaining work

The primary is complete and its verdict is INCONCLUSIVE (see the top of this file). Any follow-up is a new registered study with its own verdict. The independent review proposes three: a CPU-only sample-size plan, more MT-Bench-type groups, and a second summary-consistency set (see [REVIEW_PRIMARY.md](REVIEW_PRIMARY.md)). None is registered or run.


## CPU reproducibility check, 12-16-2026 21:19 PST

An independent Linux CPU replay matched all 70 point estimates from seven judges and five metrics on HelpSteer2 and MT-Bench within 1e-12. It used the published forecasts, the pilot rows of the frozen manifest and the original scoring functions. The [portable check](tests/test_published_pilot.py) also verifies hashes, forecast coverage, probability distributions and the reported gate for all three sets. It does not regenerate the bootstrap intervals. The distributed manifest omits SummEval vote counts, so the independent score replay excludes SummEval.

On the Mac, 21 of the 206 computed HelpSteer2 human means differed from Linux by at most 4.45e-16. That affected ties and shifted the seven Spearman correlations by up to 0.00464. The other 63 point estimates matched. Using the [Linux replay means](pilot/results/helpsteer2_mean_replay.json) for those ranks alone reproduced all seven correlations on the Mac. The check first verifies every local mean against this vector within 1e-15. The registered scorer and results remain unchanged.

Run `python3 -IB -m pytest -q tests/test_published_pilot.py` from this experiment directory. The combined pilot package and publication tests passed all 42 checks with Python 3.12.3, NumPy 1.26.4 and SciPy 1.11.4. Use Python 3.12 to reproduce the archived cost estimate byte for byte. Python 3.11 differed in the final decimal place on four cost fields.
