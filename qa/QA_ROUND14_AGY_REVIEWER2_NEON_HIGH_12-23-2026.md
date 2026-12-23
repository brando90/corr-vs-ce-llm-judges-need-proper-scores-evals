# Round 14 ICML 2027 Reviewer 2 Final Bulletproof Audit (`Gemini Neon High`)

- **Date:** 12-23-2026
- **Reviewer:** Antigravity Research Subagent (`Gemini Neon (High)`)
- **VERDICT:** `GO-AFTER-FIXES` (ICML Score Estimate: `8 / 10` after fixes)

## Blockers (All Fixed in Round 14 Post-QA Pass)
1. **ICML 8-page main-body limit violated (~50-line spill onto Page 9):** `main.aux` had `\newlabel{sec:limits}{{6}{9}}` (final 10 lines of Section 5 + all of Section 6 in Page 9 left column; `Impact Statement` started top of Page 9 right column).
2. **False-negative page-9 spill check in `verify_numbers.py`:** `pdftotext` without `-layout` emitted right-column `Impact Statement` before left-column Section 6, masking the spill. Fixed by checking `main.aux` (`\newlabel{sec:limits}{{6}{8}}` and every non-appendix section `<= 8`) plus `pdftotext -layout` / column-1 check.

## Major Findings (All Fixed)
1. **Exp 126 `load_codespec_pool()` silently included 15 placeholder rows + 1 invalid-mask row (`N=175` vs Exp 111 `N=159`):** Filtered `load_codespec_pool()` to `non_placeholder == 1` and `valid_mask.all(axis=1)` (`N=159`), regenerated `exp126_cohort_ids.json` and `exp126_results.json`, updated guard test and paper/mega-report tables.
2. **`mega_tech_report` omitted Exps 125–126 (15 fragments instead of 16) + typo `124A`:** Fixed `124A -> 125A`, registered fragment 16 in `mega_results.tex`, rebuilt `mega_tech_report.pdf` (`selected_fragments: 16`).
3. **Exp 126A comparator (`vs. Spearman`) omitted & non-significant CodeSpec bolding:** Added `vs. Spearman` (plus `vs. Pearson` in appendix) and aligned bolding strictly with `lo > 0`.
4. **Rounding error in `tab:exp126` Part B (`+19.75` vs exact `+19.74`):** Fixed and added subgroup checks in `verify_numbers.py`.

## Minor Findings (All Fixed)
1. Added `125A` to `sections/02_theory.tex:12`.
2. Reduced `tab:lean` font to `\footnotesize` in `sections/A_appendix.tex` to eliminate the `17.3pt` float-too-large warning.
3. Updated `_readme_bytes` in `build_anonymous_supplement.py` to list `exp125` and `Exps 90--126` and refreshed build receipt.
4. Added `on 6/8 pos.-gap pools` qualifier to `main.tex:63` and `04b_stress_tests.tex:48`.
5. Aligned bolding in `experiments/126_.../RESULTS.md` strictly with `lo > 0`.
