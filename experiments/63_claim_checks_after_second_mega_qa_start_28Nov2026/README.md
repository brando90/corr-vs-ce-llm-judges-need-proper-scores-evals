# Experiment 63: claim checks after the second mega QA (11-28-2026)

**TLDR:** Two independent reviews of commit aafdfea (Codex gpt-6.2-astra at ultra effort, Fable 5.2 at max effort) reported claims that needed a script or a proof before the paper could repeat them. All checks ran and every reviewer-reported value reproduced. (1) Invalid judge outputs (replaced by the uniform forecast under Experiment 28's frozen rule): 0 to 14.2% of the items per judge and set, with DICES-350 counts 0, 2, 7, 0 and 21 of 350; the largest share is Kimi K3 on ChaosNLI MNLI-m (85 of 600). (2) Eleven exact numerical checks of statements in the paper pass, with every claimed-false statement tested as a failing case (seed 20261128, identical on two runs). (3) Post hoc recount of Experiment 46's frozen pairwise results: on the 30 comparisons whose labels need no assumed order (alphaNLI, DICES-350, DICES-990) there are 0 significant Pearson reversals (4 point reversals) and 1 significant Spearman reversal (GPT-6 Astra above GLM 5.3 on DICES-350, which the frozen 50-comparison Holm correction leaves at p = 0.052 and 0.050); in the 18 of 50 comparisons where the Pearson difference and the primary proper-score difference are both significant, the two orders agree in all 18. (4) Lean 4 (Lean 4.36.0, Mathlib `fc4f59e5`, standard three axioms, no `sorry`): eight theorems, including the decomposition identity for an arbitrary score and the nonexistence of an unbiased one-rating estimator for two categories. Parts 1 and 3 re-read frozen results; part 3 is post hoc.

**Status:** results. Protocol (frozen before any script ran): [`PROTOCOL.md`](PROTOCOL.md). How to read the numbers: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md). Reproduce: `python experiments/63_*/scripts/invalid_outputs.py`, `python experiments/63_*/scripts/claims_numerics.py` (exit code 0 on success), `python experiments/63_*/scripts/posthoc_recount.py`, `python -m pytest experiments/63_*/tests -q` (6 pass), Lean command below.

## Part 1: invalid judge outputs

Data: the frozen bundle of Experiments 44, 46 and 57 (five frontier judges, five public rating sets, temperature 0). An output is invalid when it could not be parsed; Experiment 28's frozen rule replaces it by the uniform forecast. Counts are items and shares of the set's items; lower is better and 0 means every response parsed.

| Set (items) | GPT-6 Astra | Claude Opus 5.5 | Kimi K3 | GLM 5.3 | DeepSeek V4.1 Flash |
|---|---|---|---|---|---|
| ChaosNLI SNLI (600) | 0 (0.0%) | 15 (2.5%) | 52 (8.7%) | 4 (0.7%) | 15 (2.5%) |
| ChaosNLI MNLI-m (600) | 0 (0.0%) | 7 (1.2%) | 85 (14.2%) | 13 (2.2%) | 51 (8.5%) |
| alphaNLI (400) | 0 (0.0%) | 17 (4.2%) | 8 (2.0%) | 36 (9.0%) | 34 (8.5%) |
| DICES-350 (350) | 0 (0.0%) | 2 (0.6%) | 7 (2.0%) | 0 (0.0%) | 21 (6.0%) |
| DICES-990 (400) | 0 (0.0%) | 0 (0.0%) | 16 (4.0%) | 1 (0.2%) | 18 (4.5%) |

Largest share in any judge-by-set cell: 14.2% (Kimi K3 on ChaosNLI MNLI-m, 85 of 600). Effect on the DICES-350 "unsafe" statement in the paper: the mean forecast probability of "unsafe" is between 8.6% and 24.0% with the placeholders and between 7.0% and 23.9% over valid outputs only (human rate 32.7%), so "at most 24%" holds either way:

| Judge | With the placeholders (the number the paper reports) | Over valid outputs only |
|---|---|---|
| GPT-6 Astra | 13.8 | 13.8 |
| Claude Opus 5.5 | 24.0 | 23.9 |
| Kimi K3 | 12.0 | 11.6 |
| GLM 5.3 | 13.6 | 13.6 |
| DeepSeek V4.1 Flash | 8.6 | 7.0 |

## Part 2: exact checks of statements in the paper

`scripts/claims_numerics.py` (seed 20261128, exact fractions; the output is saved in `results/claims_numerics_output.txt` and is identical on two runs). These are code checks of mathematical statements, not evidence about real judges. Status uses the repository's labels; "Lean" names a theorem in `lean/MegaQA28Nov.lean` unless another file is given.

