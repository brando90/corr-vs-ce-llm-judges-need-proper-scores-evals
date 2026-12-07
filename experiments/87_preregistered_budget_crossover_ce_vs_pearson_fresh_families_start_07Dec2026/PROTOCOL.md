# Experiment 87 protocol (preregistered 12-07-2026, before any label join and before any scoring script is run on real data)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/87_preregistered_budget_crossover_ce_vs_pearson_fresh_families_start_07Dec2026/PROTOCOL.md>

**TLDR:** On four task families that no earlier experiment of this project trained or scored on (Measuring Hate Speech, Wikipedia Talk Toxicity, POPQUORN offensiveness, LeWiDi MD-Agreement), with five frozen frontier judges and **no new judge call ($0)**, does a cross-entropy-fit (CE-fit) calibration of the judge beat Pearson-fit and Pearson-then-calibrate on held-out ranked probability score (RPS) at rating budgets N = 8 to 512, and where does the advantage end? Run by ub9sc (ultimate brando9 scalable coworker, the assistant `ultimate_brando9`) for Brando Miranda, harness Claude Code headless worker, model claude-sonnet-5-5 for the code; all numbers come from CPU scripts in this folder. Task AT-3854, item 1 of the four next experiments.

## Why this experiment (what is new versus Exps 78, 79, 80, 81)

- Exp 28 and Exp 78 (a retrospective re-score of frozen predictions) found CE-fit ahead of Pearson-fit at small budgets. Exp 78's official preregistered verdict was inconclusive at 4,000 bootstrap draws (350 Holm-corrected tests cannot reach p < 0.05 with 4,000 draws). Its NOT preregistered 40,000-draw sensitivity analysis found CE ahead of Pearson-then-calibrate at 8 to 32 ratings (74 of 75 settings split budget) and Pearson-then-calibrate ahead at 64 or more ratings on panels with K >= 3 (26 of 108 settings reversed vs 17 for CE), most clearly on DICES. That crossover was found after seeing results, on ChaosNLI, DICES, UNT and HelpSteer2 data used throughout Experiments 21 to 77. **This experiment tests it with a frozen rule on four families never used for fitting or scoring in those experiments.**
- This protocol has no Holm threshold that the bootstrap resolution can make unreachable: decisions are cell counts (below) and the bootstrap has 20,000 draws.
- Exp 79 restated the human floor, Exp 80 (never launched) is a LoRA size grid, Exp 81 studies selection among judges. None tests the budget crossover on fresh families.

## Data and what "fresh" means

Items, ratings and the five judge forecast files are those of Exp 86 (task PPCI-25, Grok Bot): the item sample was fixed by `experiments/86_*/scripts/prepare.py` (seed `SeedSequence([20261202, 86, set_index])`, Amendment 01 superset) and the label-free requests (SHA-256 `251a05cb821aea87844dfc694d7d18ea2a935a18f5773903a2e50155989c7cc7`) and the five primary forecast files were committed in `c30cec0` **before any label join**; this experiment never sees a judge output that was produced after labels were known. I verified the five forecast files' SHA-256 before use (below).

| set id | items (K) | ratings per item | source |
|---|---|---|---|
| `mhs_hate` | 281 (3: No, Unclear, Yes) | about 156 (min 5) | Measuring Hate Speech, HF `ucberkeley-dlab/measuring-hate-speech` |
| `wiki_toxicity` | 350 (5: very toxic .. very healthy) | about 10 (min 8) | Wikipedia Talk Toxicity, figshare 4563973 |
| `popquorn_offensiveness` | 350 (5: 1 to 5) | about 9 (min 5) | POPQUORN, github `Jiaxin-Pei/potato-prolific-dataset` |
| `md_agreement` | 350 (2: Not offensive, Offensive) | exactly 5 | LeWiDi 2023 MD-Agreement, HF `tasksource/lewidi` |

