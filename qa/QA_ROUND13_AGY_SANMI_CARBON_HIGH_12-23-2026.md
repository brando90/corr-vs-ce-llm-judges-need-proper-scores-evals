# Round 13 Sanmi Koyejo Theory, Psychometrics & Selective-Risk Audit (`Gemini Carbon (High)`)

- **Date:** 12-23-2026
- **Reviewer:** Antigravity `research` subagent (`Gemini Carbon (High)`, `Role: Round 13 Sanmi Koyejo Theory, Psychometrics & Selective-Risk Audit`, `conversationId: 75dc5879-1c52-4d9c-a67f-f96a7bfb8367`)
- **Verdict:** **`GO-AFTER-FIXES`** (`0` Blocker, `4` Major, `5` Minor)

## Summary of Findings & Round 13 Resolution Status

1. **`[MAJOR-1]` Psychometric description of `ordinal_grm_discrimination`:** Renamed from unqualified `"Ordinal GRM"` / `"Samejima GRM"` to **pooled cumulative binary-logit discrimination (GRM-style)** across `main.tex:63`, `01_intro.tex:56`, `04b_stress_tests.tex:48`, `B_overnight_appendix.tex:425,427,431,439`, and `mega_tech_report` (noting Carbon High's read-only verification that its top-1 judge pick matches true ordered-threshold proportional-odds category-likelihood MLE on `164/180` = `91.1%` of draws). **FIXED.**
2. **`[MAJOR-2]` Abstract shrinkage-stacking range (`+3.88--3.98` -> `+2.91--3.89` sp):** Corrected `main.tex:63`. **FIXED.**
3. **`[MAJOR-3]` `tab:exp123` Part A `CI<0` header mismatch:** Added separate Part A and Part B sub-headers in `tab:exp123` and clarified Part A single-valued columns. **FIXED.**
4. **`[MAJOR-4]` Explicit `hpair` hypothesis & `SimplexArgmin122.lean` source in `tab:lean` & `02_theory.tex:51`:** Added `experiments/122_*/lean/SimplexArgmin122.lean` to `A_appendix.tex:17`, explicitly listed `given m>=1, N,w>0, Delta_j>=0 (Delta_0=0), pairTail_j<=exp(-2N Delta_j^2/w^2)` in `A_appendix.tex:39`, and added `(under pairwise tails <= exp(-2N Delta_j^2/w^2))` in `02_theory.tex:51`. **FIXED.**
5. **`[MINOR-1..5]` Plug-in $\hat H_i$ vs oracle $p^*_i$ wording, operational definitions ($\kappa_w$ rounding, $\lfloor(K-1)/2\rfloor$ midpoint, 6-point grid AURC, `reg_ce_1e2` `-0.69` sp Brier contrast), stale `121` headers, and 1-indexed $\sum_{k=1}^{K-1}$:** All applied cleanly across `01_intro.tex`, `02_theory.tex`, `04b_stress_tests.tex`, and `B_overnight_appendix.tex`. **FIXED.**

## Verified Clean
- All `14/14` Lean 4.36.0 declarations across `StackingRegret119.lean` and `SimplexArgmin122.lean` pass `lean_check.py` (`0 sorry`, core axioms only, non-vacuous witnesses); `25,000` numerical checks pass with `0` violations.
- Zero test leakage across `Exps 122–123`, exact $\kappa_w$ / Krippendorff $\alpha$ / `Simplex-J-Shrink` / `corrupt_votes` / `selective_portfolio_risks` math, and exact 2-decimal parity with Tables 22–23.
