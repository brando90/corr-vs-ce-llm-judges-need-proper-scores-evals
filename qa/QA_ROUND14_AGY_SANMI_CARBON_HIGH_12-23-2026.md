# Round 14 Sanmi Koyejo Theory, MLE & Cascade Audit (`Gemini Carbon High`)

- **Date:** 12-23-2026
- **Reviewer:** Antigravity Research Subagent (`Gemini Carbon (High)`)
- **VERDICT:** `GO-AFTER-FIXES` (`0` Blockers; all `21/21` Lean 4.36.0 decls, `25,000/25,000` numeric checks, `1,245/1,245` GRM BFGS fits, and Bessel/cascade math verified exact)

## Blockers
- **None.**

## Major Findings (All Fixed)
1. **Missing `6/8` positive-gap denominator in Abstract cascade headline & missing `vs. Spearman` label in Exp 126A prose and `tab:exp126`:** Added `vs. Sp` to `main.tex:63`, `04b_stress_tests.tex:48`, and `B_overnight_appendix.tex` (with `vs. Pearson` disclosed in appendix) and `on 6/8 pos.-gap pools` to `main.tex:63` and `04b_stress_tests.tex:48`.
2. **Lean status omission (`125A`), undisclosed general-$R$ binomial-moment hypotheses, and mid-row `(K+1)` vs `K` indexing switch in `02_theory.tex` & `A_appendix.tex` (`tab:lean`):** Added `125A` to `02_theory.tex:12`, added explicit general-$R$ binomial CDF 1st/2nd moment hypotheses (`unconditional on (Fin (K+1))^2 for R=2`) to `02_theory.tex:51` and `tab:lean`, added `(K+1)` vs `K` indexing reconciliation note to `tab:lean` caption, and changed `$K{=}3$ witness` to `3-class (\texttt{Fin\,3}) witness` in `tab:lean` rows 37 & 40.

## Minor Findings (All Fixed)
1. **Rounding slip (`+19.75` vs `+19.74`) in `tab:exp126`:** Fixed and added subgroup assertions to `verify_numbers.py`.
2. **`Exp 125B` precision:** Clarified $L_2$-penalized ($\lambda=0.05$) ordered-threshold GRM / proportional-odds MLE, 1D SVD linear factor-loading proxy (IRT-style consensus), and added `(CI<0)` counts to the `100*W_1` column in `tab:exp125` (`+0.97 (1)` on `median_kappa_lin`).
3. **`Exp 125C` unclipped Bessel U-statistic note:** Added parenthetical note in `B_overnight_appendix.tex` that $\widehat{U}_{\text{Bessel}}(\hat H_i)$ is kept unclipped to preserve exact unbiasedness over label-independent escalation sets.
4. **`CodeSpec All-11` sample-size alignment:** Filtered `load_codespec_pool()` to clean `N=159` (`non_placeholder == 1` & `valid_mask.all(axis=1)`) matching Exp 111 and documented exact `N=159` provenance in `B_overnight_appendix.tex`.