Raw files are fetched by `scripts/fetch87.py` and checked against the SHA-256s in `experiments/86_*/manifest.json` (all seven matched on 12-07-2026 before this protocol was written). Per-item rating counts come from running Exp 86's `prepare.py` on those files into an off-repo directory; its `requests.jsonl` must again hash to `251a05cb...`. **Relationship to Exp 86:** Exp 86 (Grok Bot) owns its own preregistered question (do frontier judges score below the base rate); this experiment asks a different question of the same public labels, runs its own analysis, reads none of Exp 86's endpoint (below-base-rate skill, H1 to H4), and is not a substitute for it. The labels are public; the only shared object is the label-free forecasts.

Excluded as not fresh: ChaosNLI (SNLI, MNLI-m, alphaNLI), DICES-350/990, UNT homework, HelpSteer2 (all analysed in Experiments 21 to 81).

## Judges

The five Exp 86 judges, GPT-6 Astra, Claude Opus 5.5, Kimi K3, GLM 5.3, DeepSeek V4.1 Flash (Stanford AI API Gateway, temperature 0, verbalized probability vector, max 2,048 tokens), **primary forecasts as committed** (`api/forecasts/<judge>.jsonl`; invalid outputs stay the uniform forecast, the Exp 28 rule). The secondary truncation re-query files are not used. Invalid or refused outputs per cell are reported (`results/forecast_status.csv`); a cell above 5% invalid is flagged and the verdicts are also stated without flagged cells. A cell is one (set, judge) pair: 4 x 5 = 20 cells.

## Methods compared (exactly as `experiments/28_*/analysis/lib28.py`, copied to `scripts/lib87.py`)

All methods are fit on the training ratings only and applied to held-out items.
- **CE-fit:** among the 27 fixed transforms of the judge's probability vector (power 0.5/1/2 x location shift x spread, identity first), pick the one with the lowest training cross-entropy against the sampled ratings.
- **Pearson-fit (raw Pearson):** pick the transform whose expected score has the highest training Pearson correlation with the item mean rating (equally spaced scores 0..K-1); its probabilities are used as is. The code of Exp 28 has no separate "raw Pearson"; this is that selection with no calibration.
- **Pearson-then-calibrate (`pcal`):** Pearson-fit transform, then four training quantile bins of its expected score, each bin's smoothed rating histogram (add 0.5) as the forecast. This is the Exp 28 version; the Exp 78 continuous ridge version is a secondary sensitivity (not run unless a reviewer asks).
- Reference arms: RPS-fit, uniform, pooled training histogram (`hist`).

## Design

