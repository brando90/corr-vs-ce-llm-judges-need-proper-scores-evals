# Experiment 125 Protocol: Lean 4.36.0 Bessel-Unbiased Finite-Rater Uncertainty & Spherical Score, Exact Ordered-Threshold GRM MLE, Joint Latent IRT, and Bessel-Unbiased Selective Escalation AURC

- **Date:** 12-23-2026
- **Folder:** `experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/`
- **Budget:** Mac CPU + Lean 4.36.0 (`$0.00` cash spend).

## Part A (`lean/BesselSpherical125.lean`, `scripts/numerical_check_125.py`)
- Formalize and verify 7 declarations in Lean 4.36.0 (`Mathlib v4.36.0`, zero warnings, core axioms `[propext, Classical.choice, Quot.sound]` only):
  1. `cdf_empHist2`
  2. `two_rater_bessel_unbiased` (exact finite product-measure expectation on `(Fin (K+1))^2`)
  3. `general_r_bessel_unbiased` (general $R \ge 2$ binomial-moment Bessel de-biasing)
  4. `bessel_excess_risk_unbiased` (unbiased plug-in excess risk `expectedRPS q Hhat - (R/(R-1)) * expectedRPS Hhat Hhat`)
  5. `cauchy_schwarz_fin`
  6. `spherical_score_proper`
  7. `spherical_and_brier_order_blind_k3_witness` (exact `K=3` tie on Spherical and Brier, `2x` gap on ordinal `nRPS`)
- Run `25,000` standalone numerical checks (`0` violations, tolerance `1e-11`).

## Part B (`scripts/run_exp125_bessel.py` — 12 Git-tracked pools, `dedup_11`, `primary_7`; `n=100`, `80x5` cluster-disjoint splits)
- Compare `Ordinal nRPS` on held-out `nRPS (sp)`, normalized `100 * W_1`, and `Brier (sp)` against:
  1. `exact_ordered_grm_mle`: True multinomial ordered-threshold Samejima GRM / McCullagh proportional-odds category-likelihood MLE with softplus-ordered thresholds $\tau_0 < \dots < \tau_{K-2}$ and analytic gradient (`lam = 0.05`).
  2. `joint_latent_irt_loading`: Strictly validation-only 1D SVD factor loading across the `J` judges + human validation votes, oriented positively with human votes.
  3. `spherical_proper`: Strictly proper bounded Spherical Score $q_y / \|q\|_2$.
  4. `median_kappa_lin`: Bayes-$L_1$-optimal predictive-median linear-weighted Cohen's $\kappa_{\text{lin}}$.
  5. Anchor comparators: `spearman`, `pearson`.

## Part C (`scripts/run_exp125_bessel.py` — 7 strictly distinct primary multi-rater corpora; `n=100`, `80x5` splits)
- Assert `R_i >= 2` on `100%` of items across all `7` corpora.
- Replace the plug-in oracle floor $U_{\mathrm{RPS}}(\hat{H}_i)$ with the exact per-item Bessel-unbiased estimator $\widehat{U}_{\text{Bessel}}(\hat{H}_i) = \frac{R_i}{R_i - 1} U_{\mathrm{RPS}}(\hat{H}_i)$ and compare within-Proper $U_{\mathrm{RPS}}$ escalation against the exact discrete $\lfloor 0.20 M \rfloor / M$ random escalation baseline.
