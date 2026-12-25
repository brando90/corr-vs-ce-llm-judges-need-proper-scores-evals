# Statement-against-text audit of the Lean files of Exps 119A, 122A, 125A, 127A (12-25-2026)

**Result.** All 28 theorem statements that the paper cites for these four experiments say what the paper's Lean table says they prove. One notation error in the body was fixed, and one citation was added in the appendix. Five scope notes are listed below; none of them needs a change to a claim.

**Method.** Each cited statement was read in the compiled source and compared with (a) its row in the paper's Lean table (`tab:lean`, Appendix B) and (b) the Section 2 sentence that cites Exps 119A, 122A, 125A and 127A. One model read them; no second reviewer. The files compile with the standard axioms only (see `lean_recompile_round16_report.json` in this folder).

**Index convention.** The Lean files use `K + 1` classes and `K` cutpoints; the paper's body uses `K` classes and `K - 1` cutpoints. The caption of the Lean table states this. Below, `K` is the Lean index, `R(q)` is the expected normalized ranked probability score (nRPS) of forecast `q` under the rating law `p`, `U(p) = R(p)` under `p` itself, and `D(q1, q2)` is the mean squared distance between the two cumulative distributions.

## Exp 119A: `experiments/119_*/lean/StackingRegret119.lean`

| Theorem | What the Lean statement proves | Paper wording | Match |
|---|---|---|---|
| `cdf_affine_comb` | the cumulative distribution of `w q1 + (1 - w) q2` is the same combination of the two cumulative distributions, any real `w` | (helper, listed by name) | yes |
| `ordinalRPS_ambiguity_decomp` | `R(w q1 + (1 - w) q2) = w R(q1) + (1 - w) R(q2) - w (1 - w) D(q1, q2)`, any real `w`, given `sum p = 1` | exact ambiguity identity | yes |
| `ordinalRPS_jensen_two` | for `0 <= w <= 1`: `R(mix) <= w R(q1) + (1 - w) R(q2)` | convexity on `w` in `[0, 1]` | yes |
| `ordinalRPS_dominant_no_dilution` | if `D(q1, q2) <= R(q2) - R(q1)` and `w <= 1` then `R(q1) <= R(mix)` | dominance non-dilution | yes (note 1) |
| `ordinalRPS_equal_risk_half_gain` | if `R(q1) = R(q2)` then `R(q1/2 + q2/2) = R(q1) - D(q1, q2)/4` | equal-risk gain of `D/4` at `w = 1/2` | yes |
| `multi_judge_regret_bound` | `m >= 1`, `N > 0`, `w > 0`, `Delta_j >= 0`, `p_w(j) >= 0`, `sum_j p_w(j) <= 1`, `p_w(j) <= exp(-2 N Delta_j^2 / w^2)` imply `sum_j Delta_j p_w(j) <= w (sqrt(log m) + 1/sqrt(2e)) / sqrt(N)` | same bound, same hypotheses | yes (note 2) |
| `stacking_regret_witness` | one concrete instance (3 classes; 2 suboptimal judges), proved by applying the two general theorems | non-zero witness | yes |

## Exp 122A: `experiments/122_*/lean/SimplexArgmin122.lean`

| Theorem | What the Lean statement proves | Paper wording | Match |
|---|---|---|---|
| `cdf_simplex_comb` | the cumulative distribution of `sum_j w_j q_j` is the same combination of the judges' cumulative distributions | (helper, listed by name) | yes |
| `ordinalRPS_j_simplex_ambiguity` | given `sum p = 1` and `sum w = 1`: `R(qbar_w) = sum_j w_j R(q_j) - sum_j w_j D(q_j, qbar_w)` | J-judge simplex ambiguity | yes |
| `ordinalRPS_j_simplex_jensen` | with `w_j >= 0` in addition: `R(qbar_w) <= sum_j w_j R(q_j)` | convexity on the simplex | yes |
| `ordinalRPS_self_uncertainty_eq` | given `sum q = 1`: `U(q) = (1/K) sum_c F_c(q) (1 - F_c(q))` | Bayes self-uncertainty | yes |
| `argmin_suboptimal_probs_valid` | on a finite probability space, if `jhat` minimizes the empirical risk then the selection probabilities satisfy `p_w(j) >= 0`, `sum_j p_w(j) <= 1`, `p_w(j) <= P(Rhat_j <= Rhat_0)` | ERM argmin bridge | yes |
| `end_to_end_argmin_regret_bound` | with `m >= 1`, `N > 0`, `w > 0`, `Delta_j >= 0`, `Delta_0 = 0` and `P(Rhat_j <= Rhat_0) <= exp(-2 N Delta_j^2 / w^2)`: `E[Delta_jhat] <= w (sqrt(log m) + 1/sqrt(2e)) / sqrt(N)` | same bound, same hypotheses | yes (note 2) |
| `simplex_argmin_witness` | one concrete instance (3 judges, 3 classes, a 2-point probability space), proved by applying the two general theorems | non-zero witness | yes |

## Exp 125A: `experiments/125_*/lean/BesselSpherical125.lean`