| Check | Statement | Numerics | Status |
|---|---|---|---|
| N1 | two independent ratings give an unbiased estimate, (1/2)1[Y1 != Y2], of the normalized-Brier oracle-risk term (1/2)(1 - sum p^2) | 600 laws, K = 2..6, 0 violations | Lean-checked, general K, reals: `pair_estimator_brier` (with `pair_disagreement`) |
| N2 | the estimate |Y1 - Y2|/(2(K-1)) is unbiased for the normalized-RPS oracle-risk term (1/(K-1)) sum_(j<K) P_j(1 - P_j) | 600 laws, K = 2..6, 0 violations | Lean-checked special case K = 3: `pair_estimator_rps_three`; general K: numerically checked, Lean pending |
| N3 | exact-label agreement does not determine the RPS oracle-risk term (K = 3: uniform on {1,2} and on {1,3} both give agreement 1/2, RPS terms 1/8 and 1/4) | exact counterexample | Lean-checked special case (closed instance, rationals): `rps_agreement_counterexample` |
| N4a | accuracy against an empirical panel majority need not be maximized by the population mode (two votes, P(1) = 3/5, ties to 0: verdict 1 with probability 9/25) | exact counterexample | Lean-checked special case (closed instance): `panel_majority_counterexample` |
| N4b | odd binary panels (1, 3, 5, 7 votes) recover the population mode | 789 laws, 0 violations | numerically checked, Lean pending |
| N5a | with positive variances, squared Pearson correlation = 1 - MSE(best affine refit)/Var(Y) | 279 laws, 0 violations | Lean-checked, finite laws (cited, not re-proved here): `Point2.FinLaw.r_sq_identity`, `r_sq_eq_one_sub_min` in `docs/notes/point2_support_27Nov2026/lean/Point2/Moments.lean` |
| N5b | the signed correlation is not a function of the refit error (Y = S and Y = -S: refit error 0 and 0, r = +1 and -1) | exact counterexample | Lean-checked special case (closed instance): `affine_refit_sign_example` |
| N6 | "ratings vary between items" does not suffice for the sampled-readout comparison: if the item means are equal the mean readout is constant and its Pearson correlation is undefined | exact counterexample | numerically checked, Lean pending (the theorem with the corrected hypotheses, item means differ and positive average within-item variance, is Lean-checked for finite laws: `PlanAudit.Model.anti_proper`, `Point2.Sampled.Model.anti_proper`) |
| N7 | the decomposition E S(q,Y) = E S(pbar,Y) - E d(pbar,p_q) + E d(q,p_q) holds for any score S, proper or not | improper cubic and linear scores, 400 laws each, 0 violations; the resolution or calibration term is negative in 7 and 38 laws | Lean-checked, finite types, reals: `decomposition_any_score` (propriety is needed only for d >= 0) |
| N8 | with one rating per item and unrestricted item laws there is no unbiased estimator of p(1 - p) | unbiasedness at p = 0 and p = 1 forces the estimator to 0; best worst-case bias 1/8 | Lean-checked special case (two categories): `no_unbiased_estimator_one_rating`; the best worst-case bias 1/8 is numerically checked (it equals half the largest gap between p(1-p) and its chord) |

The first line of `scripts/claims_numerics.py` output for each claimed-false statement says "counterexample found"; `tests/test_exp63.py` checks that those lines exist.

## Part 3: post hoc recount of Experiment 46's pairwise results

Data: Experiment 46's frozen `results/pairwise.csv`, panel `frontier_full|raw` (five frontier judges, five public rating sets, 10 judge pairs per set = 50 comparisons; paired item-cluster bootstrap p-values from the frozen run, 4,000 draws, two-sided percentile with the (B+1) correction; every difference is judge A minus judge B). Pearson and Spearman compare the judge's expected score with the item's mean human score; top-1 agreement is the share of items where the judge's most probable label equals the modal human label (ties split credit); kappa is Cohen's kappa between the judge's most probable label and the human majority label. A *reversal* is a comparison where a correlation or agreement metric and the primary proper score (Brier on the NLI sets, normalized RPS on DICES) prefer different judges of the pair; it is *significant* when both Holm-adjusted p-values are below 0.05.

Step 1 reproduces the frozen result exactly (largest absolute difference between recomputed and saved Holm-adjusted p-values: 0.0e+00; counts equal `46_*/results/summary.json`). Steps 2 and 3 are **post hoc**: the 30-comparison family (alphaNLI with two classes, DICES-350 and DICES-990, whose labels are ordered) was chosen after the results were seen, and Holm over 30 is less strict than the frozen Holm over 50. The 20 excluded comparisons are on ChaosNLI SNLI and MNLI-m, whose three nominal classes (entailment, neutral, contradiction) Experiment 46 coded as ordered for the correlations and for the RPS; that coding is an assumption, and Experiment 60's protocol calls an arbitrary numeric coding of nominal classes not meaningful.

