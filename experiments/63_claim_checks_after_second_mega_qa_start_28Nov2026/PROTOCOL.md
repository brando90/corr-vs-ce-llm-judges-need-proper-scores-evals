# Experiment 63: claim checks after the second mega QA (11-28-2026) — protocol

Frozen on 11-28-2026 in the commit that adds this file, before any script of this folder is run. Origin: two independent reviews of commit aafdfea, Codex gpt-6.2-astra at ultra effort and Fable 5.2 at max effort (reports in `docs/notes/qa_codex_vals_astra62_ultra_28Nov2026c.md` and `docs/notes/qa_fable52_mega_28Nov2026.md`). Nothing here is a new empirical finding about judges: parts 1 and 3 re-read frozen results, parts 2 and 4 are exact checks of mathematical statements. Every claim below is a *reviewer-reported* claim until the script prints it.

## Part 1: invalid judge outputs (data: the frozen bundle of Experiments 44, 46, 57)

Claim to check: Experiment 28's frozen rule replaces a judge response that could not be parsed by the uniform forecast, and the paper does not say how often that happens. For each of the five frontier judges and each of the five sets, `scripts/invalid_outputs.py` prints the number and share of invalid outputs, and for DICES-350 the mean forecast probability of "unsafe" with the placeholders (the paper's number) and over valid outputs only. Reported values to compare against (Fable and the main session's own recount): at most 14.2% of the items of any judge and set, DICES-350 counts 0, 2, 7, 0 and 21 of 350, and valid-only rates 13.8, 23.9, 11.6, 13.6 and 7.0 percent for GPT-6 Astra, Claude Opus 5.5, Kimi K3, GLM 5.3 and DeepSeek V4.1 Flash. A mismatch is reported as a mismatch.

## Part 2: exact checks of statements in the paper (code checks of known laws, not evidence about real judges)

`scripts/claims_numerics.py`, seed 20261128, exact fractions, PASS or FAIL per claim, nonzero exit on any failure, identical output on two runs:

- N1, N2: two independent ratings of an item give an unbiased estimate of the oracle-risk term of normalized Brier, `(1/2)(1 - sum_j p_j^2)`, and of normalized RPS, `(1/(K-1)) sum_{j<K} P_j (1 - P_j)` (600 random laws, K = 2..6).
- N3: exact-label agreement does not determine the RPS term (K = 3: uniform on {1,2} and on {1,3} both have agreement 1/2, RPS terms 1/8 and 1/4).
- N4: majority-label accuracy against an empirical panel majority: two votes with P(1) = 3/5 and ties assigned to 0 give verdict 1 with probability 9/25 (counterexample), while odd binary panels recover the population mode (789 random laws).
- N5: squared Pearson correlation equals one minus the best affine refit error over the rating variance (279 laws), and the signed correlation is not a function of that error (Y = S and Y = -S).
- N6: two items with equal means make the mean readout constant, so a correlation with it is zero even though ratings vary between items.
- N7 (new): the proper-score decomposition identity of appendix C (`E S(q,Y) = E S(pbar,Y) - E d(pbar,p_q) + E d(q,p_q)`) holds exactly for improper scores too (two improper scores, 400 random finite laws each), with negative resolution or calibration terms in some laws; this checks the sentence "holds for any score S".
- N8 (new): with one rating per item and unrestricted item laws there is no unbiased estimator of `p(1-p)` (closed form: no function of one binary rating has expectation `p(1-p)` for all p).

## Part 3: post hoc recount of Experiment 46's frozen pairwise results (`scripts/posthoc_recount.py`, no new bootstrap)

Reads `46_*/results/pairwise.csv` (panel `frontier_full|raw`, 50 comparisons = 10 judge pairs x 5 sets).

1. Reproduce the frozen Holm adjustment (family: all 50 comparisons within each metric) and the frozen counts (0 significant Pearson reversals, 6 Pearson point reversals; 2 significant Spearman reversals, one pair, SNLI and MNLI), exactly.
2. Post hoc: the three sets whose labels need no assumed order (alphaNLI with two classes, DICES-350 and DICES-990, which are ordered) form 30 comparisons. Recompute Holm over those 30 for each metric and the proper score, and count significant and point reversals for Pearson, Spearman, top-1 agreement and kappa. A reversal and its significance are defined as in `46_*/scripts/analyze_rank_reversal.py`: opposite preferences of the metric and the primary proper score, both adjusted p < 0.05.
3. Post hoc: the number of comparisons (of 50 under the frozen correction, and of 30 under the recomputed one) in which both the Pearson difference and the primary proper-score difference are significant, and in how many of those the two orders agree.

Reviewer-reported values to compare against: 0 significant Pearson reversals and 4 point reversals on the 30; one significant Spearman reversal on the 30 (GPT-6 Astra above GLM 5.3 on DICES-350; Holm p 0.036 and 0.030 recomputed, 0.052 and 0.050 frozen); both Pearson and proper-score differences significant in 18 of 50, with the orders agreeing in all 18. A mismatch is reported as a mismatch. All of part 3 is post hoc.

## Part 4: Lean 4 (`lean/MegaQA28Nov.lean`)

General statements, compiled with the repository's pinned toolchain (`leanprover/lean4:v4.36.0`, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`) and the standard three axioms only: the pair identity behind N1 for the Brier score (any K), the three-label counterexample of N3 over the rationals, the two-vote panel counterexample of N4, the affine-refit sign example of N5, the decomposition identity for an arbitrary score function (N7), and the nonexistence of an unbiased one-rating estimator for a two-category item (N8). The absolute-difference form of N2 for any K stays "numerically checked, Lean pending" unless a general proof compiles. Output, axioms, toolchain and command are saved next to the file.

## Success and failure

A part passes when its script reproduces the stated values (or states plainly where it does not). Failures are not hidden: a failing check is reported in the README with what was wrong, the claim or the check.
