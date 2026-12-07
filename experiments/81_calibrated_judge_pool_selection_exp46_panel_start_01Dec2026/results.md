# Experiment 81 results: judge-pool selection regret on the complete Experiment 46 panel (12-01-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/81_calibrated_judge_pool_selection_exp46_panel_start_01Dec2026/results.md>

**Run by:** Claude Opus 5.5 (`claude-opus-5-5`), effort high, in the Claude Code CLI (personal lane), on `skampere2.stanford.edu`, CPU only
(`CUDA_VISIBLE_DEVICES=""`, zero GPUs touched), the four provider API keys unset, no model calls, **API spend $0.00**. Judges (all
forecasts frozen from earlier experiments): 5 frontier judges via the **Stanford AI API Gateway**, one verbalized call per item
(Experiment 28); **G-Eval GPT-4**, 20 sampled grades per summary (Experiment 23); 6 small open-weight models under **llama-cpp-python**
`Q4_K_M`, **native** label-token probabilities and **verbalized** (Experiment 46). Full list in "Models and harnesses" below.

**As of:** 12-01-2026, 14:11 PST (last write of the results; wording corrected afterwards after a QA review, no number changed). Protocol: [`PROTOCOL.md`](PROTOCOL.md) (committed in `e092800` before any analysis code existed);
open details fixed before the first real-data run: [`ANALYSIS_DECISIONS.md`](ANALYSIS_DECISIONS.md). Reading guide:
[`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md). Every number in the tables below is printed by a script in `scripts/` into
`results/` (sources named per table). The counts in the running text are **not** script output; they were computed by hand from
`results/draws_primary.csv.gz` and `results/cells.csv`: the `path_C` and oracle pick counts for `qwen2.5-0.5b|native` (Bottom line item 5), the
`llama3.2-1b|verbalized` pick counts and the undefined-correlation counts (Caveat 6), and the 0 skipped / 200 completed draws and
the 5/5/5 `SummEval` R3 group counts. The headline table below is computed from `results/cells.csv` (unweighted means over the
settings of each hypothesis) and checked against `results/hypotheses.json`.

## Bottom line

**Pre-registered verdict: FAILURE of the proper-score-selection hypotheses.** H81-2 fails and H81-3 fails (`results/hypotheses.json`).
As `PROTOCOL.md` Section 6 requires in that case, stated without conditions: **even with 7 to 17 judges and even without inner-CV
noise, Pearson is at least as good as proper scores for discrete judge selection at n <= 60, so our claim rests strictly on
evaluation reporting, calibration, and end-to-end weight training, not discrete judge selection.**

Plain answer to the question asked: **raw proper-score selection (`path_C`) did not beat Pearson-then-calibrate (`path_A`) by the
pre-registered standard**. It needed formal wins (lower mean held-out primary score, Holm p < 0.05, interval excluding zero) in at least 14
of the 28 Regime R2 settings and got **10** (Pearson-then-calibrate won **3**; **15** had no significant difference). In the pre-calibrated
Regime R3 it needed at least 6 formal wins out of 21 and got **3** (Pearson selection won **0**).

What the data show beyond the verdict (these do not change it):

1. **The mandated sentence above is stronger than the measurements.** In R2, `path_C` has the lower mean regret in 21 of 28 settings and
   formally beats `path_A` in all 8 `DICES` settings (by 3.65 to 9.75 skill points) and on `MNLI-m` at n = 40 and 60 (2.33 and 2.32
   points). `path_A` formally wins only on `SummEval` consistency at n = 20, 40, 60 (by 17.49, 14.86, 15.40 points). In R3, proper-score
   selection has the lower mean regret in 18 of 21 settings but the differences are small (at most 4.84 points) and only 3 are Holm
   significant. So the result is **dataset-dependent**: proper-score selection is better on `DICES` (and `MNLI-m`), Pearson selection is
   better on `SummEval` consistency, and neither is reliably better elsewhere at these budgets. Under the protocol's own "mixed" clause
   (Holm-significant wins in both directions), this would read as mixed; the pre-registered precedence
   (`ANALYSIS_DECISIONS.md` D4) puts the failure rule first, and reading H81-2 by point counts (21 of 28) would also give "mixed".
2. **Experiment 59's direction replicates on the larger pool for the CV-calibrated path.** `path_A` formally beats `path_B` (3-fold CV
   calibrated proper score) in 23 of 28 R2 settings (family F2); `path_B` wins none.
3. **The `path_B` versus `path_C` contrast is consistent with inner-CV noise hurting `path_B`, but Mechanism M1 as pre-registered is NOT
   supported (H81-1 fails on one setting).** `path_C`
   has lower regret than `path_B` in 24 of 28 settings and formally beats it in 21 (F4; `path_B` wins 2, both `SummEval` consistency).
   `path_C` formally beats `random_pick` in 17 of 21 F6 settings, but `random_pick` formally beats `path_C` on `SummEval` consistency at
   n = 40 (+8.16 skill points [+1.70, +14.51], Holm p = 0.042). H81-1 requires zero such losses, so H81-1 fails.
4. **H81-4 holds:** `path_C` has lower regret than accuracy selection (`path_D`) in 15 of 16 `DICES`/`SummEval` settings (6 Holm
   significant, 0 the other way).
5. **Possible explanation, not tested, for why `SummEval` consistency goes the other way.** There (R2), `path_C` picks `qwen2.5-0.5b|native` (lowest raw risk) in 107 to 111
   of the 200 draws at every budget, a judge that is the calibrated test oracle in only 3 to 8 of the 200 draws; the oracle is mostly
   `gemma-2-2b|native`, `llama3.2-3b|native` or `G-Eval GPT-4` (`results/draws_primary.csv.gz`; the pick counts are hand-computed from it). A possible explanation, not tested here: raw
   proper-score selection penalizes miscalibration that the post-selection recalibration then removes, while correlation ignores it,
   so selecting on the raw score and then calibrating would be mismatched in this case. No analysis in this run isolates that cause.
6. **Not pre-registered as a decision: calibrating the winner on n <= 60 single ratings often hurts.** The raw `path_C` winner used
   *without* recalibration (`path_C_uncal`) has lower held-out regret than Pearson-then-calibrate in 25 of 28 R2 settings (interval below
   zero in 23, above zero in 3, all 3 `SummEval` consistency). For example, `ChaosNLI SNLI` at n = 20: `path_C_uncal` regret -6.73 skill
   points [-9.11, -4.22] against +15.15 [+13.10, +17.40] for `path_A`. This matches Experiment 56 (calibration needs about 100 single
   ratings per task) and is descriptive only.
7. **Robustness (secondary layer).** For 12 of the 13 formal wins in F1 (both directions), the secondary outer-group-bootstrap interval
   S-b includes zero; only `DICES-350` n = 10 stays below zero (S-b [-17.29, -2.21]). Per `PROTOCOL.md` Section 5, **none of the other
   formal wins in F1 is called robust**. The S-b construction is itself noisy (caveat 4), and S-a includes zero for every win.

## Pre-registered hypothesis decisions (primary layer; `results/hypotheses.json`)

| hypothesis | rule (from `PROTOCOL.md` Section 6) | measured | decision |
|---|---|---|---|
| H81-1 | R2: `path_C` lower regret than `path_B` in >= 18 of 28 (point) AND >= 10 Holm-significant wins in F4 AND no Holm-significant loss to `random_pick` in F6 | 24 of 28; 21 wins (2 losses); 1 loss to `random_pick` (`SummEval` consistency, n = 40) | **fails** |
| H81-2 | R2: `path_C` beats `path_A` in >= 14 of 28 settings (formal "beats", F1) | 10 wins, 3 losses, 15 no difference (point: 21 of 28 lower) | **fails** |
| H81-3 | R3 (pre-calibrated, no recalibration): proper-score selection lower regret than Pearson selection in >= 12 of 21 (point) AND >= 6 Holm-significant wins in F3 | 18 of 21; 3 wins, 0 losses | **fails** |
| H81-4 | `path_C` lower regret than `path_D` in >= 12 of 16 F5 settings (point; Holm count reported) | 15 of 16 (6 Holm-significant wins, 0 losses) | **holds** |
| Verdict | failure if H81-2 and H81-3 both fail; success if H81-1 and (H81-2 or H81-3) | H81-2 and H81-3 fail | **failure** (Pearson-then-calibrate at least as good for discrete selection by the pre-registered standard) |

### Headline table: nRPS, CE, TVD first, then regret and counts (unweighted means over the settings of each hypothesis)

Source: `results/cells.csv` (means of the per-cell values over the listed settings), counts from `results/hypotheses.json`. Each cell is
"first-named path / second-named path"; nRPS, CE (nats) and TVD are for the chosen judge on held-out test items (lower is better); regret
is in skill points (lower is better). "Holm wins" are Holm-significant wins in the family (first path wins / second path wins); the
remaining settings are ties. Each mean pools all the budgets of its setting set (R2 has 7 sets x 4 budgets = 28 settings); the per-setting
and per-budget values are in `results/cells.csv`.

hypothesis | comparison (setting set) | nRPS | CE (nats) | TVD | regret, skill points | point count (first path lower) | Holm wins (first / second) | decision
---|---|---|---|---|---|---|---|---
H81-1 | path_C vs path_B (R2, 28 settings) | 0.181 / 0.197 | 1.605 / 1.826 | 0.270 / 0.296 | 16.03 / 22.70 | 24 of 28 (needed 18) | 21 / 2 (needed 10) | **fails** (also needs 0 Holm losses to `random_pick` in F6; there is 1)
H81-2 | path_C vs path_A (R2, 28 settings) | 0.181 / 0.184 | 1.605 / 1.736 | 0.270 / 0.275 | 16.03 / 16.26 | 21 of 28 | 10 / 3 (needed 14) | **fails** (the point reading would hold)
H81-3 | path_C vs path_A, R3 no recalibration (21 settings) | 0.158 / 0.159 | 0.990 / 1.005 | 0.229 / 0.234 | 9.19 / 10.08 | 18 of 21 (needed 12) | 3 / 0 (needed 6) | **fails**
H81-4 | path_C vs path_D (R2, `DICES` x 2 and `SummEval` x 2, 16 settings) | 0.195 / 0.200 | 1.830 / 1.880 | 0.302 / 0.312 | 20.55 / 25.90 | 15 of 16 (needed 12) | 6 / 0 | **holds**

These unweighted means pool settings with very different scales and are a summary, not a decision quantity; the decisions rest on the
counts. For H81-2 and H81-3 the mean nRPS, CE and TVD of the two paths are close (for example nRPS 0.181 against 0.184 in R2). The R2 native-only plus frontier 11-judge sub-table (Regime R2n, 20
settings) required by `PROTOCOL.md` Section 4.1 is not printed as a panel table here; only its count row (R2n | path_C vs path_A) is in
the descriptive table above, and the full per-path values (nRPS, CE, TVD and the other metrics) for R2n at every budget are in
`results/cells.csv` (regime `R2n`) and `results/pairs.csv`.

Primary layer: 200 random group-disjoint splits per cell (all 200 completed in every cell; 0 skipped), paired bootstrap over splits
with B = 4,000, two-sided `(r + 1)/(B + 1)` p-values, Holm-Bonferroni inside each family (F1 to F6: 28 + 28 + 21 + 28 + 16 + 21 = 142
tests; the smallest attainable Holm p is 28 x 2/4001 = 0.014).

## Tables

Source: `results/families.csv`, `results/pairs.csv`, `results/cells.csv`, printed by `scripts/make_results_tables.py` (copy: `results/results_md_tables.md`). Regret is in skill points (100 x regret; lower is better; 0 = picked the calibrated test oracle). Differences are X minus Y on the same draws (negative = X better). Every interval is a 95 percent percentile interval over the 200 splits (B = 4,000). Metric columns are for the chosen judge on held-out test items: ranked probability score (RPS) divided by K - 1 (nRPS), cross-entropy (CE, nats) and total variation distance (TVD) first, then Brier, regret, Spearman, Pearson, individual-rating accuracy, top-1 agreement and the oracle-pick rate.

Note on the F1 to F6 tables below: they carry only the regret difference (the regret is the matched proper score, Brier on `ChaosNLI` and
nRPS on `DICES`/`SummEval`, in skill points) and the Holm p. The nRPS, CE and TVD of every path are in the panel tables at the end of this
section and, for every budget, in `results/cells.csv`; the headline table above gives the nRPS, CE and TVD means for each hypothesis.
The panel tables show only R2 at n = 20 and 60, R3 at n = 20 and 40, and R1 at n = 20; the other budgets are in `results/cells.csv`.

### Family summary (Holm inside each family)

family | regime | comparison (X vs Y) | tests | X lower mean regret (point) | X formal wins | Y formal wins | formal wins whose secondary S-b interval includes 0
---|---|---|---|---|---|---|---
F1 | R2 | path_C vs path_A | 28 | 21 | 10 | 3 | 12 of 13
F2 | R2 | path_B vs path_A | 28 | 1 | 0 | 23 | 19 of 23
F3 | R3 | path_C|nocal vs path_A|nocal | 21 | 18 | 3 | 0 | 2 of 3
F4 | R2 | path_C vs path_B | 28 | 24 | 21 | 2 | 18 of 23
F5 | R2 | path_C vs path_D | 16 | 15 | 6 | 0 | 6 of 6
F6 | R2 | path_C vs random_pick | 21 | 19 | 17 | 1 | 12 of 18

### Descriptive comparisons (no family, no Holm; primary 95% CI over splits)

regime | X vs Y | settings | X lower (point) | CI entirely below 0 (X better) | CI entirely above 0 (Y better)
---|---|---|---|---|---
R1 | path_C vs path_A | 28 | 20 | 16 | 5
R1 | path_B vs path_A | 28 | 0 | 0 | 27
R1 | path_C vs path_B | 28 | 25 | 23 | 2
R1 | path_C vs random_pick | 28 | 26 | 21 | 2
R2n | path_C vs path_A | 20 | 18 | 13 | 0
R2 | path_C_uncal vs path_A | 28 | 25 | 23 | 3
R1 | path_C_uncal vs path_A | 28 | 26 | 23 | 2
R2 | path_E vs path_A | 28 | 9 | 0 | 4
R2 | path_A vs random_pick | 28 | 23 | 20 | 2
R3 | path_C|pooled vs path_A|pooled | 21 | 13 | 4 | 2
R3full | path_C|nocal vs path_A|nocal | 15 | 12 | 6 | 0
R3 | path_B|nocal vs path_A|nocal | 21 | 1 | 0 | 11
R3 | path_D|nocal vs path_A|nocal | 21 | 15 | 5 | 0

### Family F1 (R2): regret of path_C minus regret of path_A, skill points (negative = path_C better)

set | n | difference [primary 95% CI] | Holm p | formal winner | secondary S-b interval
---|---|---|---|---|---
ChaosNLI SNLI | 10 | -4.13 [-7.40, -1.06] | 0.169 | none | [-7.37, -0.89]
ChaosNLI SNLI | 20 | -2.00 [-4.28, +0.30] | 0.870 | none | [-4.31, +0.30]
ChaosNLI SNLI | 40 | -1.01 [-1.94, -0.12] | 0.270 | none | [-13.50, +11.48]
ChaosNLI SNLI | 60 | -0.56 [-1.20, +0.04] | 0.726 | none | [-9.47, +8.35]
ChaosNLI MNLI-m | 10 | -2.25 [-5.14, +0.63] | 1.000 | none | [-21.29, +16.80]
ChaosNLI MNLI-m | 20 | -2.89 [-4.91, -0.88] | 0.105 | none | [-16.97, +11.18]
ChaosNLI MNLI-m | 40 | -2.33 [-3.46, -1.26] | 0.014 | path_C | [-9.34, +4.69]
ChaosNLI MNLI-m | 60 | -2.32 [-3.09, -1.62] | 0.014 | path_C | [-8.84, +4.20]
ChaosNLI alphaNLI | 10 | -1.22 [-4.46, +1.90] | 1.000 | none | [-13.55, +11.11]
ChaosNLI alphaNLI | 20 | +0.53 [-1.10, +2.22] | 1.000 | none | [-1.12, +2.18]
ChaosNLI alphaNLI | 40 | -0.14 [-0.54, +0.18] | 1.000 | none | [-9.47, +9.18]
ChaosNLI alphaNLI | 60 | -0.15 [-0.35, +0.02] | 0.870 | none | [-3.69, +3.39]
DICES-350 | 10 | -9.75 [-13.31, -6.28] | 0.014 | path_C | [-17.29, -2.21]
DICES-350 | 20 | -8.24 [-10.65, -6.02] | 0.014 | path_C | [-17.22, +0.74]
DICES-350 | 40 | -5.45 [-6.71, -4.26] | 0.014 | path_C | [-15.49, +4.58]
DICES-350 | 60 | -3.65 [-4.48, -2.85] | 0.014 | path_C | [-13.47, +6.18]
DICES-990 | 10 | -8.23 [-11.67, -5.00] | 0.014 | path_C | [-34.79, +18.33]
DICES-990 | 20 | -6.34 [-8.44, -4.32] | 0.014 | path_C | [-23.03, +10.34]
DICES-990 | 40 | -4.29 [-5.50, -3.17] | 0.014 | path_C | [-16.18, +7.61]
DICES-990 | 60 | -3.82 [-4.70, -2.96] | 0.014 | path_C | [-12.79, +5.15]
SummEval consistency | 10 | +12.64 [+3.25, +22.82] | 0.060 | none | [-64.91, +90.19]
SummEval consistency | 20 | +17.49 [+10.87, +24.41] | 0.014 | path_A | [-72.14, +107.11]
SummEval consistency | 40 | +14.86 [+9.25, +20.59] | 0.014 | path_A | [-68.67, +98.39]
SummEval consistency | 60 | +15.40 [+11.17, +19.97] | 0.014 | path_A | [-52.58, +83.39]
SummEval relevance | 10 | +2.56 [-0.87, +6.29] | 1.000 | none | [-17.61, +22.72]
SummEval relevance | 20 | -1.35 [-3.97, +1.26] | 1.000 | none | [-28.89, +26.18]
SummEval relevance | 40 | +0.27 [-1.82, +2.38] | 1.000 | none | [-20.00, +20.55]
SummEval relevance | 60 | -0.08 [-1.51, +1.38] | 1.000 | none | [-20.94, +20.79]

### Family F2 (R2): regret of path_B minus regret of path_A, skill points (negative = path_B better)

set | n | difference [primary 95% CI] | Holm p | formal winner | secondary S-b interval
---|---|---|---|---|---
ChaosNLI SNLI | 10 | +14.51 [+10.31, +18.91] | 0.014 | path_A | [+10.14, +18.89]
ChaosNLI SNLI | 20 | +10.90 [+7.57, +14.36] | 0.014 | path_A | [+0.61, +21.19]
ChaosNLI SNLI | 40 | +3.81 [+2.22, +5.50] | 0.014 | path_A | [-15.03, +22.65]
ChaosNLI SNLI | 60 | +1.83 [+0.72, +3.01] | 0.014 | path_A | [-10.04, +13.70]
ChaosNLI MNLI-m | 10 | +5.76 [+2.36, +9.24] | 0.016 | path_A | [-20.03, +31.54]
ChaosNLI MNLI-m | 20 | +6.77 [+4.41, +9.05] | 0.014 | path_A | [-14.16, +27.69]
ChaosNLI MNLI-m | 40 | +5.96 [+4.52, +7.47] | 0.014 | path_A | [-6.72, +18.64]
ChaosNLI MNLI-m | 60 | +2.23 [+1.18, +3.30] | 0.014 | path_A | [-7.50, +11.95]
ChaosNLI alphaNLI | 10 | +21.99 [+15.87, +28.37] | 0.014 | path_A | [+15.71, +28.26]
ChaosNLI alphaNLI | 20 | +8.63 [+5.29, +12.25] | 0.014 | path_A | [+5.12, +12.14]
ChaosNLI alphaNLI | 40 | +0.44 [-0.30, +1.17] | 0.954 | none | [-16.28, +17.17]
ChaosNLI alphaNLI | 60 | +0.24 [-0.23, +0.69] | 0.954 | none | [-7.28, +7.76]
DICES-350 | 10 | +9.11 [+4.75, +13.63] | 0.014 | path_A | [-13.23, +31.44]
DICES-350 | 20 | +8.11 [+5.21, +11.08] | 0.014 | path_A | [-11.22, +27.44]
DICES-350 | 40 | +4.76 [+3.24, +6.26] | 0.014 | path_A | [-12.21, +21.72]
DICES-350 | 60 | +3.42 [+2.37, +4.51] | 0.014 | path_A | [-8.14, +14.98]
DICES-990 | 10 | +10.74 [+6.85, +14.98] | 0.014 | path_A | [-31.94, +53.41]
DICES-990 | 20 | +9.18 [+6.27, +12.18] | 0.014 | path_A | [-11.80, +30.17]
DICES-990 | 40 | +5.38 [+3.98, +6.77] | 0.014 | path_A | [-13.34, +24.10]
DICES-990 | 60 | +2.77 [+1.74, +3.82] | 0.014 | path_A | [-10.73, +16.27]
SummEval consistency | 10 | +4.99 [-3.36, +13.54] | 0.954 | none | [-94.47, +104.45]
SummEval consistency | 20 | +15.74 [+8.02, +23.49] | 0.014 | path_A | [-80.56, +112.05]
SummEval consistency | 40 | -0.41 [-5.51, +4.43] | 0.954 | none | [-89.89, +89.08]
SummEval consistency | 60 | +5.78 [+0.85, +11.50] | 0.120 | none | [-80.61, +92.17]
SummEval relevance | 10 | +6.98 [+3.54, +10.49] | 0.014 | path_A | [-23.29, +37.24]
SummEval relevance | 20 | +4.42 [+1.50, +7.53] | 0.021 | path_A | [-23.71, +32.56]
SummEval relevance | 40 | +3.12 [+1.01, +5.21] | 0.033 | path_A | [-21.15, +27.40]
SummEval relevance | 60 | +3.12 [+1.66, +4.64] | 0.014 | path_A | [-21.09, +27.32]

### Family F3 (R3): regret of path_C|nocal minus regret of path_A|nocal, skill points (negative = path_C|nocal better)

set | n | difference [primary 95% CI] | Holm p | formal winner | secondary S-b interval
---|---|---|---|---|---
ChaosNLI SNLI | 10 | -3.68 [-5.49, -1.77] | 0.010 | path_C|nocal | [-15.40, +8.04]
ChaosNLI SNLI | 20 | -1.59 [-3.03, -0.09] | 0.539 | none | [-16.39, +13.21]
ChaosNLI SNLI | 40 | -1.35 [-2.46, -0.29] | 0.221 | none | [-13.79, +11.09]
ChaosNLI MNLI-m | 10 | -0.11 [-1.26, +1.04] | 1.000 | none | [-11.00, +10.79]
ChaosNLI MNLI-m | 20 | -0.02 [-0.99, +1.04] | 1.000 | none | [-10.12, +10.08]
ChaosNLI MNLI-m | 40 | -0.16 [-1.03, +0.72] | 1.000 | none | [-10.13, +9.81]
ChaosNLI alphaNLI | 10 | -4.84 [-7.74, -2.02] | 0.028 | path_C|nocal | [-7.70, -1.98]
ChaosNLI alphaNLI | 20 | -0.82 [-1.70, -0.17] | 0.072 | none | [-16.50, +14.85]
ChaosNLI alphaNLI | 40 | -0.14 [-0.45, +0.18] | 1.000 | none | [-9.67, +9.38]
DICES-350 | 10 | +0.58 [-0.18, +1.40] | 1.000 | none | [-13.02, +14.18]
DICES-350 | 20 | -0.94 [-1.82, -0.04] | 0.565 | none | [-7.82, +5.94]
DICES-350 | 40 | -1.23 [-1.86, -0.65] | 0.010 | path_C|nocal | [-13.64, +11.19]
DICES-990 | 10 | -0.20 [-1.00, +0.62] | 1.000 | none | [-12.40, +12.01]
DICES-990 | 20 | +0.11 [-0.55, +0.78] | 1.000 | none | [-10.63, +10.85]
DICES-990 | 40 | -0.75 [-1.43, -0.02] | 0.565 | none | [-10.25, +8.74]
SummEval consistency | 10 | +3.06 [-0.58, +7.03] | 1.000 | none | missing
SummEval consistency | 20 | -3.25 [-6.68, -0.45] | 0.300 | none | missing
SummEval consistency | 40 | -0.37 [-2.97, +2.09] | 1.000 | none | missing
SummEval relevance | 10 | -1.81 [-3.35, -0.36] | 0.296 | none | missing
SummEval relevance | 20 | -0.24 [-1.41, +1.02] | 1.000 | none | missing
SummEval relevance | 40 | -0.93 [-2.23, +0.28] | 1.000 | none | missing

### Family F4 (R2): regret of path_C minus regret of path_B, skill points (negative = path_C better)

set | n | difference [primary 95% CI] | Holm p | formal winner | secondary S-b interval
---|---|---|---|---|---
ChaosNLI SNLI | 10 | -18.64 [-22.92, -14.55] | 0.014 | path_C | [-32.53, -4.76]
ChaosNLI SNLI | 20 | -12.90 [-16.04, -9.83] | 0.014 | path_C | [-35.77, +9.96]
ChaosNLI SNLI | 40 | -4.82 [-6.45, -3.31] | 0.014 | path_C | [-23.66, +14.02]
ChaosNLI SNLI | 60 | -2.39 [-3.50, -1.41] | 0.014 | path_C | [-14.67, +9.89]
ChaosNLI MNLI-m | 10 | -8.00 [-11.42, -4.54] | 0.014 | path_C | [-37.34, +21.33]
ChaosNLI MNLI-m | 20 | -9.66 [-12.04, -7.15] | 0.014 | path_C | [-24.28, +4.96]
ChaosNLI MNLI-m | 40 | -8.28 [-9.92, -6.70] | 0.014 | path_C | [-16.40, -0.17]
ChaosNLI MNLI-m | 60 | -4.55 [-5.51, -3.64] | 0.014 | path_C | [-16.59, +7.49]
ChaosNLI alphaNLI | 10 | -23.21 [-29.53, -17.13] | 0.014 | path_C | [-29.45, -16.97]
ChaosNLI alphaNLI | 20 | -8.11 [-11.98, -4.55] | 0.014 | path_C | [-11.77, -4.44]
ChaosNLI alphaNLI | 40 | -0.59 [-1.31, +0.16] | 0.462 | none | [-19.54, +18.37]
ChaosNLI alphaNLI | 60 | -0.39 [-0.87, +0.09] | 0.462 | none | [-7.83, +7.04]
DICES-350 | 10 | -18.86 [-23.39, -14.30] | 0.014 | path_C | [-44.84, +7.11]
DICES-350 | 20 | -16.35 [-19.23, -13.67] | 0.014 | path_C | [-38.52, +5.83]
DICES-350 | 40 | -10.21 [-11.74, -8.74] | 0.014 | path_C | [-26.67, +6.25]
DICES-350 | 60 | -7.07 [-8.15, -6.00] | 0.014 | path_C | [-19.05, +4.92]
DICES-990 | 10 | -18.97 [-23.75, -14.63] | 0.014 | path_C | [-56.12, +18.18]
DICES-990 | 20 | -15.52 [-18.70, -12.40] | 0.014 | path_C | [-31.01, -0.04]
DICES-990 | 40 | -9.67 [-11.24, -8.21] | 0.014 | path_C | [-25.98, +6.65]
DICES-990 | 60 | -6.59 [-7.60, -5.61] | 0.014 | path_C | [-20.26, +7.08]
SummEval consistency | 10 | +7.65 [-3.40, +19.28] | 0.462 | none | [-75.17, +90.47]
SummEval consistency | 20 | +1.74 [-6.03, +9.46] | 0.660 | none | [-116.57, +120.06]
SummEval consistency | 40 | +15.27 [+9.01, +21.56] | 0.014 | path_B | [-88.42, +118.96]
SummEval consistency | 60 | +9.62 [+4.08, +14.83] | 0.014 | path_B | [-92.13, +111.37]
SummEval relevance | 10 | -4.42 [-8.45, -0.13] | 0.217 | none | [-24.02, +15.18]
SummEval relevance | 20 | -5.78 [-8.72, -2.77] | 0.014 | path_C | [-38.37, +26.82]
SummEval relevance | 40 | -2.85 [-4.84, -0.73] | 0.039 | path_C | [-30.28, +24.58]
SummEval relevance | 60 | -3.19 [-5.10, -1.34] | 0.014 | path_C | [-23.93, +17.55]

### Family F5 (R2): regret of path_C minus regret of path_D, skill points (negative = path_C better)

set | n | difference [primary 95% CI] | Holm p | formal winner | secondary S-b interval
---|---|---|---|---|---
DICES-350 | 10 | -2.95 [-6.74, +0.69] | 0.580 | none | [-7.81, +1.90]
DICES-350 | 20 | -2.67 [-4.82, -0.57] | 0.115 | none | [-17.66, +12.32]
DICES-350 | 40 | -1.80 [-2.90, -0.74] | 0.011 | path_C | [-11.40, +7.79]
DICES-350 | 60 | -1.60 [-2.27, -0.90] | 0.008 | path_C | [-9.62, +6.41]
DICES-990 | 10 | -1.19 [-4.24, +1.81] | 1.000 | none | [-35.32, +32.95]
DICES-990 | 20 | -0.25 [-1.90, +1.45] | 1.000 | none | [-16.91, +16.40]
DICES-990 | 40 | -0.80 [-1.64, +0.04] | 0.476 | none | [-11.58, +9.97]
DICES-990 | 60 | -0.70 [-1.44, +0.05] | 0.483 | none | [-4.10, +2.69]
SummEval consistency | 10 | -26.45 [-38.58, -14.84] | 0.008 | path_C | [-121.13, +68.23]
SummEval consistency | 20 | -23.73 [-32.57, -15.73] | 0.008 | path_C | [-92.53, +45.06]
SummEval consistency | 40 | -6.22 [-11.18, -1.18] | 0.115 | none | [-95.56, +83.13]
SummEval consistency | 60 | -9.87 [-13.41, -6.33] | 0.008 | path_C | [-88.15, +68.40]
SummEval relevance | 10 | -5.03 [-8.49, -1.74] | 0.008 | path_C | [-20.49, +10.43]
SummEval relevance | 20 | -2.13 [-4.49, +0.31] | 0.507 | none | [-28.73, +24.48]
SummEval relevance | 40 | -0.25 [-1.96, +1.52] | 1.000 | none | [-18.72, +18.22]
SummEval relevance | 60 | +0.07 [-1.14, +1.29] | 1.000 | none | [-18.83, +18.97]

### Family F6 (R2): regret of path_C minus regret of random_pick, skill points (negative = path_C better)

set | n | difference [primary 95% CI] | Holm p | formal winner | secondary S-b interval
---|---|---|---|---|---
ChaosNLI SNLI | 20 | -15.16 [-18.50, -11.84] | 0.010 | path_C | [-24.21, -6.11]
ChaosNLI SNLI | 40 | -16.88 [-19.23, -14.65] | 0.010 | path_C | [-28.96, -4.81]
ChaosNLI SNLI | 60 | -18.83 [-20.84, -16.76] | 0.010 | path_C | [-32.38, -5.28]
ChaosNLI MNLI-m | 20 | -5.59 [-8.20, -3.14] | 0.010 | path_C | [-19.53, +8.35]
ChaosNLI MNLI-m | 40 | -8.26 [-9.59, -6.90] | 0.010 | path_C | [-21.52, +4.99]
ChaosNLI MNLI-m | 60 | -10.01 [-11.11, -8.89] | 0.010 | path_C | [-21.09, +1.06]
ChaosNLI alphaNLI | 20 | -41.35 [-45.59, -37.10] | 0.010 | path_C | [-70.09, -12.61]
ChaosNLI alphaNLI | 40 | -35.47 [-39.21, -31.67] | 0.010 | path_C | [-57.08, -13.87]
ChaosNLI alphaNLI | 60 | -38.64 [-42.27, -35.14] | 0.010 | path_C | [-56.26, -21.03]
DICES-350 | 20 | -4.65 [-7.49, -1.94] | 0.010 | path_C | [-15.99, +6.69]
DICES-350 | 40 | -4.68 [-5.92, -3.45] | 0.010 | path_C | [-19.36, +9.99]
DICES-350 | 60 | -4.61 [-5.45, -3.75] | 0.010 | path_C | [-16.76, +7.54]
DICES-990 | 20 | -6.07 [-8.70, -3.47] | 0.010 | path_C | [-24.64, +12.49]
DICES-990 | 40 | -5.84 [-7.34, -4.34] | 0.010 | path_C | [-11.96, +0.27]
DICES-990 | 60 | -5.98 [-7.08, -4.88] | 0.010 | path_C | [-13.73, +1.77]
SummEval consistency | 20 | -11.37 [-22.96, -0.27] | 0.136 | none | [-120.34, +97.60]
SummEval consistency | 40 | +8.16 [+1.70, +14.51] | 0.042 | random_pick | [-128.71, +145.04]
SummEval consistency | 60 | +2.19 [-5.16, +9.34] | 0.547 | none | [-95.70, +100.09]
SummEval relevance | 20 | -5.19 [-8.60, -1.67] | 0.015 | path_C | [-35.28, +24.89]
SummEval relevance | 40 | -3.92 [-6.21, -1.65] | 0.010 | path_C | [-32.69, +24.84]
SummEval relevance | 60 | -1.61 [-3.38, +0.11] | 0.136 | none | [-28.98, +25.76]

### Regime R2 (valid pool), chosen judge on held-out test items, n = 20 and n = 60 (other budgets: `results/cells.csv`)

set | n | path | nRPS | CE (nats) | TVD | Brier | regret, skill points [95% CI] | Spearman | Pearson | ind. accuracy | top-1 agr. | oracle-pick rate
---|---|---|---|---|---|---|---|---|---|---|---|---
ChaosNLI SNLI | 20 | A Pearson, then calibrate | 0.158 | 1.602 | 0.281 | 0.583 | +15.15 [+13.10, +17.40] | 0.788 | 0.769 | 0.628 | 0.712 | 0.17
ChaosNLI SNLI | 20 | B 3-fold CV calibrated proper score | 0.181 | 1.918 | 0.325 | 0.650 | +26.05 [+23.23, +29.01] | 0.629 | 0.613 | 0.594 | 0.671 | 0.07
ChaosNLI SNLI | 20 | C raw proper score, then calibrate | 0.157 | 1.545 | 0.273 | 0.570 | +13.14 [+11.28, +15.12] | 0.770 | 0.758 | 0.637 | 0.727 | 0.18
ChaosNLI SNLI | 20 | C_uncal raw proper score, no calibration | 0.121 | 0.817 | 0.175 | 0.449 | -6.73 [-9.11, -4.22] | 0.882 | 0.875 | 0.689 | 0.814 | 0.18
ChaosNLI SNLI | 20 | D accuracy, then calibrate | 0.158 | 1.568 | 0.278 | 0.577 | +14.30 [+12.32, +16.33] | 0.769 | 0.754 | 0.637 | 0.729 | 0.17
ChaosNLI SNLI | 20 | E Spearman, then calibrate | 0.164 | 1.713 | 0.294 | 0.604 | +18.56 [+16.47, +20.79] | 0.761 | 0.738 | 0.618 | 0.702 | 0.14
ChaosNLI SNLI | 20 | random pick, then calibrate | 0.187 | 1.628 | 0.353 | 0.663 | +28.30 [+25.69, +31.05] | 0.479 | 0.474 | 0.534 | 0.584 | 0.07
ChaosNLI SNLI | 60 | A Pearson, then calibrate | 0.119 | 0.803 | 0.179 | 0.440 | +4.20 [+3.56, +4.87] | 0.897 | 0.896 | 0.693 | 0.811 | 0.21
ChaosNLI SNLI | 60 | B 3-fold CV calibrated proper score | 0.122 | 0.835 | 0.190 | 0.452 | +6.03 [+5.03, +7.14] | 0.880 | 0.875 | 0.686 | 0.800 | 0.14
ChaosNLI SNLI | 60 | C raw proper score, then calibrate | 0.118 | 0.797 | 0.176 | 0.437 | +3.64 [+3.14, +4.17] | 0.900 | 0.896 | 0.696 | 0.813 | 0.23
ChaosNLI SNLI | 60 | C_uncal raw proper score, no calibration | 0.110 | 0.681 | 0.147 | 0.409 | -0.91 [-1.46, -0.35] | 0.922 | 0.923 | 0.709 | 0.837 | 0.23
ChaosNLI SNLI | 60 | D accuracy, then calibrate | 0.118 | 0.801 | 0.178 | 0.437 | +3.72 [+3.15, +4.36] | 0.898 | 0.893 | 0.697 | 0.815 | 0.26
ChaosNLI SNLI | 60 | E Spearman, then calibrate | 0.120 | 0.810 | 0.182 | 0.444 | +4.68 [+3.96, +5.48] | 0.893 | 0.891 | 0.692 | 0.811 | 0.18
ChaosNLI SNLI | 60 | random pick, then calibrate | 0.155 | 0.994 | 0.291 | 0.553 | +22.47 [+20.52, +24.36] | 0.596 | 0.594 | 0.578 | 0.644 | 0.07
ChaosNLI MNLI-m | 20 | A Pearson, then calibrate | 0.213 | 1.902 | 0.325 | 0.720 | +16.00 [+14.27, +17.76] | 0.635 | 0.659 | 0.509 | 0.597 | 0.08
ChaosNLI MNLI-m | 20 | B 3-fold CV calibrated proper score | 0.228 | 1.990 | 0.360 | 0.763 | +22.76 [+20.85, +24.72] | 0.448 | 0.456 | 0.468 | 0.534 | 0.03
ChaosNLI MNLI-m | 20 | C raw proper score, then calibrate | 0.207 | 1.683 | 0.312 | 0.701 | +13.10 [+11.48, +14.76] | 0.652 | 0.666 | 0.520 | 0.626 | 0.14
ChaosNLI MNLI-m | 20 | C_uncal raw proper score, no calibration | 0.173 | 1.049 | 0.227 | 0.592 | -3.97 [-5.84, -1.93] | 0.779 | 0.792 | 0.554 | 0.691 | 0.14
ChaosNLI MNLI-m | 20 | D accuracy, then calibrate | 0.212 | 1.739 | 0.322 | 0.714 | +15.13 [+13.38, +16.91] | 0.618 | 0.628 | 0.510 | 0.606 | 0.08
ChaosNLI MNLI-m | 20 | E Spearman, then calibrate | 0.214 | 1.936 | 0.328 | 0.725 | +16.85 [+14.93, +18.92] | 0.645 | 0.657 | 0.507 | 0.592 | 0.07
ChaosNLI MNLI-m | 20 | random pick, then calibrate | 0.225 | 1.736 | 0.345 | 0.737 | +18.70 [+16.82, +20.74] | 0.372 | 0.389 | 0.450 | 0.502 | 0.07
ChaosNLI MNLI-m | 60 | A Pearson, then calibrate | 0.168 | 0.983 | 0.214 | 0.575 | +4.54 [+3.86, +5.28] | 0.777 | 0.804 | 0.551 | 0.677 | 0.20
ChaosNLI MNLI-m | 60 | B 3-fold CV calibrated proper score | 0.173 | 1.025 | 0.228 | 0.589 | +6.77 [+5.87, +7.71] | 0.723 | 0.748 | 0.539 | 0.654 | 0.12
ChaosNLI MNLI-m | 60 | C raw proper score, then calibrate | 0.162 | 0.951 | 0.199 | 0.560 | +2.22 [+1.84, +2.62] | 0.807 | 0.839 | 0.566 | 0.714 | 0.34
ChaosNLI MNLI-m | 60 | C_uncal raw proper score, no calibration | 0.159 | 0.903 | 0.185 | 0.546 | +0.06 [-0.51, +0.65] | 0.850 | 0.869 | 0.578 | 0.738 | 0.34
ChaosNLI MNLI-m | 60 | D accuracy, then calibrate | 0.167 | 0.970 | 0.211 | 0.571 | +3.93 [+3.30, +4.60] | 0.773 | 0.796 | 0.556 | 0.692 | 0.23
ChaosNLI MNLI-m | 60 | E Spearman, then calibrate | 0.168 | 0.981 | 0.214 | 0.575 | +4.51 [+3.86, +5.22] | 0.779 | 0.803 | 0.551 | 0.673 | 0.17
ChaosNLI MNLI-m | 60 | random pick, then calibrate | 0.189 | 1.094 | 0.269 | 0.624 | +12.23 [+11.13, +13.29] | 0.484 | 0.497 | 0.484 | 0.563 | 0.04
ChaosNLI alphaNLI | 20 | A Pearson, then calibrate | 0.139 | 0.688 | 0.147 | 0.278 | +7.97 [+6.44, +9.82] | 0.830 | 0.862 | 0.833 | 0.880 | 0.23
ChaosNLI alphaNLI | 20 | B 3-fold CV calibrated proper score | 0.161 | 0.797 | 0.173 | 0.322 | +16.61 [+13.23, +20.44] | 0.767 | 0.784 | 0.799 | 0.842 | 0.15
ChaosNLI alphaNLI | 20 | C raw proper score, then calibrate | 0.140 | 0.681 | 0.148 | 0.281 | +8.50 [+6.81, +10.47] | 0.826 | 0.854 | 0.828 | 0.875 | 0.22
ChaosNLI alphaNLI | 20 | C_uncal raw proper score, no calibration | 0.123 | 0.410 | 0.118 | 0.247 | +1.82 [+0.34, +3.46] | 0.862 | 0.886 | 0.839 | 0.886 | 0.22
ChaosNLI alphaNLI | 20 | D accuracy, then calibrate | 0.135 | 0.649 | 0.142 | 0.270 | +6.36 [+4.92, +7.98] | 0.839 | 0.874 | 0.837 | 0.884 | 0.26
ChaosNLI alphaNLI | 20 | E Spearman, then calibrate | 0.141 | 0.727 | 0.148 | 0.282 | +8.73 [+6.91, +10.88] | 0.837 | 0.857 | 0.829 | 0.877 | 0.24
ChaosNLI alphaNLI | 20 | random pick, then calibrate | 0.245 | 0.811 | 0.329 | 0.490 | +49.85 [+46.01, +53.64] | 0.290 | 0.296 | 0.602 | 0.614 | 0.07
ChaosNLI alphaNLI | 60 | A Pearson, then calibrate | 0.115 | 0.403 | 0.114 | 0.231 | +2.81 [+2.33, +3.35] | 0.881 | 0.913 | 0.852 | 0.905 | 0.25
ChaosNLI alphaNLI | 60 | B 3-fold CV calibrated proper score | 0.116 | 0.407 | 0.115 | 0.232 | +3.05 [+2.61, +3.53] | 0.873 | 0.911 | 0.853 | 0.907 | 0.20
ChaosNLI alphaNLI | 60 | C raw proper score, then calibrate | 0.115 | 0.400 | 0.113 | 0.230 | +2.66 [+2.20, +3.18] | 0.882 | 0.914 | 0.853 | 0.907 | 0.24
ChaosNLI alphaNLI | 60 | C_uncal raw proper score, no calibration | 0.115 | 0.384 | 0.109 | 0.231 | +2.77 [+2.29, +3.29] | 0.885 | 0.913 | 0.852 | 0.904 | 0.24
ChaosNLI alphaNLI | 60 | D accuracy, then calibrate | 0.114 | 0.396 | 0.112 | 0.228 | +2.22 [+1.91, +2.55] | 0.882 | 0.917 | 0.855 | 0.907 | 0.29
ChaosNLI alphaNLI | 60 | E Spearman, then calibrate | 0.116 | 0.400 | 0.114 | 0.231 | +2.89 [+2.32, +3.55] | 0.877 | 0.912 | 0.852 | 0.906 | 0.29
ChaosNLI alphaNLI | 60 | random pick, then calibrate | 0.213 | 0.617 | 0.300 | 0.426 | +41.30 [+37.74, +44.92] | 0.357 | 0.367 | 0.631 | 0.647 | 0.06
DICES-350 | 20 | A Pearson, then calibrate | 0.282 | 1.592 | 0.289 | 0.643 | +20.27 [+18.04, +22.56] | 0.230 | 0.247 | 0.560 | 0.661 | 0.03
DICES-350 | 20 | B 3-fold CV calibrated proper score | 0.301 | 1.773 | 0.312 | 0.678 | +28.38 [+25.74, +31.07] | 0.123 | 0.124 | 0.547 | 0.639 | 0.01
DICES-350 | 20 | C raw proper score, then calibrate | 0.264 | 1.371 | 0.259 | 0.604 | +12.03 [+10.24, +13.92] | 0.268 | 0.273 | 0.570 | 0.676 | 0.14
DICES-350 | 20 | C_uncal raw proper score, no calibration | 0.251 | 1.067 | 0.234 | 0.583 | +6.46 [+4.34, +8.62] | 0.422 | 0.413 | 0.568 | 0.695 | 0.14
DICES-350 | 20 | D accuracy, then calibrate | 0.270 | 1.474 | 0.271 | 0.620 | +14.70 [+12.83, +16.65] | 0.200 | 0.244 | 0.568 | 0.678 | 0.09
DICES-350 | 20 | E Spearman, then calibrate | 0.282 | 1.614 | 0.288 | 0.642 | +20.17 [+18.02, +22.43] | 0.238 | 0.232 | 0.558 | 0.655 | 0.04
DICES-350 | 20 | random pick, then calibrate | 0.274 | 1.497 | 0.280 | 0.630 | +16.69 [+14.64, +18.79] | 0.081 | 0.091 | 0.550 | 0.652 | 0.07
DICES-350 | 60 | A Pearson, then calibrate | 0.236 | 0.943 | 0.198 | 0.535 | +6.54 [+5.79, +7.31] | 0.338 | 0.363 | 0.612 | 0.750 | 0.10
DICES-350 | 60 | B 3-fold CV calibrated proper score | 0.244 | 0.984 | 0.212 | 0.551 | +9.96 [+8.97, +10.95] | 0.238 | 0.256 | 0.597 | 0.725 | 0.04
DICES-350 | 60 | C raw proper score, then calibrate | 0.228 | 0.892 | 0.181 | 0.517 | +2.89 [+2.40, +3.40] | 0.433 | 0.437 | 0.619 | 0.759 | 0.27
DICES-350 | 60 | C_uncal raw proper score, no calibration | 0.227 | 0.867 | 0.164 | 0.517 | +2.47 [+1.43, +3.63] | 0.549 | 0.545 | 0.627 | 0.788 | 0.27
DICES-350 | 60 | D accuracy, then calibrate | 0.232 | 0.919 | 0.191 | 0.525 | +4.49 [+3.87, +5.14] | 0.354 | 0.395 | 0.618 | 0.762 | 0.15
DICES-350 | 60 | E Spearman, then calibrate | 0.238 | 0.953 | 0.202 | 0.539 | +7.25 [+6.44, +8.05] | 0.334 | 0.332 | 0.604 | 0.736 | 0.07
DICES-350 | 60 | random pick, then calibrate | 0.238 | 0.951 | 0.207 | 0.540 | +7.50 [+6.80, +8.20] | 0.134 | 0.139 | 0.600 | 0.735 | 0.06
DICES-990 | 20 | A Pearson, then calibrate | 0.256 | 1.471 | 0.252 | 0.574 | +17.09 [+15.20, +19.04] | 0.478 | 0.479 | 0.614 | 0.733 | 0.09
DICES-990 | 20 | B 3-fold CV calibrated proper score | 0.276 | 1.615 | 0.281 | 0.617 | +26.27 [+23.68, +28.99] | 0.345 | 0.342 | 0.591 | 0.693 | 0.01
DICES-990 | 20 | C raw proper score, then calibrate | 0.242 | 1.288 | 0.227 | 0.544 | +10.75 [+9.11, +12.47] | 0.529 | 0.532 | 0.626 | 0.753 | 0.20
DICES-990 | 20 | C_uncal raw proper score, no calibration | 0.224 | 0.951 | 0.192 | 0.516 | +2.81 [+0.44, +5.41] | 0.693 | 0.645 | 0.627 | 0.772 | 0.20
DICES-990 | 20 | D accuracy, then calibrate | 0.242 | 1.306 | 0.230 | 0.548 | +11.00 [+9.50, +12.54] | 0.502 | 0.520 | 0.626 | 0.759 | 0.17
DICES-990 | 20 | E Spearman, then calibrate | 0.255 | 1.495 | 0.254 | 0.578 | +17.03 [+15.23, +18.86] | 0.512 | 0.496 | 0.611 | 0.724 | 0.07
DICES-990 | 20 | random pick, then calibrate | 0.255 | 1.411 | 0.253 | 0.577 | +16.82 [+14.70, +19.02] | 0.260 | 0.256 | 0.590 | 0.696 | 0.07
DICES-990 | 60 | A Pearson, then calibrate | 0.218 | 0.911 | 0.173 | 0.489 | +6.76 [+5.86, +7.66] | 0.611 | 0.599 | 0.644 | 0.783 | 0.21
DICES-990 | 60 | B 3-fold CV calibrated proper score | 0.224 | 0.935 | 0.186 | 0.501 | +9.53 [+8.60, +10.47] | 0.528 | 0.515 | 0.636 | 0.765 | 0.08
DICES-990 | 60 | C raw proper score, then calibrate | 0.209 | 0.858 | 0.153 | 0.472 | +2.94 [+2.27, +3.63] | 0.710 | 0.697 | 0.654 | 0.805 | 0.49
DICES-990 | 60 | C_uncal raw proper score, no calibration | 0.207 | 0.802 | 0.144 | 0.468 | +1.97 [+0.89, +3.06] | 0.770 | 0.734 | 0.660 | 0.828 | 0.49
DICES-990 | 60 | D accuracy, then calibrate | 0.211 | 0.866 | 0.159 | 0.475 | +3.64 [+3.16, +4.15] | 0.688 | 0.677 | 0.655 | 0.811 | 0.21
DICES-990 | 60 | E Spearman, then calibrate | 0.217 | 0.909 | 0.171 | 0.488 | +6.47 [+5.66, +7.35] | 0.637 | 0.620 | 0.645 | 0.785 | 0.18
DICES-990 | 60 | random pick, then calibrate | 0.222 | 0.912 | 0.186 | 0.499 | +8.92 [+8.08, +9.77] | 0.414 | 0.401 | 0.632 | 0.762 | 0.06
SummEval consistency | 20 | A Pearson, then calibrate | 0.090 | 1.634 | 0.184 | 0.324 | +26.34 [+21.29, +31.79] | 0.307 | 0.495 | 0.824 | 0.843 | 0.36
SummEval consistency | 20 | B 3-fold CV calibrated proper score | 0.101 | 1.654 | 0.200 | 0.345 | +42.08 [+34.55, +50.44] | 0.228 | 0.371 | 0.808 | 0.827 | 0.25
SummEval consistency | 20 | C raw proper score, then calibrate | 0.103 | 1.646 | 0.209 | 0.348 | +43.82 [+36.65, +51.13] | 0.188 | 0.322 | 0.806 | 0.824 | 0.22
SummEval consistency | 20 | C_uncal raw proper score, no calibration | 0.094 | 0.978 | 0.332 | 0.397 | +33.23 [+29.76, +37.15] | 0.256 | 0.375 | 0.756 | 0.768 | 0.22
SummEval consistency | 20 | D accuracy, then calibrate | 0.120 | 1.650 | 0.240 | 0.376 | +67.56 [+58.57, +77.33] | 0.066 | 0.113 | 0.786 | 0.805 | 0.04
SummEval consistency | 20 | E Spearman, then calibrate | 0.097 | 1.734 | 0.192 | 0.341 | +36.95 [+29.73, +44.86] | 0.298 | 0.447 | 0.814 | 0.833 | 0.26
SummEval consistency | 20 | random pick, then calibrate | 0.111 | 1.618 | 0.222 | 0.357 | +55.19 [+45.82, +65.15] | 0.167 | 0.268 | 0.797 | 0.817 | 0.17
SummEval consistency | 60 | A Pearson, then calibrate | 0.076 | 1.160 | 0.178 | 0.275 | +21.37 [+17.70, +25.08] | 0.300 | 0.553 | 0.843 | 0.862 | 0.28
SummEval consistency | 60 | B 3-fold CV calibrated proper score | 0.080 | 1.066 | 0.189 | 0.272 | +27.15 [+22.45, +32.46] | 0.257 | 0.455 | 0.844 | 0.865 | 0.17
SummEval consistency | 60 | C raw proper score, then calibrate | 0.088 | 1.091 | 0.210 | 0.290 | +36.77 [+32.78, +40.83] | 0.192 | 0.317 | 0.833 | 0.852 | 0.12
SummEval consistency | 60 | C_uncal raw proper score, no calibration | 0.094 | 0.968 | 0.334 | 0.396 | +46.94 [+44.85, +48.98] | 0.243 | 0.361 | 0.758 | 0.771 | 0.12
SummEval consistency | 60 | D accuracy, then calibrate | 0.095 | 1.012 | 0.235 | 0.293 | +46.65 [+43.12, +50.36] | 0.110 | 0.127 | 0.831 | 0.851 | 0.01
SummEval consistency | 60 | E Spearman, then calibrate | 0.080 | 1.210 | 0.184 | 0.285 | +27.66 [+22.93, +32.75] | 0.306 | 0.510 | 0.835 | 0.854 | 0.21
SummEval consistency | 60 | random pick, then calibrate | 0.085 | 1.020 | 0.207 | 0.275 | +34.58 [+28.42, +41.19] | 0.214 | 0.351 | 0.841 | 0.861 | 0.15
SummEval relevance | 20 | A Pearson, then calibrate | 0.184 | 3.578 | 0.546 | 1.018 | +20.02 [+17.57, +22.59] | 0.283 | 0.338 | 0.317 | 0.324 | 0.17
SummEval relevance | 20 | B 3-fold CV calibrated proper score | 0.190 | 3.630 | 0.560 | 1.041 | +24.44 [+21.68, +27.20] | 0.231 | 0.270 | 0.312 | 0.315 | 0.10
SummEval relevance | 20 | C raw proper score, then calibrate | 0.182 | 3.075 | 0.546 | 0.997 | +18.66 [+16.35, +21.24] | 0.229 | 0.272 | 0.306 | 0.312 | 0.14
SummEval relevance | 20 | C_uncal raw proper score, no calibration | 0.152 | 2.118 | 0.493 | 0.862 | -2.65 [-5.44, +0.14] | 0.404 | 0.470 | 0.357 | 0.384 | 0.14
SummEval relevance | 20 | D accuracy, then calibrate | 0.185 | 3.306 | 0.550 | 1.012 | +20.79 [+18.28, +23.51] | 0.233 | 0.268 | 0.309 | 0.317 | 0.14
SummEval relevance | 20 | E Spearman, then calibrate | 0.183 | 3.576 | 0.543 | 1.010 | +19.23 [+16.92, +21.61] | 0.308 | 0.350 | 0.319 | 0.327 | 0.17
SummEval relevance | 20 | random pick, then calibrate | 0.189 | 3.406 | 0.559 | 1.027 | +23.86 [+21.10, +26.61] | 0.163 | 0.198 | 0.303 | 0.308 | 0.12
SummEval relevance | 60 | A Pearson, then calibrate | 0.148 | 1.942 | 0.458 | 0.812 | +9.28 [+8.12, +10.53] | 0.383 | 0.438 | 0.339 | 0.352 | 0.16
SummEval relevance | 60 | B 3-fold CV calibrated proper score | 0.152 | 1.923 | 0.471 | 0.826 | +12.40 [+10.94, +13.95] | 0.331 | 0.382 | 0.331 | 0.341 | 0.09
SummEval relevance | 60 | C raw proper score, then calibrate | 0.148 | 1.758 | 0.464 | 0.801 | +9.21 [+8.06, +10.43] | 0.297 | 0.363 | 0.329 | 0.340 | 0.17
SummEval relevance | 60 | C_uncal raw proper score, no calibration | 0.141 | 1.693 | 0.462 | 0.798 | +4.58 [+3.21, +6.03] | 0.411 | 0.471 | 0.370 | 0.404 | 0.17
SummEval relevance | 60 | D accuracy, then calibrate | 0.148 | 1.796 | 0.461 | 0.806 | +9.14 [+8.01, +10.32] | 0.343 | 0.393 | 0.335 | 0.347 | 0.14
SummEval relevance | 60 | E Spearman, then calibrate | 0.147 | 1.944 | 0.460 | 0.813 | +9.11 [+7.92, +10.40] | 0.401 | 0.452 | 0.339 | 0.351 | 0.15
SummEval relevance | 60 | random pick, then calibrate | 0.150 | 1.854 | 0.467 | 0.811 | +10.81 [+9.49, +12.16] | 0.286 | 0.335 | 0.326 | 0.338 | 0.13

### Regime R3 (pre-calibrated pool, no post-selection recalibration), n = 20 and n = 40 (other budgets: `results/cells.csv`)

set | n | path | nRPS | CE (nats) | TVD | Brier | regret, skill points [95% CI] | Spearman | Pearson | ind. accuracy | top-1 agr. | oracle-pick rate
---|---|---|---|---|---|---|---|---|---|---|---|---
ChaosNLI SNLI | 20 | A Pearson (nocal) | 0.129 | 0.881 | 0.209 | 0.473 | +8.38 [+6.95, +9.84] | 0.844 | 0.838 | 0.664 | 0.770 | 0.22
ChaosNLI SNLI | 20 | B 3-fold CV calibrated proper score (nocal) | 0.141 | 0.957 | 0.246 | 0.511 | +14.59 [+12.58, +16.54] | 0.737 | 0.731 | 0.629 | 0.718 | 0.15
ChaosNLI SNLI | 20 | C raw proper score (nocal) | 0.126 | 0.865 | 0.200 | 0.463 | +6.79 [+5.48, +8.16] | 0.856 | 0.851 | 0.672 | 0.778 | 0.27
ChaosNLI SNLI | 20 | D accuracy (nocal) | 0.128 | 0.881 | 0.206 | 0.469 | +7.77 [+6.37, +9.26] | 0.842 | 0.837 | 0.668 | 0.770 | 0.23
ChaosNLI SNLI | 20 | E Spearman (nocal) | 0.129 | 0.877 | 0.210 | 0.474 | +8.41 [+7.06, +9.81] | 0.842 | 0.838 | 0.662 | 0.766 | 0.18
ChaosNLI SNLI | 20 | random pick (nocal) | 0.159 | 1.061 | 0.296 | 0.569 | +23.95 [+21.80, +26.11] | 0.577 | 0.571 | 0.573 | 0.640 | 0.06
ChaosNLI SNLI | 40 | A Pearson (nocal) | 0.125 | 0.860 | 0.201 | 0.463 | +6.06 [+5.06, +7.12] | 0.869 | 0.867 | 0.675 | 0.786 | 0.23
ChaosNLI SNLI | 40 | B 3-fold CV calibrated proper score (nocal) | 0.129 | 0.885 | 0.211 | 0.474 | +7.84 [+6.55, +9.21] | 0.833 | 0.830 | 0.664 | 0.771 | 0.22
ChaosNLI SNLI | 40 | C raw proper score (nocal) | 0.123 | 0.838 | 0.193 | 0.455 | +4.71 [+3.86, +5.60] | 0.872 | 0.872 | 0.678 | 0.793 | 0.32
ChaosNLI SNLI | 40 | D accuracy (nocal) | 0.125 | 0.887 | 0.199 | 0.461 | +5.68 [+4.74, +6.67] | 0.868 | 0.866 | 0.683 | 0.798 | 0.27
ChaosNLI SNLI | 40 | E Spearman (nocal) | 0.124 | 0.851 | 0.196 | 0.457 | +5.18 [+4.28, +6.20] | 0.876 | 0.873 | 0.681 | 0.795 | 0.30
ChaosNLI SNLI | 40 | random pick (nocal) | 0.159 | 1.041 | 0.297 | 0.565 | +22.64 [+20.50, +24.82] | 0.564 | 0.566 | 0.572 | 0.637 | 0.06
ChaosNLI MNLI-m | 20 | A Pearson (nocal) | 0.179 | 1.071 | 0.244 | 0.605 | +7.51 [+6.63, +8.41] | 0.667 | 0.700 | 0.521 | 0.618 | 0.14
ChaosNLI MNLI-m | 20 | B 3-fold CV calibrated proper score (nocal) | 0.188 | 1.130 | 0.265 | 0.625 | +10.71 [+9.60, +11.89] | 0.537 | 0.554 | 0.493 | 0.570 | 0.11
ChaosNLI MNLI-m | 20 | C raw proper score (nocal) | 0.180 | 1.073 | 0.244 | 0.605 | +7.49 [+6.38, +8.64] | 0.648 | 0.666 | 0.520 | 0.617 | 0.20
ChaosNLI MNLI-m | 20 | D accuracy (nocal) | 0.176 | 1.053 | 0.236 | 0.598 | +6.33 [+5.41, +7.31] | 0.702 | 0.720 | 0.534 | 0.643 | 0.22
ChaosNLI MNLI-m | 20 | E Spearman (nocal) | 0.178 | 1.062 | 0.242 | 0.603 | +7.20 [+6.26, +8.15] | 0.671 | 0.702 | 0.523 | 0.623 | 0.17
ChaosNLI MNLI-m | 20 | random pick (nocal) | 0.190 | 1.140 | 0.272 | 0.633 | +11.82 [+10.68, +13.02] | 0.525 | 0.548 | 0.491 | 0.562 | 0.08
ChaosNLI MNLI-m | 40 | A Pearson (nocal) | 0.172 | 1.014 | 0.227 | 0.587 | +5.26 [+4.46, +6.12] | 0.743 | 0.762 | 0.539 | 0.653 | 0.26
ChaosNLI MNLI-m | 40 | B 3-fold CV calibrated proper score (nocal) | 0.182 | 1.071 | 0.251 | 0.611 | +9.06 [+8.02, +10.13] | 0.634 | 0.648 | 0.512 | 0.604 | 0.11
ChaosNLI MNLI-m | 40 | C raw proper score (nocal) | 0.172 | 1.018 | 0.226 | 0.586 | +5.10 [+4.27, +6.00] | 0.728 | 0.748 | 0.538 | 0.648 | 0.26
ChaosNLI MNLI-m | 40 | D accuracy (nocal) | 0.174 | 1.035 | 0.230 | 0.592 | +5.98 [+5.11, +6.94] | 0.715 | 0.739 | 0.538 | 0.652 | 0.24
ChaosNLI MNLI-m | 40 | E Spearman (nocal) | 0.172 | 1.024 | 0.228 | 0.587 | +5.25 [+4.49, +6.06] | 0.745 | 0.760 | 0.538 | 0.647 | 0.27
ChaosNLI MNLI-m | 40 | random pick (nocal) | 0.197 | 1.168 | 0.285 | 0.645 | +14.39 [+13.19, +15.62] | 0.418 | 0.431 | 0.465 | 0.523 | 0.05
ChaosNLI alphaNLI | 20 | A Pearson (nocal) | 0.124 | 0.445 | 0.132 | 0.249 | +5.46 [+4.17, +6.92] | 0.850 | 0.884 | 0.842 | 0.892 | 0.20
ChaosNLI alphaNLI | 20 | B 3-fold CV calibrated proper score (nocal) | 0.128 | 0.449 | 0.140 | 0.257 | +7.11 [+5.43, +9.06] | 0.830 | 0.863 | 0.831 | 0.878 | 0.20
ChaosNLI alphaNLI | 20 | C raw proper score (nocal) | 0.122 | 0.439 | 0.127 | 0.244 | +4.64 [+3.60, +5.89] | 0.857 | 0.893 | 0.846 | 0.895 | 0.25
ChaosNLI alphaNLI | 20 | D accuracy (nocal) | 0.122 | 0.443 | 0.126 | 0.243 | +4.38 [+3.23, +5.72] | 0.861 | 0.894 | 0.846 | 0.895 | 0.29
ChaosNLI alphaNLI | 20 | E Spearman (nocal) | 0.126 | 0.444 | 0.133 | 0.251 | +6.00 [+4.42, +7.79] | 0.845 | 0.876 | 0.838 | 0.887 | 0.32
ChaosNLI alphaNLI | 20 | random pick (nocal) | 0.217 | 0.646 | 0.298 | 0.433 | +41.79 [+37.99, +45.46] | 0.367 | 0.383 | 0.629 | 0.643 | 0.05
ChaosNLI alphaNLI | 40 | A Pearson (nocal) | 0.118 | 0.425 | 0.122 | 0.237 | +3.70 [+3.19, +4.24] | 0.863 | 0.904 | 0.851 | 0.902 | 0.18
ChaosNLI alphaNLI | 40 | B 3-fold CV calibrated proper score (nocal) | 0.119 | 0.427 | 0.124 | 0.239 | +4.11 [+3.50, +4.75] | 0.862 | 0.901 | 0.849 | 0.901 | 0.21
ChaosNLI alphaNLI | 40 | C raw proper score (nocal) | 0.118 | 0.421 | 0.121 | 0.236 | +3.55 [+3.04, +4.11] | 0.866 | 0.905 | 0.851 | 0.902 | 0.23
ChaosNLI alphaNLI | 40 | D accuracy (nocal) | 0.118 | 0.422 | 0.120 | 0.235 | +3.36 [+2.83, +3.94] | 0.862 | 0.907 | 0.852 | 0.902 | 0.23
ChaosNLI alphaNLI | 40 | E Spearman (nocal) | 0.118 | 0.418 | 0.121 | 0.235 | +3.35 [+2.88, +3.85] | 0.872 | 0.907 | 0.853 | 0.903 | 0.25
ChaosNLI alphaNLI | 40 | random pick (nocal) | 0.209 | 0.630 | 0.288 | 0.418 | +39.36 [+35.61, +43.23] | 0.398 | 0.412 | 0.643 | 0.660 | 0.06
DICES-350 | 20 | A Pearson (nocal) | 0.243 | 1.026 | 0.218 | 0.552 | +8.32 [+7.25, +9.43] | 0.183 | 0.192 | 0.590 | 0.720 | 0.09
DICES-350 | 20 | B 3-fold CV calibrated proper score (nocal) | 0.243 | 1.017 | 0.219 | 0.552 | +8.57 [+7.62, +9.57] | 0.153 | 0.157 | 0.590 | 0.718 | 0.07
DICES-350 | 20 | C raw proper score (nocal) | 0.241 | 1.015 | 0.213 | 0.546 | +7.38 [+6.51, +8.36] | 0.222 | 0.226 | 0.593 | 0.722 | 0.15
DICES-350 | 20 | D accuracy (nocal) | 0.240 | 1.016 | 0.211 | 0.545 | +7.00 [+6.18, +7.86] | 0.246 | 0.260 | 0.596 | 0.725 | 0.11
DICES-350 | 20 | E Spearman (nocal) | 0.241 | 1.012 | 0.214 | 0.548 | +7.64 [+6.72, +8.67] | 0.205 | 0.208 | 0.596 | 0.728 | 0.10
DICES-350 | 20 | random pick (nocal) | 0.245 | 1.036 | 0.223 | 0.556 | +9.32 [+8.38, +10.33] | 0.117 | 0.124 | 0.586 | 0.710 | 0.04
DICES-350 | 40 | A Pearson (nocal) | 0.240 | 0.999 | 0.211 | 0.544 | +7.37 [+6.46, +8.30] | 0.248 | 0.262 | 0.596 | 0.724 | 0.14
DICES-350 | 40 | B 3-fold CV calibrated proper score (nocal) | 0.242 | 1.010 | 0.217 | 0.549 | +8.31 [+7.26, +9.39] | 0.166 | 0.186 | 0.590 | 0.715 | 0.14
DICES-350 | 40 | C raw proper score (nocal) | 0.237 | 0.984 | 0.206 | 0.538 | +6.14 [+5.30, +7.02] | 0.261 | 0.267 | 0.600 | 0.729 | 0.19
DICES-350 | 40 | D accuracy (nocal) | 0.238 | 0.987 | 0.209 | 0.541 | +6.69 [+5.76, +7.66] | 0.248 | 0.266 | 0.604 | 0.734 | 0.17
DICES-350 | 40 | E Spearman (nocal) | 0.239 | 0.992 | 0.211 | 0.544 | +7.10 [+6.18, +8.09] | 0.269 | 0.270 | 0.594 | 0.722 | 0.17
DICES-350 | 40 | random pick (nocal) | 0.246 | 1.036 | 0.225 | 0.558 | +10.04 [+8.99, +11.20] | 0.114 | 0.129 | 0.581 | 0.701 | 0.02
DICES-990 | 20 | A Pearson (nocal) | 0.223 | 0.955 | 0.185 | 0.501 | +7.52 [+6.69, +8.39] | 0.507 | 0.491 | 0.627 | 0.760 | 0.14
DICES-990 | 20 | B 3-fold CV calibrated proper score (nocal) | 0.227 | 0.969 | 0.194 | 0.510 | +9.68 [+8.73, +10.69] | 0.398 | 0.390 | 0.625 | 0.752 | 0.09
DICES-990 | 20 | C raw proper score (nocal) | 0.223 | 0.950 | 0.185 | 0.501 | +7.64 [+6.78, +8.49] | 0.504 | 0.492 | 0.627 | 0.759 | 0.12
DICES-990 | 20 | D accuracy (nocal) | 0.223 | 0.960 | 0.185 | 0.500 | +7.57 [+6.59, +8.57] | 0.512 | 0.503 | 0.634 | 0.773 | 0.15
DICES-990 | 20 | E Spearman (nocal) | 0.223 | 0.953 | 0.187 | 0.503 | +7.73 [+6.88, +8.62] | 0.517 | 0.497 | 0.627 | 0.762 | 0.12
DICES-990 | 20 | random pick (nocal) | 0.228 | 0.982 | 0.199 | 0.514 | +10.09 [+9.16, +10.99] | 0.388 | 0.379 | 0.622 | 0.749 | 0.04
DICES-990 | 40 | A Pearson (nocal) | 0.217 | 0.932 | 0.177 | 0.489 | +6.50 [+5.63, +7.43] | 0.573 | 0.560 | 0.642 | 0.782 | 0.19
DICES-990 | 40 | B 3-fold CV calibrated proper score (nocal) | 0.223 | 0.968 | 0.189 | 0.501 | +9.00 [+7.94, +10.06] | 0.468 | 0.459 | 0.635 | 0.770 | 0.10
DICES-990 | 40 | C raw proper score (nocal) | 0.216 | 0.930 | 0.173 | 0.486 | +5.75 [+4.88, +6.63] | 0.577 | 0.571 | 0.644 | 0.787 | 0.23
DICES-990 | 40 | D accuracy (nocal) | 0.219 | 0.953 | 0.182 | 0.493 | +7.39 [+6.41, +8.39] | 0.533 | 0.526 | 0.645 | 0.788 | 0.14
DICES-990 | 40 | E Spearman (nocal) | 0.217 | 0.925 | 0.175 | 0.488 | +6.28 [+5.37, +7.23] | 0.589 | 0.573 | 0.642 | 0.786 | 0.20
DICES-990 | 40 | random pick (nocal) | 0.223 | 0.969 | 0.191 | 0.502 | +9.26 [+8.24, +10.27] | 0.422 | 0.413 | 0.634 | 0.767 | 0.07
SummEval consistency | 20 | A Pearson (nocal) | 0.073 | 0.926 | 0.185 | 0.253 | +19.97 [+16.59, +24.10] | 0.291 | 0.511 | 0.850 | 0.871 | 0.26
SummEval consistency | 20 | B 3-fold CV calibrated proper score (nocal) | 0.075 | 0.933 | 0.192 | 0.256 | +23.79 [+19.44, +28.70] | 0.273 | 0.470 | 0.850 | 0.871 | 0.21
SummEval consistency | 20 | C raw proper score (nocal) | 0.070 | 0.885 | 0.183 | 0.247 | +16.72 [+13.96, +19.47] | 0.300 | 0.518 | 0.855 | 0.876 | 0.28
SummEval consistency | 20 | D accuracy (nocal) | 0.071 | 0.930 | 0.183 | 0.249 | +18.18 [+14.99, +21.78] | 0.267 | 0.510 | 0.855 | 0.876 | 0.29
SummEval consistency | 20 | E Spearman (nocal) | 0.072 | 0.941 | 0.184 | 0.252 | +19.20 [+15.80, +23.03] | 0.288 | 0.522 | 0.853 | 0.874 | 0.28
SummEval consistency | 20 | random pick (nocal) | 0.081 | 0.882 | 0.208 | 0.266 | +30.88 [+26.61, +35.40] | 0.228 | 0.370 | 0.842 | 0.863 | 0.13
SummEval consistency | 40 | A Pearson (nocal) | 0.072 | 0.959 | 0.180 | 0.252 | +21.72 [+18.58, +25.38] | 0.289 | 0.520 | 0.853 | 0.874 | 0.16
SummEval consistency | 40 | B 3-fold CV calibrated proper score (nocal) | 0.075 | 0.955 | 0.186 | 0.257 | +26.24 [+21.87, +31.35] | 0.287 | 0.489 | 0.850 | 0.870 | 0.20
SummEval consistency | 40 | C raw proper score (nocal) | 0.072 | 0.912 | 0.181 | 0.248 | +21.36 [+18.40, +24.63] | 0.278 | 0.489 | 0.856 | 0.877 | 0.17
SummEval consistency | 40 | D accuracy (nocal) | 0.075 | 0.907 | 0.189 | 0.252 | +25.10 [+21.30, +29.37] | 0.235 | 0.425 | 0.855 | 0.876 | 0.19
SummEval consistency | 40 | E Spearman (nocal) | 0.077 | 0.937 | 0.190 | 0.260 | +28.32 [+23.93, +33.11] | 0.299 | 0.484 | 0.846 | 0.867 | 0.17
SummEval consistency | 40 | random pick (nocal) | 0.081 | 0.885 | 0.210 | 0.267 | +33.97 [+29.38, +39.23] | 0.220 | 0.343 | 0.844 | 0.865 | 0.13
SummEval relevance | 20 | A Pearson (nocal) | 0.143 | 1.716 | 0.452 | 0.785 | +9.82 [+8.42, +11.27] | 0.370 | 0.408 | 0.343 | 0.356 | 0.21
SummEval relevance | 20 | B 3-fold CV calibrated proper score (nocal) | 0.144 | 1.758 | 0.456 | 0.791 | +10.69 [+9.18, +12.19] | 0.344 | 0.390 | 0.339 | 0.351 | 0.17
SummEval relevance | 20 | C raw proper score (nocal) | 0.143 | 1.709 | 0.450 | 0.781 | +9.58 [+8.23, +11.01] | 0.356 | 0.397 | 0.342 | 0.356 | 0.22
SummEval relevance | 20 | D accuracy (nocal) | 0.144 | 1.750 | 0.452 | 0.787 | +10.35 [+9.00, +11.73] | 0.360 | 0.397 | 0.339 | 0.349 | 0.16
SummEval relevance | 20 | E Spearman (nocal) | 0.144 | 1.742 | 0.454 | 0.789 | +10.52 [+9.06, +12.05] | 0.362 | 0.396 | 0.341 | 0.353 | 0.19
SummEval relevance | 20 | random pick (nocal) | 0.146 | 1.739 | 0.459 | 0.795 | +11.72 [+10.36, +13.12] | 0.328 | 0.369 | 0.337 | 0.352 | 0.12
SummEval relevance | 40 | A Pearson (nocal) | 0.142 | 1.712 | 0.454 | 0.787 | +9.55 [+8.25, +10.89] | 0.368 | 0.417 | 0.339 | 0.351 | 0.13
SummEval relevance | 40 | B 3-fold CV calibrated proper score (nocal) | 0.143 | 1.715 | 0.453 | 0.788 | +9.97 [+8.71, +11.28] | 0.330 | 0.393 | 0.334 | 0.344 | 0.15
SummEval relevance | 40 | C raw proper score (nocal) | 0.141 | 1.690 | 0.452 | 0.782 | +8.62 [+7.52, +9.78] | 0.365 | 0.422 | 0.340 | 0.353 | 0.15
SummEval relevance | 40 | D accuracy (nocal) | 0.144 | 1.724 | 0.459 | 0.792 | +11.10 [+9.73, +12.55] | 0.327 | 0.377 | 0.336 | 0.346 | 0.12
SummEval relevance | 40 | E Spearman (nocal) | 0.142 | 1.706 | 0.454 | 0.789 | +9.48 [+8.30, +10.75] | 0.376 | 0.424 | 0.340 | 0.351 | 0.14
SummEval relevance | 40 | random pick (nocal) | 0.146 | 1.723 | 0.458 | 0.791 | +11.96 [+10.54, +13.50] | 0.297 | 0.336 | 0.336 | 0.347 | 0.12

### Regime R1 (full pool, descriptive), n = 20 (other budgets: `results/cells.csv`)

set | n | path | nRPS | CE (nats) | TVD | Brier | regret, skill points [95% CI] | Spearman | Pearson | ind. accuracy | top-1 agr. | oracle-pick rate
---|---|---|---|---|---|---|---|---|---|---|---|---
ChaosNLI SNLI | 20 | A Pearson, then calibrate | 0.155 | 1.569 | 0.273 | 0.571 | +13.69 [+11.75, +15.67] | 0.789 | 0.776 | 0.632 | 0.722 | 0.19
ChaosNLI SNLI | 20 | B 3-fold CV calibrated proper score | 0.178 | 1.889 | 0.324 | 0.642 | +25.11 [+22.36, +28.01] | 0.642 | 0.644 | 0.593 | 0.667 | 0.06
ChaosNLI SNLI | 20 | C raw proper score, then calibrate | 0.152 | 1.548 | 0.264 | 0.558 | +11.56 [+9.85, +13.45] | 0.797 | 0.787 | 0.646 | 0.739 | 0.23
ChaosNLI SNLI | 20 | C_uncal raw proper score, no calibration | 0.117 | 0.773 | 0.165 | 0.435 | -8.44 [-10.18, -6.61] | 0.902 | 0.902 | 0.696 | 0.822 | 0.23
ChaosNLI SNLI | 20 | D accuracy, then calibrate | 0.153 | 1.523 | 0.265 | 0.558 | +11.56 [+9.85, +13.36] | 0.794 | 0.780 | 0.644 | 0.737 | 0.23
ChaosNLI SNLI | 20 | E Spearman, then calibrate | 0.159 | 1.644 | 0.280 | 0.582 | +15.40 [+13.52, +17.51] | 0.779 | 0.760 | 0.631 | 0.720 | 0.16
ChaosNLI SNLI | 20 | random pick, then calibrate | 0.188 | 1.632 | 0.355 | 0.663 | +28.54 [+26.36, +30.69] | 0.456 | 0.445 | 0.527 | 0.574 | 0.05
ChaosNLI MNLI-m | 20 | A Pearson, then calibrate | 0.210 | 1.842 | 0.322 | 0.716 | +16.47 [+14.59, +18.42] | 0.635 | 0.656 | 0.508 | 0.597 | 0.12
ChaosNLI MNLI-m | 20 | B 3-fold CV calibrated proper score | 0.235 | 2.159 | 0.373 | 0.781 | +26.78 [+24.47, +29.17] | 0.416 | 0.435 | 0.459 | 0.515 | 0.04
ChaosNLI MNLI-m | 20 | C raw proper score, then calibrate | 0.204 | 1.748 | 0.313 | 0.696 | +13.38 [+11.74, +15.15] | 0.632 | 0.661 | 0.516 | 0.618 | 0.20
ChaosNLI MNLI-m | 20 | C_uncal raw proper score, no calibration | 0.178 | 1.105 | 0.243 | 0.611 | +0.02 [-2.10, +2.19] | 0.777 | 0.783 | 0.545 | 0.673 | 0.20
ChaosNLI MNLI-m | 20 | D accuracy, then calibrate | 0.211 | 1.861 | 0.326 | 0.719 | +16.89 [+14.86, +18.96] | 0.595 | 0.617 | 0.507 | 0.599 | 0.14
ChaosNLI MNLI-m | 20 | E Spearman, then calibrate | 0.209 | 1.821 | 0.321 | 0.713 | +16.04 [+14.11, +18.02] | 0.644 | 0.660 | 0.507 | 0.591 | 0.10
ChaosNLI MNLI-m | 20 | random pick, then calibrate | 0.221 | 1.683 | 0.342 | 0.729 | +18.56 [+16.67, +20.56] | 0.355 | 0.369 | 0.445 | 0.493 | 0.03
ChaosNLI alphaNLI | 20 | A Pearson, then calibrate | 0.145 | 0.738 | 0.155 | 0.290 | +9.75 [+7.81, +11.94] | 0.813 | 0.846 | 0.826 | 0.871 | 0.15
ChaosNLI alphaNLI | 20 | B 3-fold CV calibrated proper score | 0.161 | 0.777 | 0.176 | 0.323 | +16.23 [+13.29, +19.50] | 0.753 | 0.779 | 0.797 | 0.837 | 0.10
ChaosNLI alphaNLI | 20 | C raw proper score, then calibrate | 0.145 | 0.726 | 0.155 | 0.291 | +10.00 [+7.98, +12.24] | 0.817 | 0.844 | 0.823 | 0.868 | 0.14
ChaosNLI alphaNLI | 20 | C_uncal raw proper score, no calibration | 0.128 | 0.441 | 0.124 | 0.256 | +3.07 [+1.01, +5.33] | 0.852 | 0.876 | 0.832 | 0.878 | 0.14
ChaosNLI alphaNLI | 20 | D accuracy, then calibrate | 0.140 | 0.684 | 0.150 | 0.280 | +7.82 [+6.16, +9.68] | 0.826 | 0.859 | 0.831 | 0.878 | 0.21
ChaosNLI alphaNLI | 20 | E Spearman, then calibrate | 0.143 | 0.714 | 0.151 | 0.285 | +8.87 [+7.12, +10.88] | 0.826 | 0.852 | 0.828 | 0.875 | 0.23
ChaosNLI alphaNLI | 20 | random pick, then calibrate | 0.240 | 0.785 | 0.324 | 0.480 | +47.30 [+43.35, +51.18] | 0.322 | 0.335 | 0.601 | 0.615 | 0.07
DICES-350 | 20 | A Pearson, then calibrate | 0.283 | 1.638 | 0.290 | 0.645 | +22.66 [+20.32, +25.10] | 0.211 | 0.227 | 0.558 | 0.657 | 0.04
DICES-350 | 20 | B 3-fold CV calibrated proper score | 0.299 | 1.735 | 0.303 | 0.669 | +29.64 [+26.63, +32.66] | 0.115 | 0.119 | 0.552 | 0.651 | 0.05
DICES-350 | 20 | C raw proper score, then calibrate | 0.266 | 1.386 | 0.261 | 0.602 | +15.09 [+13.17, +17.04] | 0.245 | 0.253 | 0.571 | 0.679 | 0.14
DICES-350 | 20 | C_uncal raw proper score, no calibration | 0.258 | 1.154 | 0.258 | 0.606 | +11.83 [+9.63, +14.09] | 0.372 | 0.361 | 0.547 | 0.662 | 0.14
DICES-350 | 20 | D accuracy, then calibrate | 0.269 | 1.421 | 0.267 | 0.615 | +16.54 [+14.54, +18.73] | 0.210 | 0.259 | 0.575 | 0.689 | 0.08
DICES-350 | 20 | E Spearman, then calibrate | 0.287 | 1.634 | 0.296 | 0.653 | +24.63 [+22.23, +27.07] | 0.207 | 0.198 | 0.547 | 0.637 | 0.03
DICES-350 | 20 | random pick, then calibrate | 0.272 | 1.451 | 0.272 | 0.619 | +17.60 [+15.45, +19.86] | 0.068 | 0.081 | 0.557 | 0.662 | 0.08
DICES-990 | 20 | A Pearson, then calibrate | 0.260 | 1.540 | 0.259 | 0.587 | +19.78 [+17.64, +22.00] | 0.442 | 0.433 | 0.602 | 0.716 | 0.07
DICES-990 | 20 | B 3-fold CV calibrated proper score | 0.279 | 1.671 | 0.284 | 0.619 | +28.42 [+25.77, +31.16] | 0.320 | 0.299 | 0.588 | 0.686 | 0.01
DICES-990 | 20 | C raw proper score, then calibrate | 0.242 | 1.284 | 0.228 | 0.546 | +11.42 [+9.58, +13.37] | 0.516 | 0.519 | 0.625 | 0.755 | 0.18
DICES-990 | 20 | C_uncal raw proper score, no calibration | 0.226 | 0.957 | 0.196 | 0.517 | +4.13 [+1.85, +6.61] | 0.686 | 0.635 | 0.625 | 0.775 | 0.18
DICES-990 | 20 | D accuracy, then calibrate | 0.245 | 1.327 | 0.234 | 0.556 | +12.73 [+10.93, +14.71] | 0.493 | 0.510 | 0.623 | 0.762 | 0.15
DICES-990 | 20 | E Spearman, then calibrate | 0.263 | 1.564 | 0.265 | 0.594 | +20.94 [+18.86, +23.05] | 0.466 | 0.438 | 0.597 | 0.701 | 0.04
DICES-990 | 20 | random pick, then calibrate | 0.254 | 1.351 | 0.250 | 0.575 | +16.96 [+14.93, +19.06] | 0.248 | 0.237 | 0.591 | 0.697 | 0.07
SummEval consistency | 20 | A Pearson, then calibrate | 0.093 | 1.675 | 0.196 | 0.348 | +29.16 [+23.36, +35.48] | 0.301 | 0.479 | 0.809 | 0.827 | 0.34
SummEval consistency | 20 | B 3-fold CV calibrated proper score | 0.102 | 1.671 | 0.204 | 0.351 | +41.29 [+33.39, +49.86] | 0.216 | 0.344 | 0.804 | 0.823 | 0.23
SummEval consistency | 20 | C raw proper score, then calibrate | 0.102 | 1.695 | 0.214 | 0.358 | +39.57 [+33.15, +46.57] | 0.184 | 0.321 | 0.799 | 0.817 | 0.17
SummEval consistency | 20 | C_uncal raw proper score, no calibration | 0.092 | 0.958 | 0.328 | 0.390 | +28.95 [+25.62, +32.66] | 0.260 | 0.374 | 0.760 | 0.773 | 0.17
SummEval consistency | 20 | D accuracy, then calibrate | 0.117 | 1.648 | 0.239 | 0.372 | +59.67 [+51.94, +68.44] | 0.069 | 0.124 | 0.786 | 0.804 | 0.04
SummEval consistency | 20 | E Spearman, then calibrate | 0.102 | 1.754 | 0.204 | 0.365 | +41.18 [+34.46, +48.74] | 0.291 | 0.431 | 0.800 | 0.818 | 0.20
SummEval consistency | 20 | random pick, then calibrate | 0.109 | 1.626 | 0.225 | 0.363 | +50.58 [+42.51, +59.39] | 0.154 | 0.228 | 0.793 | 0.811 | 0.14
SummEval relevance | 20 | A Pearson, then calibrate | 0.179 | 3.507 | 0.538 | 1.004 | +17.40 [+15.21, +19.62] | 0.309 | 0.347 | 0.326 | 0.338 | 0.17
SummEval relevance | 20 | B 3-fold CV calibrated proper score | 0.189 | 3.474 | 0.559 | 1.033 | +24.40 [+21.71, +27.36] | 0.223 | 0.259 | 0.312 | 0.320 | 0.10
SummEval relevance | 20 | C raw proper score, then calibrate | 0.183 | 3.136 | 0.545 | 1.000 | +20.15 [+17.89, +22.50] | 0.230 | 0.270 | 0.313 | 0.322 | 0.12
SummEval relevance | 20 | C_uncal raw proper score, no calibration | 0.147 | 1.918 | 0.483 | 0.843 | -5.72 [-7.88, -3.55] | 0.395 | 0.463 | 0.363 | 0.391 | 0.12
SummEval relevance | 20 | D accuracy, then calibrate | 0.183 | 3.319 | 0.545 | 1.006 | +20.20 [+17.74, +22.58] | 0.255 | 0.293 | 0.315 | 0.324 | 0.14
SummEval relevance | 20 | E Spearman, then calibrate | 0.182 | 3.578 | 0.542 | 1.013 | +19.64 [+17.41, +21.98] | 0.298 | 0.331 | 0.324 | 0.335 | 0.13
SummEval relevance | 20 | random pick, then calibrate | 0.187 | 3.387 | 0.553 | 1.014 | +23.41 [+20.31, +26.55] | 0.201 | 0.238 | 0.309 | 0.317 | 0.13

## Models and harnesses

- **This experiment:** Claude Opus 5.5 (`claude-opus-5-5`), effort high, Claude Code CLI (personal lane), `skampere2.stanford.edu`;
  Python 3.13.3, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2 (`results/run_manifest.json`). No model was called.
- **Frontier judges (`ChaosNLI`/`DICES`, 5):** GPT-6 Astra (`gpt-6-astra`), Claude Opus 5.5 (`claude-opus-5-5`), Kimi K3 (`kimi-k3`),
  GLM 5.3 (`glm-5.3`), DeepSeek V4.1 Flash (`deepseek-v4.1-flash`). Harness: Stanford AI API Gateway chat completions, one call per item,
  temperature 0, 2,048 output tokens, verbalized `{"probabilities": [...]}`, no retries on content; an unparseable answer or failed call
  becomes the uniform forecast (Experiment 28 protocol, 11-23-2026; all 11,750 receipts record route `gateway`). Frozen forecasts:
  `experiments/28_*/forecasts/forecasts_11-23-2026.csv`.
- **G-Eval GPT-4 (`SummEval`, 1):** the archived G-Eval release (`nlpyang/geval` commit `6f84404`), 20 sampled completions per summary,
  the histogram of parsed 1 to 5 grades (`g-eval-gpt-4|sampled20`; rebuilt by `experiments/23_*/summeval/prepare.py`).
- **Local judges (12 on `ChaosNLI`/`DICES`, the 6 native ones on `SummEval`):** Qwen2.5-0.5B/1.5B/3B-Instruct, Llama-3.2-1B/3B-Instruct,
  Gemma-2-2B-it as `Q4_K_M` GGUF under llama-cpp-python 0.3.16 (CPU, 16 threads, SNAP mercury1, Experiment 46). `native` = next-token
  probabilities of each label's first token, renormalized over the K labels; `verbalized` = Experiment 28's prompt, greedy decoding, at
  most 64 new tokens, invalid output becomes uniform (ChaosNLI/DICES only).
- **Pools:** R1 = all 17 / 7; R2 = R1 minus `llama3.2-1b|verbalized` (100 percent invalid) and `qwen2.5-0.5b|verbalized` (44 percent),
  read from `experiments/46_*/qa/forecast_qa.json` by the script (15 / 7); R2n = 5 frontier + 6 native (11); R3 = the R2 pool,
  pre-calibrated; R3full = the R1 pool, pre-calibrated (`results/run_manifest.json` lists every pool).

## Data and pins

All 29 SHA-256 checks pass (`scripts/verify_pins.py` -> `results/pins.json`): `subset_ids.json`; the 12 `localjudges/*.jsonl`; the
Experiment 28 forecast CSV; the 5 public raw files against `experiments/39_*/data/SHA256SUMS.txt`; the rebuilt Experiment 28
`requests.jsonl` (`6004ef74...`) and, as an extra check, `labels.json` (`0e0994a2...`, the value in Experiment 46's QA file); Experiment 23's
`summeval/prepare.py` (`199a3493...`) and its 6 raw sources (lines 17 to 30). Experiment 39's `fetch_raw_data.py` writes flat
`chaosNLI_*.jsonl` and `diverse_safety_adversarial_dialog_{350,990}.csv`, while Experiment 28's `prepare.py` expects
`DATA_DIR/chaosNLI_v1.0/chaosNLI_*.jsonl` and `DATA_DIR/d350.csv`, `d990.csv`; `verify_pins.py` symlinks the checked files into that
layout. Items: 150 per `ChaosNLI`/`DICES` set (each item its own group; no SNLI image repeats in the subset), 240 per `SummEval`
dimension (15 articles x 16 systems, 3 expert ratings each). The loader's per-judge invalid rates equal those in Experiment 46's QA file.

## Deviations and interpretive choices from `PROTOCOL.md` (no threshold was changed; choices 3 and 5 below decide failure versus mixed)

1. **Host:** `skampere2`, not `skampere1` (the prompt for this run named `skampere2`). CPU only.
2. **Workers and time:** the production run used `--workers 100` (20 min 30 s wall, 118,116 CPU-seconds;
   `logs/run_production_workers100.log`); the protocol's 15 to 25 minute estimate at 8 to 16 workers was too low by about 8x. The same
   script was run again with `--workers 8` (finished 12-01-2026 16:18 PST) and with `--workers 1` (finished 12-02-2026 08:05 PST, exit 0) for the byte-identity check required by `PROTOCOL.md` Section 7 (item 2).
   `scripts/compare_runs.py` (run 12-07-2026) wrote `results/determinism_check.md`: **13 of 13 files are byte-identical across `--workers 100`, `8` and `1`** (`results/draws_primary.csv.gz`, `cells.csv`, `pairs.csv`, `families.csv`, `hypotheses.json`, `summary_tables.md`, `run_manifest.json`, `figures/figure_values.csv`, the four figures and `_build/outer_draws.csv.gz`). This replaces the earlier "not verified" statement (written 12-01-2026 14:40); no result number changes.
3. **Details the protocol left open**, fixed in `ANALYSIS_DECISIONS.md` before the first real-data run: the R3 candidate pool (R2's valid
   pool; `R3full` reported as a sensitivity), the R3 rounding (45/52/53 and 5/5/5 groups, matching the protocol's counts), the RNG order
   inside a draw, the `nocal`/`pooled` variants of R3, the formula for the secondary interval (S-a and S-b), and the decision precedence.
4. **Secondary layer missing for all 6 `SummEval` R3 cells** (0 of 4,000 outer draws completed): a group resample has about 9.5
   distinct articles, and the 30/35/35 split then leaves fewer than 5 articles in a part, so the small-part rule skips every draw.
   As pre-registered, no secondary interval is reported for those cells and the primary layer is unchanged.
5. **The "failure" verdict depends on two choices, and it is a negative result for the cross-entropy (proper-score) side.** (a) The
   failure rule in `PROTOCOL.md` Section 6 reads "both H81-2 and H81-3 fail (Pearson still ties or beats `path_C` in more than 50 percent
   of R2 settings AND beats proper-score selection in R3)". It was applied through its clause "H81-2 and H81-3 both fail". Its gloss
   "Pearson beats proper-score selection in R3" is **not met**: Pearson selection has 0 of 21 formal wins in R3, and proper-score
   selection has the lower mean regret in 18 of 21 R3 settings. (b) The verdict "failure" counts H81-2 by formal Holm wins (10 of 28,
   14 needed) and applies the precedence rule in `ANALYSIS_DECISIONS.md` D4 (failure first), which was written before the run (the file was last
   written at 13:38, the production run started at 13:47). The protocol's own "mixed" clause (Holm-significant wins for `path_C` on some datasets and for `path_A` on others) also
   describes F1 (10 against 3 formal wins), and by point counts H81-2 holds (21 of 28) and the verdict would be "mixed / inconclusive"
   (`results/hypotheses.json`, `verdict_if_H81-2_read_by_point_count`). The "failure" label is kept as the pre-registered outcome and
   is reported as such: under the pre-registered rule, proper-score selection did not beat Pearson-then-calibrate. Under the protocol's
   mixed clause or a point-count reading it would be "mixed / inconclusive".
6. **R2 native-only plus frontier (R2n) sub-table:** `PROTOCOL.md` Section 4.1 asks for it; only its count row is given in the
   descriptive table, and the full values are in `results/cells.csv` (regime `R2n`).

## Reproduce

```bash
python experiments/81_*/scripts/verify_pins.py                      # fetch + rebuild inputs into _build/, 29 SHA-256 checks
python experiments/81_*/scripts/run_exp81.py --workers 8            # all results/ and figures/ (about 33 CPU-hours)
python experiments/81_*/scripts/make_results_tables.py > experiments/81_*/results/results_md_tables.md
python -m pytest -q experiments/81_*/tests/test_exp81.py            # 16 tests
```

Figures (every axis has `ax.grid(True)` and a metric-and-unit label): `figures/regret_by_budget_R1.png`, `regret_by_budget_R2.png`,
`regret_by_budget_R3.png` (mean held-out regret by budget and path, 95 percent intervals over splits), `paired_differences_F1_F3_F4.png`
(the F1, F3, F4 paired differences, Holm-significant formal wins in red); plotted values in `figures/figure_values.csv`.

## Caveats

1. **Retrospective data.** All ratings and judge forecasts were seen in Experiments 23, 28, 46 and 59 (and earlier pool-selection
   results in Experiments 18, 20, 59, 61 and 62 motivated this one). The analysis is pre-registered, the data are not new.
2. **Small, fixed pools and sets.** 150 items per `ChaosNLI`/`DICES` set and 240 summaries (15 articles) per `SummEval` dimension; the
   primary intervals are over splits and label draws of these items, not over new items, judges or tasks. With 15 articles,
   `SummEval` results rest on few independent groups.
3. **The pre-registered "beats" needs Holm significance;** with B = 4,000 the smallest Holm p in a 28-test family is 0.014, so the count
   of formal wins is a conservative count. Point counts are reported beside every decision.
4. **The secondary interval S-b is a rough approximation.** It subtracts the within-dataset split variance from the outer-draw variance;
   bootstrap resamples contain duplicated items, so their split variance differs from the original data's, and the estimate can be
   clipped to zero (S-b about as narrow as the primary interval, for example `ChaosNLI SNLI` n = 10 in F1) or inflated. S-a is the literal
   single-replication interval and is wide by construction. Both are secondary; neither decides a hypothesis.
5. **Calibrator and selection rules.** One calibrator family (multinomial logit on `[log q, 1]`, ridge 1e-3, L-BFGS-B) and one label
   encoding for correlations (`mu_q` against the rating index; on nominal SNLI/MNLI-m that index has no intrinsic order, as in
   Experiment 59). nRPS on SNLI/MNLI-m is a diagnostic in the order contradiction, neutral, entailment.
6. **Undefined correlations** are minus infinity in selection (`path_A`, `path_E`); on the test side they are left out of the mean and
   counted (`cells.csv` `pearson_n_undefined`; 613 undefined draw-level test correlations across 62 R1 cells and 708 across 88 R3full
   cells, from constant forecasts of the fully invalid judge and the constant `qwen2.5-0.5b|verbalized` alphaNLI forecasts; none in R2,
   R2n or R3). In R1, `llama3.2-1b|verbalized` was chosen by `path_C` in 70, `path_B` in 162 and `random_pick` in 259 of the 4,000
   `ChaosNLI`/`DICES` draws, and never by `path_A`, `path_D` or `path_E`.
7. **Not compared here:** training a judge (the paper's end-to-end setting), larger label budgets (n > 60), and other calibrators.
   Mechanism M2 (correlation is intrinsically more sample-efficient) is neither confirmed nor ruled out: Pearson selection is better on
   `SummEval` consistency, raw proper-score selection on `DICES`, and the two tie in most other settings.
8. **Lean.** No new theorem is claimed and nothing in this experiment was machine-checked in Lean; the comparisons are empirical.