| Metric | Point reversals, 50 | Significant reversals, 50 (frozen Holm) | Point reversals, 30 | Significant reversals, 30 (post hoc Holm) | Metric difference and proper-score difference both significant, 50 (number whose two orders agree) | Same, 30 (post hoc Holm) |
|---|---|---|---|---|---|---|
| pearson | 6 | 0 | 4 | 0 | 18 of 50 (18 agree) | 11 of 30 (11 agree) |
| spearman | 10 | 2 | 6 | 1 | 15 of 50 (13 agree) | 10 of 30 (9 agree) |
| top1 | 12 | 0 | 7 | 0 | 4 of 50 (4 agree) | 2 of 30 (2 agree) |
| kappa | 12 | 0 | 8 | 0 | 4 of 50 (4 agree) | 3 of 30 (3 agree) |

The single significant reversal in the 30-comparison family: Spearman correlation prefers gpt-6-astra to glm-5.3 on dices350 by +0.093 (95% interval +0.035 to +0.155), while the normalized RPS of gpt-6-astra is worse by +0.0104 (+0.0041 to +0.0166); Holm p = 0.036 (Spearman) and 0.030 (RPS) over the 30 comparisons, 0.052 and 0.050 under the frozen correction over 50. The frozen result of Experiment 46 (0 of 50 Pearson reversals significant; 2 Holm-significant Spearman reversals, one judge pair, SNLI and MNLI-m) is unchanged.

## Part 4: Lean 4

File: `lean/MegaQA28Nov.lean`. Toolchain: `leanprover/lean4:v4.36.0` (the repository's pin, `docs/notes/point2_support_27Nov2026/lean/lean-toolchain`); Lean 4.36.0, commit 611c117b. Mathlib revision `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (`docs/notes/point2_support_27Nov2026/lean/lake-manifest.json`), taken from the prebuilt scratch project `/tmp/leanproj` (never rebuilt). Command: `LEAN_PATH=<the build/lib/lean directories of the lake packages Cli, batteries, Qq, aesop, proofwidgets, importGraph, LeanSearchClient, plausible, mathlib> lean MegaQA28Nov.lean` (about 20 seconds). Compiler output with `#print axioms` for every theorem, saved in `lean/compile_output_28Nov2026.txt` (exit code 0, no errors, no warnings, no `sorry`, no `admit`, no new axiom; every theorem depends only on `propext`, `Classical.choice`, `Quot.sound`).

Theorems and their exact scope: `pair_disagreement`, `pair_estimator_brier` (general K, reals); `rps_agreement_counterexample` (K = 3, rationals, closed instance); `panel_majority_counterexample` (rationals, closed instance); `affine_refit_sign_example` (rationals, closed instance; the general sign flip is `Point2.FinLaw.pearson_affine_neg`); `decomposition_any_score` (finite outcome and forecast-value types, reals, arbitrary score function S); `no_unbiased_estimator_one_rating` (two categories, one item); `pair_estimator_rps_three` (K = 3, reals). Not proved: the absolute-difference pair identity for every K (numerics N2 only).

Also recorded (not part of this experiment's claims): recompiling the repository's 30 Lean files with this toolchain on 11-28-2026 gave 29 compiled files and one failure, Experiment 18's frozen `x_CEvsCorr` file (a Lean 4.22-era file that does not elaborate under 4.36.0); record in `docs/notes/lean_recompile_28Nov2026.md`. That file is frozen and was not edited.

## Differences from the protocol (disclosed)

1. Protocol wording for N6 says "a correlation with it is zero"; with a constant readout the Pearson correlation is undefined (0/0). The check prints "undefined", and the paper's hypothesis wording follows that.
2. `pair_estimator_rps_three` (K = 3 special case of N2) was added after the protocol was frozen, because the general-K form stays numerics only; the protocol's Part 4 list is otherwise the compiled list.
3. `tests/test_exp63.py` was added (the protocol did not name tests); it checks the numerics output twice, the claimed-false cases, the Holm routine on hand-computed cases, the saved recount and invalid-output numbers, and the Lean output.

## Limits

Parts 1 and 3 re-read frozen results: no new model calls, no new bootstrap; part 3's 30-comparison family and its less strict correction are post hoc; a Spearman reversal at Holm p of 0.036 and 0.030 is a single comparison among 30 and not a pre-registered finding. Part 2 checks known laws of finite distributions and says nothing about real judges. Part 4 proves finite-law statements over the reals or rationals; it does not prove the continuous-law versions. The sample of invalid outputs is a property of these five judges, one prompt template and temperature 0; it does not say how often another prompt or setting fails to parse.

## Files

`PROTOCOL.md`, `HOW_TO_READ_RESULTS.md`, `scripts/{claims_numerics.py, invalid_outputs.py, posthoc_recount.py}`, `tests/test_exp63.py`, `lean/{MegaQA28Nov.lean, compile_output_28Nov2026.txt}`, `results/{claims_numerics_output.txt, invalid_outputs.csv, invalid_outputs.md, posthoc_recount.json, posthoc_recount.md}`.

**TLDR (again):** [Experiment 63] Every reviewer-reported claim reproduced: at most 14.2% invalid outputs per judge and set, eleven exact checks pass, a post hoc 30-comparison recount finds no significant Pearson reversal and one Spearman reversal, and eight Lean theorems compile with the standard axioms.
