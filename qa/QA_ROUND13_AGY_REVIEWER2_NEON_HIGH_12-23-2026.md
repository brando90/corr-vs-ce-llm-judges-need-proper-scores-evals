# Round 13 ICML Reviewer 2 Bulletproof Audit (`Gemini Neon (High)`)

- **Date:** 12-23-2026
- **Reviewer:** Antigravity `research` subagent (`Gemini Neon (High)`, `Role: Round 13 ICML Reviewer 2 Bulletproof Audit`, `conversationId: 4de1b770-ff73-4ff7-87ce-b1d66de1865b`)
- **Verdict:** **`GO-AFTER-FIXES`** (`0` Blocker, `5` Major, `4` Minor)

## Summary of Findings & Round 13 Resolution Status

1. **`[MAJOR]` Overfull hboxes (`+53.35pt`, `+31.98pt`) on page 3 from `{=}`/`{-}` braces in `02_theory.tex:51`:** Removed unbreakable braces around `=`/`-` in `02_theory.tex:51` and verified `OVERFULL=0` in `main.log`. **FIXED.**
2. **`[MAJOR]` `tab:exp123` Part A vs Part B header mismatch:** Split Part A and Part B with separate sub-headers (`Pos Sp (CI<0: Sp/Pe/Shr)` for Part A and `Pos (CI>0/<0)` for Part B) and clarified Part A single-valued columns report `Top-1 Pr vs. Sp`. **FIXED.**
3. **`[MAJOR]` Abstract shrinkage-stacking range (`+3.88--3.98` vs `+2.91--3.89` sp):** Corrected `main.tex:63` to `$+2.91\text{--}3.89$~sp, 0/12 CI$<0$ across $n{\in}[15,200]$`. **FIXED.**
4. **`[MAJOR]` Stale 117-file supplement zip in paper folder & outdated `_readme_bytes()` in `build_anonymous_supplement.py`:** Updated `_readme_bytes()` to list `experiments/exp122/` and `Exps 101--123`, rebuilt fresh 146-file `0`-leak supplement, and deleted the stale 117-file zip from the paper folder. **FIXED.**
5. **`[MAJOR]` Outdated experiment ranges (`121` -> `123`) & missing `122A`/`SimplexArgmin122.lean` citations:** Updated `01_intro.tex:18,19,22`, `04b_stress_tests.tex:39`, `A_appendix.tex:17`, and `B_overnight_appendix.tex:1`. **FIXED.**
6. **`[MINOR]` Psychometric/AURC/midpoint precision, 1-indexed $U_{\text{RPS}}$, and expanded `verify_numbers.py` checks:** Refined prose in `B_overnight_appendix.tex:427` (pooled cumulative binary-logit GRM-style proxy, 6-point grid AURC, $\lfloor(K-1)/2\rfloor$ midpoint, 1-indexed $\sum_{k=1}^{K-1}$), expanded `verify_numbers.py` assertions for Exps 122–123, and synchronized the check count in `main.tex:78`. **FIXED.**

## Verified Clean
- `Exp 119A` (`7/7` decls, non-zero witness, `0 sorry`, core axioms only) and `Exp 122A` (`7/7` decls, `25,000` standalone numerical checks, `0` violations).
- Strict cluster-disjoint splits, zero test leakage, invariant clean-test denominator across $\eta$, `0` anonymization leaks across `.tex`, `.bib`, `main.pdf`, and all `146` staged supplement files.
