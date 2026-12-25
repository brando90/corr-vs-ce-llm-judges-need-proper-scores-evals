# Round 16B Antigravity QA Report — Lane 2 (`Gemini Carbon High`, Sanmi Koyejo Theory & Exp 129 QA)

- **Date:** `2026-12-25`
- **Reviewer Model:** `Gemini Carbon (High)` (subagent `2f43bd1f-a1d2-4db7-97fa-f0883cedb1f3`)
- **Initial Verdict:** **`GO-AFTER-FIXES`** (`1` Blocker, `2` Majors, `4` Minors)
- **Post-Fix Status:** **ALL `1` Blocker, `2` Majors, and `4` Minors RESOLVED & RE-VERIFIED**

## Disposition of Findings

### Blocker (1/1 Resolved)
- **[B1] Law-of-Total-Variance double-counting in `Exp 129B`:** `np.var(arr, ddof=1)` is total single-split variance $\widehat{\mathrm{Var}}(\hat{\Delta}_r)$, which already contains within-split `CR1` variance; adding `mean_var_cr1` in the denominator double-counted within-split noise (`86.0%` vs. `81.0%`).
  - **Fix:** Refactored `run_exp129.py` to report `var_total_single_split` / `sd_total_single_split` (`SD_tot`, mean `10.86` sp), `var_between_uncaptured = max(0.0, var_total_single_split - mean_var_cr1)`, and `between_share_of_total = var_between_uncaptured / var_total_single_split` (mean **`81.0%`**, median **`83.6%`**, range `34.6%–99.2%`, vs. mean `RMS SE_CR1 = 2.61` sp); re-ran `run_exp129.py` + updated `test_exp129_guards.py` (`3/3` passing), `RESULTS.md`, `04b_stress_tests.tex`, `A_appendix.tex`, `B_overnight_appendix.tex`, `mega_tech_report`, `STATUS.md`, and `verify_numbers.py`.

### Majors (2/2 Resolved)
- **[M1] `Exp 64` provenance (`NOT_TESTED_AS_REGISTERED`, arXiv-only Strata A+B query over 2025–2026 hitting June–November 2026 preprints):** FIXED in `sections/01_intro.tex:3` and `sections/A_appendix.tex:17,34` (`registered search, descriptive`; `export.arxiv.org`; explicitly discloses `NOT_TESTED_AS_REGISTERED` due to exam-difficulty and single-model agent-evaluator inclusions).
- **[M2] `Exp 64` census data missing from anonymous supplement:** FIXED by adding `experiments/64_*/results/{audit_summary.json,systematic_census.csv,screening_log.csv}` to `CURATED_EXPT_FILES` in `scripts/build_anonymous_supplement.py` (excluding internal `PROTOCOL.md`/`QA_MEGA_*`; `0` leaks).

### Minors (4/4 Resolved)
- **[m1]** Defined $\bar q_w$, $D_{\text{CDF}}$, and $U_{\text{RPS}}(q) := \E_{Y\sim q}[\nRPS(q,Y)]$ inline in `sections/02_theory.tex:51` and expanded `empirical-risk-minimization (ERM)`.
- **[m2]** Clarified `(CI<0)` counts in `tab:exp129` Part A caption/header (`sections/B_overnight_appendix.tex`).
- **[m3]** Noted non-monotone `primary_7` `Pr+2p - Sp+2p` trajectory (`+1.69..+1.98..+1.67` sp; residual $K\ge 3$ dispersion blindness) in `experiments/129_*/RESULTS.md`.
- **[m4]** Cleared `/tmp/round16_*` scratch space (`12 GiB` free verified via `df -h`) prior to rebuilding artifacts.
