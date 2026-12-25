# Round 16B Antigravity QA Report — Lane 1 (`Gemini Neon High`, ICML 2027 SAC & Readability QA)

- **Date:** `2026-12-25`
- **Reviewer Model:** `Gemini Neon (High)` (subagent `72175b4c-61bb-4c96-ba69-47ba2d6812f1`)
- **Initial Verdict:** **`GO-AFTER-FIXES`** (`0` Blockers, `3` Majors, `5` Minors)
- **Post-Fix Status:** **ALL `3` Majors and ALL `5` Minors RESOLVED & RE-VERIFIED**

## Disposition of Findings

### Major (3/3 Resolved)
1. **`tab:exp114` (Table 20) caption 6-digit precision (`0.998507...` vs. `0.9984707...` in `exp114_results.json`):** FIXED in `sections/B_overnight_appendix.tex` (`0.998471\ldots`) and guarded via a new exact 6-decimal check in `scripts/verify_numbers.py`.
2. **Appendix float pile-up (`tab:lean` `[h]` held back Tables 5–36 onto pp. 22–30):** FIXED by changing `tab:lean` to `[p]` and `A_appendix.tex` tables to `[htp]`, restoring inline appendix table placement.
3. **`Exp 64` missing from `tab:status` + unexpanded main-body acronyms/shorthand (`ERM`, `sp`, `CR1`, `SUPP`, `CVaR`, `MSE`, `CE`, `AUC`, `HS2`, `HS3-Pref`, `MAE`, `pp`, `OOF`, `13p`, `AURC`, `IRT`, `GRM`, `ECE_10`, `OOD`):** FIXED by adding `Exp 64` row at the top of `tab:status` in `sections/A_appendix.tex` and expanding/clarifying all listed shorthand across `sections/01_intro.tex`, `sections/02_theory.tex`, `sections/04b_stress_tests.tex`, and `sections/06_limits.tex`.

### Minor (5/5 Resolved)
1. UK spelling `grey` in `sections/04b_stress_tests.tex:49` -> `gray`.
2. `tab:meta16` `\fontsize{7.5}{9}` (8 Computer Modern font-substitution warnings) -> `\fontsize{7}{8.5}` (`0` font warnings).
3. `tab:exp129` Part B header `SD_bet / RMS_CR1` clarified as `SD_bet / RMS_CR1 (Sp)` and `Exp 124 (Pct.)` unified to 1 decimal across all 7 corpora.
4. `Prop.~\ref` -> `\Cref` (`02_theory.tex`), `\texorpdfstring` added for `$\kappa$` and `$L_2$` in `B_overnight_appendix.tex` subsection titles.
5. Internal `% CS197 move ...` comments stripped from `main.tex`.

## Updated ICML 2027 Readiness Assessment (from SAC Reviewer)
- **Estimated ICML 1–5 Score:** Pre-overhaul `~2.5 / 5` -> Post-overhaul **`~3.7–3.9 / 5`** (Solid Accept).
- **Acceptance Probability:** `~25–35%` -> **`~70–80%`**.
- **Spotlight Odds:** `<5%` -> **`~20–30%`**.
- **Oral Odds:** `<1%` -> **`~5–10%`**.
- **Best Paper / Award Odds:** `~0%` -> **`<2–3%`**.
