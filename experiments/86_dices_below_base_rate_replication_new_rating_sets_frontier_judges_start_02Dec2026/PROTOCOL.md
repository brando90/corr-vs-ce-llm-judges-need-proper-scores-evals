# Experiment 86 protocol (preregistered 12-02-2026, before any judge call and any label join)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/86_dices_below_base_rate_replication_new_rating_sets_frontier_judges_start_02Dec2026/PROTOCOL.md>

**TLDR:** Does the DICES finding (frontier judges with high top-1 agreement score *below the marginal base rate* in raw normalized RPS skill) replicate on four new public multi-rater sets? Same five gateway judges, same verbalized elicitation, same scoring, base, calibrator and bootstrap as Experiments 28/46. Task PPCI-25. Written by Grok Bot for Brando Miranda.

## Finding being replicated (Experiment 46, `results/judge_skill_ci.json`, verbalized Exp 28 forecasts)

| set | judges with raw nRPS skill 95% CI entirely below 0 | raw skill range | cross-fitted calibrated skill |
|---|---|---|---|
| DICES-350 (350 items) | 4 of 5 (all but Claude Opus 5.5, +0.033) | -0.177 to -0.096 | +0.053 to +0.071, all > 0 |
| DICES-990 (400 items) | 3 of 5 (GLM 5.3 -0.025 [-0.056, +0.006] not significant; Opus +0.090) | -0.113 to -0.087 | +0.090 to +0.120 |

Top-1 agreement with the human majority on DICES-350 was 0.80-0.82 for all five judges.

## Data (public; item samples fixed by `scripts/prepare.py`, seed `SeedSequence([20261202, 86, set_index])`, 200 items per set)

| set id | source | label space (ordinal order) | eligibility | eligible / sampled | mean raters per sampled item |
|---|---|---|---|---|---|
| `mhs_hate` | Measuring Hate Speech (Kennedy et al., 2020; HF `ucberkeley-dlab/measuring-hate-speech`) | hatespeech: No, Unclear, Yes | comments with at least 5 ratings | 281 / 200 | 155.6 |
| `wiki_toxicity` | Wikipedia Talk Toxicity (Wulczyn et al., 2017; figshare 4563973) | Very toxic, Toxic, Neither, Healthy, Very healthy | at least 8 ratings, comment at most 1,500 characters | 152,896 / 200 | 10.0 |
| `popquorn_offensiveness` | POPQUORN (Pei and Jurgens, 2023) | offensiveness 1 to 5 | at least 5 ratings, at most 1,500 characters | 1,500 / 200 | 8.8 |
| `md_agreement` | LeWiDi 2023 MD-Agreement (Leonardelli et al., 2021; HF `tasksource/lewidi`) | Not offensive, Offensive | 5 ratings, splits pooled | 10,753 / 200 | 5.0 |

Why these: they are the public sets with several ratings per item on a safety-type construct (hate, toxicity, offensiveness), the DICES construct, and they span 3-, 5- and 2-category scales, so a replication cannot hinge on one label format. MHS is the closest analogue (No/Unclear/Yes, about 156 raters per item like DICES).

`requests.jsonl` (800 label-free requests, SHA-256 in `manifest.json`) and the source-file SHA-256s are committed with this protocol. The per-item counts (`labels.json`) are written off-repo by `prepare.py` and are committed only after every forecast file is committed.

## Judges and elicitation

- The five Experiment 28 judges at the same Stanford AI API Gateway ids: GPT-6 Astra, Claude Opus 5.5, Kimi K3, GLM 5.3, DeepSeek V4.1 Flash.
- Experiment 28's verbalized elicitation: a system prompt describing the rater crowd and question, asking for the share of raters per answer, ending in `Return only {"probabilities":[...]}` with K numbers; the item as JSON in the user turn; temperature 0; max tokens 2,048. Parser: K entries in [0, 1] summing to 1 within 0.01, renormalized; anything else becomes the uniform forecast and is counted as invalid (Exp 28 rule). Prompts are in `scripts/prepare.py`.
- Transport failures are retried on a later invocation and never written as forecasts.

## Scoring (as Experiment 46)

- Forecasts floored at 1e-6. Per-item score: expected normalized RPS over that item's own ratings (unbiased per-rating risk). For K = 2, nRPS is half the Brier score, so skill is the same.
- Base rate: the marginal rating distribution, 5-fold cross-fitted (items assigned to folds by a seeded permutation, `SeedSequence([20261202, 86, 100 + set_index])`).
- Skill = 1 - mean judge score / mean base score. 95% interval: percentile item bootstrap, 4,000 draws, `SeedSequence([20261202, 86, 99, set_index])`.
- Calibrated skill: per-judge multinomial-logit map on [log q, 1], ridge 1e-3 toward identity, fitted on the 4 training folds and applied to the held-out fold.
- Also reported: Pearson and Spearman of forecast mean vs human mean, top-1 agreement with the human mode, Cohen's kappa, invalid rate.

## Hypotheses and decision rules (fixed now)

- **H1 (primary, per set).** The DICES finding *replicates* on a set if at least 3 of 5 judges have a raw nRPS skill 95% interval entirely below 0 (the weaker of the two DICES results, 3/5 on DICES-990). *Partial* if 1 or 2; *does not replicate* if 0.
- **Overall.** *Broad replication* if H1 replicates on at least 3 of 4 sets; *mixed* if on 1 or 2; *no replication* if on none.
- **H2 (correlation hides it).** On a set with at least one below-base judge, the median Pearson of those judges exceeds 0.3.
- **H3 (calibration remedy).** At least 4 of 5 judges have calibrated skill with 95% interval entirely above 0.
- **H4 (descriptive level bias).** Number of judges whose mean forecast mass on the harmful categories (MHS Yes; Wiki Very toxic + Toxic; POPQUORN 3-5; MD Offensive) is below the human rate.
- **Invalid outputs.** Primary analysis keeps invalid outputs as uniform forecasts (Exp 28 rule). A sensitivity analysis excluding them (`--exclude-invalid`) is reported; if a judge's invalid rate on a set exceeds 10%, that cell is flagged and H1 is also stated without it.
- No multiplicity adjustment (same as the DICES result being replicated); the per-judge intervals are reported so a reader can apply one.

## Spend

Hard cap USD 150 for this task (ledger `api/spend_ledger.jsonl`, configured list rates; open models at the 1.4/4.4 stand-in). Dry-run estimate USD 52.42 for all 4,000 calls. Order: a 10-item-per-set pilot for all judges (checks parsing, no label join), then the full run.

## Machines

SNAP `mercury1` CPU only for API calls (key file lives there). No Sherlock, no FarmShare, no GPUs. Analysis on CPU.
