# Experiment 94 PROTOCOL (preregistration): confirmatory H4 on four never-used rating sets with six open-weight judges | 12-13-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/PROTOCOL.md>

Written and committed **before any judge forecast on these sets was scored against human labels.** Before this commit, only a 48-item elicitation smoke test was run (Qwen2.5-1.5B-Instruct), which checked that the label-token probability mass is near 1. No score, correlation or selection number was computed. Run by Grok Bot for Brando Miranda.

## Why
Exp 92 left H4 (choosing a judge by a strictly proper score beats choosing it by correlation, for as-is deployment) **inconclusive** as preregistered. A post hoc 10-split rerun favoured proper selection over Spearman selection in 5 of 9 sets one-sided and 3 of 9 two-sided, and over Pearson selection in 1 of 9. Those sets were already seen. This experiment is a fresh confirmatory test on data never used in the repo, with every analysis choice fixed now.

## Data (never used before in this repo)
Verified on 12-13-2026 with `git grep -il` over `origin/main`: Humicroedit, SBIC and DynaSent appear only in catalogs or survey notes, never as judged data. Pavlick and Kwiatkowski was used in Exp 82, so it is excluded. CIFAR-10H needs an image model, so it is excluded from this family.

| set | source | items | ratings per item | label scale used |
|---|---|---|---|---|
| `humicroedit` | SemEval-2020 Task 7, subtask 1, test split | 3,024 | 5 (min 5) | funniness 0, 1, 2, 3 (ordinal, K = 4) |
| `sbic_offensive` | Social Bias Frames v2, test split, `offensiveYN` | 4,087 posts with at least 3 ratings | 3.95 mean (min 3) | no / maybe / yes (ordinal, K = 3) |
| `dynasent_r1` | DynaSent v1.1 round 1 (Yelp) test | 3,600 | 5 | negative < neutral or mixed < positive (ordinal, K = 3) |
| `dynasent_r2` | DynaSent v1.1 round 2 (Dynabench) test | 720 | 5 | same |

DynaSent workers chose among positive, negative, neutral and mixed. For an ordinal valence scale, neutral and mixed are both coded as the midpoint. This choice is fixed here; the 4-way counts are also stored (`counts4`) but not used in any test. Items are clustered by item (each item is its own group). DynaSent R1 and R2 come from the same family, so the four sets form three families; family counts are reported next to set counts.

## Judges (fixed list, all open weights, run locally on SNAP GPUs, USD 0)
`meta-llama/Llama-3.1-8B-Instruct`, `google/gemma-3-12b-it`, `Qwen/Qwen2.5-7B-Instruct`, `Qwen/Qwen2.5-1.5B-Instruct`, `microsoft/Phi-3.5-mini-instruct`, `mistralai/Mistral-7B-Instruct-v0.3`.

Forecast = the next-token probabilities, after the chat template and generation prompt, of the label digits (the bare digit plus its leading-space variant), renormalized over the labels. bf16, one forward pass, no sampling. For DynaSent the 4 option probabilities are collapsed to 3 (neutral + mixed). Prompts are in `scripts/run_judges.py` and are fixed now.

**Elicitation gate (applied before scoring).** A judge is replaced by `allenai/OLMo-2-1124-7B-Instruct` only if its median label-token mass on a set is below 0.5, or it fails to load. Any replacement is logged.

Probabilities are floored as in Exp 92: p -> (1 - K 1e-6) p + 1e-6.

## Primary test (H4c)
Analysis code is a copy of the Exp 92 Part 3 replicate function (`rep_task` in Exp 92 `scripts/run_exp92.py`) with only these settings changed:
- **10 random pool/test splits per bootstrap replicate** (Exp 92 Amendment 01 used 2).
- **1,000 item-clustered bootstrap replicates** at n = 100 (primary) and n = 25 (secondary).
- **Proper score: nRPS** (ordinal) on all four sets. Skill = 1 - score / base-rate score, where the base rate is the pooled human label distribution of the pool half.
- Each replicate draws n distinct pool items, each with **one** human rating sampled from its empirical distribution. The selectors are computed from those n single ratings:
  - **A (Spearman):** Spearman between the judge's expected label E_q[y] and the sampled rating.
  - **AP (Pearson):** Pearson between E_q[y] and the sampled rating.
  - **C (raw proper):** mean nRPS of the judge's raw forecast against the one-hot rating (lower is better).
- Ties are broken at random. A constant forecast gets correlation minus infinity (undefined), as in Exp 92.
- **Target (as-is deployment):** the raw nRPS of the selected judge on the test half, evaluated against each test item's full empirical distribution. Regret is measured against the best judge on that test half, in skill points (100 x skill).

**Estimand per set s and comparator c in {Spearman, Pearson}:** Delta(s, c) = regret(c-selected) - regret(raw-proper-selected). Positive means proper selection is better.
- 95% interval: percentile of the replicate means (each replicate averages its 10 splits).
- **Two-sided p** = min(1, 2 min(P(Delta* <= 0), P(Delta* >= 0))) over replicates.
- **Holm** across the 4 sets, separately for each comparator, alpha = 0.05.

## Decision rule (fixed now)
For each comparator c:
- **CONFIRMED vs c:** at least 3 of 4 sets are Holm-significant with Delta > 0, and no set is Holm-significant with Delta < 0.
- **REFUTED vs c:** at least 1 set is Holm-significant with Delta < 0, **or** in at least 3 of 4 sets the upper end of the 95% interval is below +1.0 skill point (the advantage is practically absent).
- **INCONCLUSIVE vs c:** otherwise.

**Overall H4 verdict:**
- **CONFIRMED** if confirmed against both Spearman and Pearson.
- **CONFIRMED AGAINST SPEARMAN ONLY** (partial) if confirmed against Spearman and not against Pearson.
- **REFUTED** if refuted against both.
- **INCONCLUSIVE** otherwise.

## Secondary (reported, not part of the verdict)
1. n = 25, same rule.
2. TVD target (non-circular: neither selector optimizes it).
3. Kappa and accuracy (argmax) selectors versus raw proper.
4. H3: Spearman-then-recalibrate versus cross-validated calibrated proper selection (B), on the calibrated-target regret. Equivalence is shown only if the 95% interval lies inside +/-1 point. The calibrator is the one fixed by Exp 93's PROTOCOL (or the Exp 92 calibrator if Exp 93 is not finished, stated in the README).
5. Descriptive H1: seen-data Spearman and raw nRPS skill per judge, with 2,000-replicate item bootstrap intervals.
6. Pooled mean Delta across the 4 sets, with the bootstrap interval of the mean over sets.

## QA
Plan QA by Cursor CLI and Gemini via agy (gemini-4-carbon, high effort) **before** the analysis script is run on real labels. Any change they cause is filed as AMENDMENT_01.md before results are read. Results QA by both before the README verdict is final.

## Compute and spend
SNAP skampere2 GPUs (shared node; no other user's jobs touched), CPU analysis on SNAP. No API calls, **USD 0**.
