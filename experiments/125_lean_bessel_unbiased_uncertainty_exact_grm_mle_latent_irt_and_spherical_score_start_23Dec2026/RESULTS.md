# Experiment 125 Results: Lean 4.36.0 Bessel-Unbiased Finite-Rater Uncertainty & Spherical Score, Exact Ordered-Threshold GRM MLE, Joint Latent IRT, and Bessel-Unbiased Selective Escalation AURC

## Part A: Lean 4.36.0 Formal Proofs & 25,000 Numerical Checks (`lean/BesselSpherical125.lean`)
- **Lean 4.36.0 (`results/lean_check_125_report.json`):** `7/7` declarations passed with zero warnings and core axioms `[propext, Classical.choice, Quot.sound]` only: `cdf_empHist2`, `two_rater_bessel_unbiased`, `general_r_bessel_unbiased`, `bessel_excess_risk_unbiased`, `cauchy_schwarz_fin`, `spherical_score_proper`, and `spherical_and_brier_order_blind_k3_witness` (exact `K=3` witness where Spherical and Brier tie while `expectedRPS q_far p = 2 * expectedRPS q_near p = 16/25`).
- **Numerical checks (`results/numerical_check_125_report.json`):** `25,000/25,000` checks passed (`0` violations, tolerance `1e-11`, max abs error `2.50e-16`).

## Part B: Exact Ordered-Threshold GRM MLE, Joint 1D Latent IRT, Spherical Score, and Predictive-Median Linear Kappa (`results/exp125_results.json`)
Evaluated across all `12` Git-tracked pools (`dedup_11` dropping paired HS2 F5; `primary_7` strictly distinct full corpora; `n=100`, `80x5` cluster-disjoint outer bootstrap splits, post hoc exploratory):

| Comparator (`Ordinal nRPS` minus Comparator) | All-12 nRPS (sp) | Pos (CI<0) | Primary-7 nRPS (sp) | All-12 `100*W_1` | All-12 Brier (sp) |
|---|---:|---:|---:|---:|---:|
| Exact Ordered-Threshold GRM MLE | **+10.53** | 9/12 (**0**) | **+14.07** | +1.97 | +6.37 |
| Joint 1D Latent IRT Factor Loading (SVD) | **+32.54** | 11/12 (**0**) | **+15.82** | +6.09 | +25.80 |
| Predictive-Median Linear-Weighted $\kappa_{\text{lin}}$ | **+6.53** | 10/12 (**0**) | **+9.20** | +0.97 | +4.57 |
| Bounded Strictly Proper Spherical Score | **+0.61** | 6/12 (**0**) | **+0.99** | +0.08 | -0.07 |
| Anchor: Spearman / Pearson | +12.90 / +10.40 | 10/12, 9/12 (**0**) | +16.21 / +13.81 | +2.31 / +1.89 | +8.74 / +6.64 |

- **Adverse/nuance disclosure:** Bounded strictly proper Spherical Score avoids calibration blindness (trailing `nRPS` by only `+0.61` sp all-12 / `+0.99` sp primary-7, `0/12` CIs `< 0`) and has a negligible `-0.07` sp edge on order-blind Brier.

## Part C: Exact Per-Item Bessel-Unbiased Selective Human-Escalation AURC (`results/exp125_results.json`)
Evaluated on the `7` strictly distinct primary multi-rater corpora (`100%` of items verified `R_i >= 2`, exact $\widehat{U}_{\text{Bessel}}(\hat H_i) = \frac{R_i}{R_i - 1} U_{\mathrm{RPS}}(\hat H_i)$ oracle floor, exact $\lfloor 0.20 M \rfloor / M$ random escalation baseline; still simulated on the same finite panel, not live human deployment):
- **Bessel-Unbiased Selective AURC (`Top-1 Proper` vs Spearman / Pearson):** **+11.66** (`5/7` CI `>0`, `0/7` CI `<0`, Frontier-3 `+2.84`) / **+10.14** sp (`3/7` CI `>0`, `0/7` CI `<0`, Frontier-3 `+1.92`).
- **Bessel-Unbiased Selective AURC (`Simplex-J` vs Spearman):** **+14.77** sp (**`7/7` CI `>0`**, `0/7` CI `<0`, Frontier-3 `+3.66`).
- **Within-`Top-1 Proper` $U_{\mathrm{RPS}}$ vs exact $\lfloor 0.20 M \rfloor / M$ random 20% escalation:** **+3.65** sp (`5/7` CI `>0`, `0/7` CI `<0`, Frontier-3 `+2.92`) vs plug-in `+4.03` sp (Frontier-3 `+3.70`), showing finite-rater plug-in bias accounts for only `0.38` sp (`0.78` sp Frontier-3).