- Splits: 5 folds over items (each item is its own group; seed `SeedSequence([20261207, 87, 100 + set_index])`). Training pool = the other 4 folds (about 280 items for 350-item sets, 224 for MHS).
- Budgets N = 8, 16, 32, 64, 128, 256 ratings, **one rating per item** (N distinct training items, rating drawn from the item's own empirical distribution), and N = 512 as **256 items x 2 ratings** (without replacement; a different design from the d = 1 cells and reported separately). A cell is skipped, never truncated, if N/d exceeds the training pool: MHS has no N = 256 or 512 cell.
- 200 independent training draws per fold and budget, seeds `SeedSequence([20261207, 87, 200 + set_index, fold, d])`.
- Test score of a draw: held-out items scored against their **full** empirical rating distribution (the unbiased expected per-rating risk), averaged over the 200 draws, one number per item and budget.
- Metrics: RPS (primary), cross-entropy (CE), total variation distance (TVD), all lower is better; Spearman and Pearson of expected score vs human mean (secondary columns); top-1 agreement. Reference values in `results/scores_absolute.csv`: uniform and pooled histogram scores.
- Intervals: item-clustered paired bootstrap over held-out items, **20,000 draws**, simultaneous (max-t) across the budgets of a cell, 97.5% one-sided in each direction (`simultaneous_lower`, as Exp 28), seed `SeedSequence([20261207, 87, 999])`. Differences always subtract the **same metric on the same items**: "test RPS of the comparator minus test RPS of the CE-fit judge; positive means the CE-fit judge is better".
- A per-cell, per-budget verdict is `ce_better` (simultaneous lower > 0), `comparator_better` (reverse lower > 0) or `indeterminate`.

## Hypotheses and decision rules (fixed now; RPS, 20 cells unless a budget has fewer feasible cells)

- **H87-1.** At N = 16, CE-fit is `ce_better` than raw Pearson-fit in at least 70% of cells and raw Pearson is `comparator_better` in at most 10%.
- **H87-2.** At N = 16, CE-fit is `ce_better` than Pearson-then-calibrate in at least 50% of cells.
- **H87-4.** At N = 256, CE-fit is `ce_better` than raw Pearson-fit in at least 70% of the 15 feasible cells.
- **Claim C (the paper's claim under test): "CE-fit beats Pearson-then-calibrate at every budget up to 256 ratings."** SUPPORTED if `ce_better` in at least 70% of feasible cells at every N <= 256; REFUTED if Pearson-then-calibrate is `comparator_better` in at least 30% of feasible cells at N = 256; otherwise MIXED. N = 512 and the CE and TVD versions are reported descriptively with the same classification.
- Descriptive, not decided: per set and per judge counts; the smallest budget from which Pearson-then-calibrate has a lower mean RPS than CE-fit at all larger budgets (point estimate, no interval), median over cells; results with flagged cells removed; equal-weight pooling over sets.
- Prior expectation, stated before seeing labels (from Exp 78's post-hoc rerun): H87-1 and H87-2 hold; Claim C is MIXED or REFUTED at N = 256. If instead Claim C is SUPPORTED, the post-hoc Exp 78 crossover did not generalize to these families.

## Checks and QA

`tests/test_exp87.py` (synthetic data only) re-implements the 27-transform grid, CE-fit, Pearson-fit and Pearson-then-calibrate with plain loops and requires parity with the vectorized code, skip-not-truncate and determinism; it passed on 12-07-2026 before this commit. After results: mega QA (Gemini 4 Carbon high via Antigravity, Claude Code, Codex xhigh, Grok) with each finding and the fix recorded in `qa/`, results stated with model and harness.

## Stated limits

Judge forecasts are verbalized (no native probabilities); one frozen prompt per set; five judges are not a sample of judges; labels are public and may be in the judges' training data (contamination cannot be excluded for any public set); N = 512 uses a different design; the same item-level bootstrap does not resample the training draws; four families, one of them (MHS) with a small item pool.

## Spend and machines

$0: no model call, no API spend. CPU on skampere1 (Stanford). Python 3.12, numpy 2.2.6, scipy 1.17.1.

## Input fingerprints (12-07-2026, before any label join)

| file | SHA-256 |
|---|---|
| `experiments/86_*/requests.jsonl` | 251a05cb821aea87844dfc694d7d18ea2a935a18f5773903a2e50155989c7cc7 |
| `api/forecasts/claude-opus-5-5.jsonl` | bf56e1936d417911ab66d0cf0c71d7d316aaac34ac0f0d2521221114d495df48 |
| `api/forecasts/deepseek-v4.1-flash.jsonl` | 64d426265b261a335221d3830a8c9b74a0a63601291409020bd81f4fadd3f6fb |
| `api/forecasts/glm-5.3.jsonl` | 06e543accbc65acee5843214bb242e92863c60436780858e006b91b672c9e850 |
| `api/forecasts/gpt-6-astra.jsonl` | 1005eeffde3c7f57e57ca4426fac5d33264ba49cb4abc2a4cf47ae557cab7022 |
| `api/forecasts/kimi-k3.jsonl` | d9e830bf3c96c8124971f7884b86a63655d02280426e2e89d230aaed5cd56623 |
