# Exp 116 Protocol (12-22-2026): Leak-Free Prospective Validation-Only Pool Diagnostic & Leave-One-Dataset-Family-Out (LODFO) Regret Prediction

## 1. Scientific Motivation
Round 9 Mock Reviewer 2 noted that plotting full-dataset pool rank alignment $\rho_{\text{pool}}$ against held-out proper-score selection regret (`Exp 106`, `Figure 2a`) is descriptive because both quantities share test-set judge performance information. `Exp 116` tests whether a practitioner with **only $n$ single-rating validation labels** $S_{\text{val}}$ on a strictly cluster-disjoint validation split (zero access to test items or test multi-rater histograms) can **prospectively predict** both (i) whether proper-score selection yields a material held-out gain ($> +1.0$ sp) and (ii) the magnitude of held-out regret reduction $\Delta^{\text{test}}$.

## 2. Strictly Leak-Free Validation-Only Diagnostics
On every cluster-disjoint split $(S_{\text{val}}, S_{\text{test}})$ (`assert len(set(val_clusters) & set(test_clusters)) == 0`) with $n = 100$ single-vote validation labels (plus $n \in \{25, 50, 100, 200\}$ budget sweep):
1. **Cluster-grouped 5-fold out-of-fold validation gain $\hat{\Delta}_{\text{oof}}^{\text{val}}(S_{\text{val}})$:**
   - Partition $S_{\text{val}}$'s validation clusters into 5 inner folds $F_1, \dots, F_5$.
   - On each inner training set $S_{\text{val}} \setminus F_f$, select $\hat{j}_{\nRPS}^{(-f)} = \arg\min_j \widehat{\nRPS}_j$ and $\hat{j}_{\text{corr}}^{(-f)} = \arg\max_j \hat{\rho}_j$ for $\text{corr} \in \{\text{Spearman}, \text{Pearson}\}$.
   - Score single-vote RPS difference on held-out inner fold $F_f$ (whose expectation equals the exact multi-rater RPS difference by linearity of proper-score decomposition, `Exp 115A`), and normalize by $100 / \widehat{\RPS}_{\text{base}}(S_{\text{val}})$.
2. **Validation selector-disagreement rate $\hat{p}_{\text{dis}}^{\text{val}}(S_{\text{val}})$** and **validation pool rank alignment $\hat{\rho}_{\text{pool}}^{\text{val}}(S_{\text{val}})$** via 40 inner cluster-bootstrap resamples of $S_{\text{val}}$ alone.

## 3. Locked Prospective Triage Rule & LODFO Prediction (Frozen Before Exp 117)
- **Zero-tuning triage rule:** Flag pool as `PREDICTED_MATERIAL_GAIN` iff $\hat{\Delta}_{\text{oof}}^{\text{val}} > +1.0$ sp, else `LOW_GAIN_ALIGNED`.
- **LODFO predictor:** Fit a non-negative ridge regression predicting $\mathbb{E}[\Delta^{\text{test}}]$ from $\mathbb{E}[\hat{\Delta}_{\text{oof}}^{\text{val}}]$ (and 2-feature $(\mathbb{E}[\hat{\Delta}_{\text{oof}}^{\text{val}}], \mathbb{E}[\hat{p}_{\text{dis}}^{\text{val}}])$) holding out each dataset family in turn, and save the full-pool locked coefficients in `results/exp116_locked_prospective_model.json` for out-of-sample prospective evaluation on unseen `Exp 117` (`nvidia/HelpSteer3` preference).
- **Minimax safety audit:** Compare `Always-Proper`, `Always-Correlation`, and `Validation-Gated` (use proper selection when $\hat{\Delta}_{\text{oof}}^{\text{val}} > +1.0$ sp, else correlation) on every split to verify whether `Always-Proper` incurs zero statistically significant losses even in unflagged/aligned pools.