| Theorem | What the Lean statement proves | Paper wording | Match |
|---|---|---|---|
| `cdf_empHist2` | the cumulative distribution of the two-rating histogram is the average of the two indicator distributions | (helper, listed by name) | yes |
| `two_rater_bessel_unbiased` | given `sum p = 1`: `sum_{y1, y2} p(y1) p(y2) * 2 U(H_2(y1, y2)) = U(p)` (product law of two ratings, no moment hypothesis) | exact 2-rater Bessel unbiasedness | yes |
| `general_r_bessel_unbiased` | for `R >= 2`, given `E[Fhat_c] = F_c(p)` and `E[Fhat_c^2] = F_c^2 + F_c (1 - F_c)/R`: `E[(R/(R-1)) (1/K) sum_c Fhat_c (1 - Fhat_c)] = U(p)` | general `R`, given binomial first and second moments | yes |
| `bessel_excess_risk_unbiased` | under the same moment hypotheses, with `H` summing to 1 and unbiased for `p`: `E[R(q; H) - (R/(R-1)) U(H)] = D(q, p)` | unbiased plug-in excess risk | yes |
| `cauchy_schwarz_fin` | `(sum u_i v_i)^2 <= (sum u_i^2)(sum v_i^2)` | finite Cauchy–Schwarz | yes |
| `spherical_score_proper` | for nonzero `p`, `q`: `(p . q)/norm(q) <= (p . p)/norm(p)` | Spherical score properness | yes (note 3) |
| `spherical_and_brier_order_blind_k3_witness` | `p = (1, 0, 0)`, `q_near = (1/5, 4/5, 0)`, `q_far = (1/5, 0, 4/5)`: equal Spherical and Brier scores; nRPS `8/25` and `16/25` | 3-class witness, nRPS doubles | yes |

## Exp 127A: `experiments/127_*/lean/SingleRatingPairRPS127.lean`

| Theorem | What the Lean statement proves | Paper wording | Match |
|---|---|---|---|
| `single_rating_emp_risk_unbiased` | for `M` items with laws `p_i` (each summing to 1) and any function `S`: under the product law, `E[(1/M) sum_i S(q_i, Y_i)] = (1/M) sum_i E_{p_i}[S(q_i, Y)]` | single-rating empirical risk is unbiased for any scoring rule | yes |
| `abs_sub_eq_sum_indCdf_xor` | `abs(y1 - y2)` equals the number of cutpoints that separate `y1` and `y2` | indicator identity | yes |
| `pair_l1_gap_unbiased_for_self_uncertainty` | given `sum p = 1`: `E[abs(Y1 - Y2)/(2K)] = U(p)` under the product law | general-`K` unbiasedness | yes |
| `pair_l1_eq_two_rater_bessel` | pointwise: `abs(y1 - y2)/(2K) = 2 U(H_2(y1, y2))` | pointwise equivalence | yes |
| `single_rating_expectation_affine` | the expectation of a function of one rating is affine in the rating law | affinity of one-rating expectations | yes |
| `no_single_rating_unbiased_rps_uncertainty` | for `K >= 1`: no function `g` of one rating has `E_p[g(Y)] = U(p)` for every probability vector `p` | one-rating impossibility | yes (note 4) |
| `pair_rps_witness_k4` | uniform law on 4 classes: `U = 5/24` and `E[abs(Y1 - Y2)/6] = 5/24` | exact witness | yes |

## Scope notes

1. `ordinalRPS_dominant_no_dilution` needs `w <= 1`. The table row gives the implication without restating the range of `w`; it follows the item "convexity on `w` in `[0, 1]`".
2. In both regret bounds the tail bound `exp(-2 N Delta_j^2 / w^2)` is a hypothesis; Lean does not derive it from Hoeffding's inequality in these files. The body says "under pairwise tails" and the table says "given".
3. `spherical_score_proper` proves the weak inequality (properness). Strict properness of the Spherical score is a published result (Gneiting and Raftery 2007, Section 3.1: "The scoring rules in Examples 1–3 are strictly proper"; Example 2 is the Spherical score; read in the paper on 12-25-2026) and is not Lean-checked. The Lean table claims properness only. The appendix sentence that calls the Exp 125 baseline "strictly proper" now cites that paper.
4. "`R >= 2` necessary and sufficient": necessity is `no_single_rating_unbiased_rps_uncertainty` (stated for functions of one rating; a randomized estimator has the same expectation as its conditional mean given the rating). Sufficiency is Lean-checked for `R = 2` (`pair_l1_gap_unbiased_for_self_uncertainty`, `two_rater_bessel_unbiased`). For `R > 2` it follows by using two of the ratings (a one-line argument, not a separate Lean theorem), or from `general_r_bessel_unbiased` under its moment hypotheses.
5. The identities are proved for real vectors that sum to 1; non-negativity is assumed only where the table above says so. The Lean statements are therefore at least as general as the paper's statements on the probability simplex.

## Changes made to the paper

1. `sections/02_theory.tex`: "unconditional on `(Fin(K+1))^2`" became "unconditional on `{1, ..., K}^2`". The sentence uses the body's `K` (number of classes) everywhere else, so the Lean index was off by one there.
2. `sections/B_overnight_appendix.tex`: citation of Gneiting and Raftery (2007) added after "bounded strictly proper Spherical Score".
