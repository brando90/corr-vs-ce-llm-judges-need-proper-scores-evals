# Round 12 Sanmi Koyejo Theory, Psychometrics & Decision-Theoretic Audit (`Gemini Carbon (High)`)

- **Date:** 12-23-2026
- **Reviewer:** Antigravity `research` subagent (`Gemini Carbon (High)`, `Role: Round 12 Sanmi Koyejo Theory & Decision Audit`, `conversationId: 5c37b0fb-e692-4687-bfd8-18c3ebcc9244`)
- **Verdict:** **`GO-AFTER-FIXES`** (`1` Blocker, `3` Major, `4` Minor)

## Summary of Findings & Round 12 Resolution Status

1. **`[BLOCKER]-1` Exp 121 Part B single-draw realization percentiles on fixed arrays & dead FRANK loop:** Refactored `_eval_ood_pair` in `experiments/121_.../scripts/run_exp121.py` to `80` outer cluster-bootstrap replicates (resampling source and target clusters independently with replacement) $\times$ `5` inner validation draws (`n_use = min(n_budget, len(u_src_pool))`), removed the dead FRANK transfer loop, aligned `PROTOCOL.md`, re-ran `run_exp121.py`, and updated `RESULTS.md`, `B_overnight_appendix.tex`, `04b_stress_tests.tex`, and `verify_numbers.py`. Confirmed `6/6` positive vs Spearman, `5/6` vs Pearson, and `0/6` true 95% outer-bootstrap CIs $<0$. **FIXED.**
2. **`[MAJOR]-1` Section 2.2 (`02_theory.tex:51`) and Table 6 (`tab:lean`, `A_appendix.tex:38`) hypotheses & $D_{\text{CDF}}$ definition:** Stated explicit Lean hypotheses of `multi_judge_regret_bound` ($\sum_{j=1}^m p_w(j)\le 1$, $p_w(j)\le e^{-2N\Delta_j^2/w^2}$), defined $D_{\text{CDF}}(q_1,q_2)=\frac{1}{K-1}\sum_{k=1}^{K-1}(F_k(q_1)-F_k(q_2))^2$, matched per-item expectation notation on both sides of the ambiguity identity, added `stacking_regret_witness`, and stated the exact dominance non-dilution inequality in `tab:lean`. **FIXED.**
3. **`[MAJOR]-2` Exp 120 `"1D IRT"` misnomer:** Renamed to **standardized logistic discrimination** (2PL-style median-split logistic slope on z-standardized judge means with $\lambda=0.05$) across `main.tex`, `01_intro.tex`, `04b_stress_tests.tex`, `B_overnight_appendix.tex`, `Exp 120 RESULTS.md`, and `mega_tech_report`. **FIXED.**
4. **`[MAJOR]-3` Exp 121 Part A `"Minority-dissent Event Brier"` misnomer:** Renamed to **Coarsened Binary Event Brier**, listed the binary class subsets $E$, and reported 7-pool medians (`+6.35/+4.06` sp) alongside means (`+29.85/+26.89` sp). **FIXED.**
5. **`[MINOR]-1` $W_1$ `1/12` CI $<0$ vs $\rho_c$ & $1/(K-1)$ normalization:** Qualified $W_1$ prose and added $W_1(q,h)=\frac{1}{K-1}\sum_{k<K}|F_k(q)-F_k(h)|$ to `tab:exp120`. **FIXED.**
6. **`[MINOR]-2` Overall base-rate denominator in `tab:exp121`:** Disclosed in `tab:exp121` caption. **FIXED.**
7. **`[MINOR]-3` Paired HelpSteer2 F5/F6 overlap & `"0 dilution"` wording:** Noted HS2 F5/F6 overlap in `tab:exp119`/`tab:exp120` and updated `06_limits.tex` to `near-zero (-0.20 sp) dominant dilution`. **FIXED.**
8. **`[MINOR]-4` Stale Lean list in `02_theory.tex:12`:** Added `119A` to `02_theory.tex:12`. **FIXED.**

## Verified Clean
- All 7/7 Lean 4.36.0 declarations in `StackingRegret119.lean` compile with `0 sorry` and core axioms `[Classical.choice, Quot.sound, propext]` only; `26,000` numerical checks pass with `0` violations.
- `Exp 119B`, `Exp 120`, and `Exp 121` Part A have zero test-set leakage, `0` single-rater items across all 7 Part A pools, exact `lins_concordance` / `argmax_ece` / `brier_vec` / `mean_mse` / `w1_vec` / QP simplex stacking implementations, and exact number parity with Tables 23–25.
