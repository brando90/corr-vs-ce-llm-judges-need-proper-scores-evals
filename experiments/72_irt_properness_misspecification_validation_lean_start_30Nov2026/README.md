# Experiment 72: Is Item Response Theory (IRT) Proper or Misspecified in LLM Evaluation and LLM Judges?

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/README.md>

**As of:** 11-30-2026 · **Spend:** \$0.00 (CPU only, existing frozen datasets, Lean 4.36.0 + Mathlib `v4.36.0`) · **Protocol:** [PROTOCOL.md](PROTOCOL.md) (committed `f1d7aff` before real-data execution) · **Full Ledger:** [results.md](results.md) · **Derivation PDF:** [irt_properness_derivation_11-30-2026.pdf](derivation/irt_properness_derivation_11-30-2026.pdf)

---

## Executive Answer (Evaluating Both Sides Honestly)

1. **Where Grok is right:** Fitting IRT by maximum likelihood estimation (MLE) minimizes conditional cross-entropy over observables, which is a strictly proper scoring rule on observables (`IrtAudit.irt_mle_well_specified_unique_probs`). When well-specified (synthetic S1), 1D GRM recovers near-oracle proper risk (`nRPS = 0.1773` vs oracle `0.1662`, held-out `theta_test_pearson_r = 0.974`, train `0.953`). Even on real human rater $\times$ item matrices (Study A), 1D GRM beats `item_only` on **4/4** datasets (`+0.0131` to `+0.0568 nRPS`, all Holm `p < 0.001`), and outperforms over-parameterized 2D/3D MIRT on sparse POPQUORN items (`3–10` ratings/item) where multidimensional slopes overfit.
2. **Where Brando's graphical-model skepticism holds (Lean-checked + real data):**
   - **Scale & sign non-identifiability:** 1PL/2PL/GRM MLE never identifies latent $\theta_j$ beyond affine transformations (and sign flips in unrestricted 2PL).
   - **Rank-1 graphical-model wall (even with $a_i \in \mathbb{R}$):** Every 1D 2PL model forces all $2\times 2$ logit-difference determinants to zero (`two_pl_logit_diff_det_zero`); any matrix with nonzero $2\times 2$ logit-difference determinant incurs a uniform strictly positive KL floor `∃ ε > 0` across all parameters (`two_pl_unrestricted_uniform_kl_floor`). On dense `DICES-350` human ratings (`123` raters/item), 3D MIRT beats 1D GRM (`+0.0064 nRPS`, Holm `p < 0.001`). On Exp 46's 16-judge panel, 3D MIRT beats 1D 2PL significantly (`+0.0594 Brier`, Holm `p < 0.001`, `0.4019 -> 0.3425`); on SummEval under nested per-fold `L2`, 3D MIRT beats 1D GRM on Cross-Dim transfer (`+0.0033 nRPS`, `p = 0.009`) while Within-CV marginal `nRPS` difference (`+0.0014`, `p_holm = 0.113`) is nonsignificant.
   - **Correlation validation hides these failures:** On SummEval and Exp 46, 1D IRT achieves system-level Spearman `0.941` and `0.912` (Pearson `0.980` and `0.986`), yet matched-target transfer degrades 1D IRT sharply (`SummEval con+rel: +0.0045 nRPS, p < 0.001`; `Exp 46 shared DICES: +0.0989 Brier, p < 0.001`, `Spearman 0.853 -> 0.459`, full `ChaosNLI -> DICES` `sys_pearson = 0.343`).
   - **Local independence fails:** On SummEval, conditional on 1D $\hat{\theta}_s$, residuals across the 4 evaluation dimensions have mean pairwise correlation `+0.237 [+0.184, +0.288]`. Holding the exact same 1D GRM marginals fixed (`0.2776` independent product vs `0.3792` empirical joint rate), a genuine train-fit 4D Gaussian copula (`0.3460`) cuts joint Brier from `0.4211` to `0.4012` (`+0.0198`, `p < 0.001`; Platt recalibration reaches `0.3981`).
   - **IRT discrimination $a_j$ is an improper judge ruler:** On both `DICES-350` and `DICES-990`, IRT discrimination ranks `gpt-6-astra` `#1` ($\hat{a}_{\mathrm{tr}} = 0.563/1.262$, $\hat{a}_{\mathrm{te}} = 1.080/1.183$) while raw `nRPS Skill` is strongly negative (`-0.1100` / `-0.1033`), and ranks `claude-opus-5-5` `#5` ($\hat{a}_{\mathrm{tr}} = 0.314/0.689$, $\hat{a}_{\mathrm{te}} = 0.535/0.724$) even though it is the **only** judge with positive raw `nRPS Skill` (`+0.0662` / `+0.0828`).

---

## Reproduce from Repository Root

```bash
exp=experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026

# 1. Lean 4.36.0 + Mathlib v4.36.0 build & axioms check
(cd "$exp/lean" && lake build && lake env lean Axioms.lean)

# 2. Deterministic theorem numerics (run twice, verify byte-identical)
~/uv_envs/no-gold-ref-judge/bin/python "$exp/scripts/check_irt_theorems.py" > /tmp/r1.txt
~/uv_envs/no-gold-ref-judge/bin/python "$exp/scripts/check_irt_theorems.py" > /tmp/r2.txt
diff -u /tmp/r1.txt /tmp/r2.txt

# 3. Pytest (finite-diff gradients, theorems, refutations, bootstrap/Holm)
~/uv_envs/no-gold-ref-judge/bin/pytest -q "$exp/tests"

# 4. Synthetic S1-S4 & pre-registered real-data Studies A, B, C + Figures
~/uv_envs/no-gold-ref-judge/bin/python "$exp/scripts/synthetic_irt_study.py"
~/uv_envs/no-gold-ref-judge/bin/python "$exp/scripts/real_data_irt_study.py"
~/uv_envs/no-gold-ref-judge/bin/python "$exp/scripts/make_figures.py"
```

See [HOW_TO_READ_RESULTS.md](HOW_TO_READ_RESULTS.md) for data splits, metric definitions, subtraction order, bootstrap intervals, and optimizer settings, and [qa/MID_QA_REPORT_11-30-2026.md](qa/MID_QA_REPORT_11-30-2026.md) for the 2-stage Mid QA record.
