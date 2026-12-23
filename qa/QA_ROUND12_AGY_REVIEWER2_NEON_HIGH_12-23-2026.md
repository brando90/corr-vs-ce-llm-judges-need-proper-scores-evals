# Round 12 ICML Reviewer 2 Adversarial Audit (`Gemini Neon (High)`)

- **Date:** 12-23-2026
- **Reviewer:** Antigravity `research` subagent (`Gemini Neon (High)`, `Role: Round 12 ICML Reviewer 2 Adversarial Audit`, `conversationId: 321dba66-d926-4d7d-b8d4-3d722ccf87a8`)
- **Verdict:** **`GO-AFTER-FIXES`** (`0` Blocker, `4` Major, `6` Minor)

## Summary of Findings & Round 12 Resolution Status

1. **`[MAJOR]` Exp 121 misnomer ("Minority-dissent Event Brier"):** Renamed to **Coarsened Binary Event Brier** across `Exp 121 RESULTS.md`, `04b_stress_tests.tex`, `B_overnight_appendix.tex`, and `mega_tech_report`, listing the per-task binary events and reporting 7-pool medians (`+6.35/+4.06` sp) alongside means (`+29.85/+26.89` sp). **FIXED.**
2. **`[MAJOR]` Exp 120 `Scalar Mean-MSE` overclaim, $W_1$ `1/12` CI $<0$ vs $\rho_c$, and `1D IRT` label:** Qualified `Scalar Mean-MSE` (`+0.88` sp mean, `0.00` median, `0/12` CIs $>0$ or $<0$, `+0.08` Frontier; `+2.20` sp Brier) and unbolded its Table 24 row; noted `1/12` $W_1$ CI $<0$ vs $\rho_c$ (HelpSteer3); renamed `1D IRT` to **standardized logistic discrimination** (2PL-style median-split logistic slope on z-standardized judge means). **FIXED.**
3. **`[MAJOR]` Exp 109 discrimination trade-off & 50.5% logit-shift clipping:** Added held-out AUC (`-5.80/-4.76`), Spearman (`-11.65/-9.44`), `50.5%` (`176,593/350,000`) $\pm 10$ clip rate, and `unanimous` TVD (`-3.94/-2.93`) to `B_overnight_appendix.tex` and `Exp 109 RESULTS.md`. **FIXED.**
4. **`[MAJOR]` Anonymous supplement crash in `numerical_check_119.py`:** Removed unused `import numeric_check as NC` from `experiments/119_.../scripts/numerical_check_119.py` and verified standalone execution + supplement build. **FIXED.**
5. **`[MINOR]` Paired `Equal-Top2` baseline (`-14.84` sp in Exp 119B) & `"0 dilution"` wording:** Updated `04b_stress_tests.tex` and `06_limits.tex` (`near-zero (-0.20 sp) dominant dilution`). **FIXED.**
6. **`[MINOR]` Exp 118 Part C prose omitting FRANK CNN/DM:** Added FRANK CNN/DM (`+21.24/+12.15 -> +4.42/+2.77` sp) to `B_overnight_appendix.tex`. **FIXED.**
7. **`[MINOR]` Table 22 (`tab:exp109`) row 5 column alignment & missing Exp 109 secondary JSONs in supplement:** Fixed `\multicolumn` formatting in `tab:exp109` and added `secondary_ignore_grame_results.json` and `secondary_unanimous_results.json` to `build_anonymous_supplement.py`. **FIXED.**
8. **`[MINOR]` Exp 121 denominator disclosure, Part A medians, & Part B non-significant framing:** Disclosed pooled base-rate denominator, added Part A medians, unbolded Part B means, and refactored Part B to `80x5` outer cluster-bootstrap CIs (also addressing Carbon High's `[BLOCKER]-1`). **FIXED.**
9. **`[MINOR]` Exp 101h repeated-corpus qualifier & script docstring:** Noted OW-7 + Frontier pairing collapsed by 17-family clustering (`+12.78/+8.66` sp) and `dedup_20`, and cleaned `run_exp101_25set_sensitivity.py` docstring. **FIXED.**
10. **`[MINOR]` TeX / consistency polish:** Added `119A` to `02_theory.tex:12`, wrapped `$K{=}7$` in `\texorpdfstring`, cross-referenced HS2 F5/F6 overlap in `tab:exp119`/`tab:exp120`, and synchronized `verify_numbers.py` check count in `main.tex`. **FIXED.**

## Verified Clean
- Zero test-set leakage across Exps 109, 118, 119B, 120, 121 (`assert not (set(poolg) & set(testg))` / cluster-disjoint splits).
- Zero double-blind anonymization leaks across `.tex`, `.bib`, `main.pdf`, and staged anonymous supplement files.
- 163/163 Round 12 numbers verified exact against JSONs; main body `<= 8p`, `Impact Statement` and `AI Disclosure Statement` on page 9 with zero spill, `OVERFULL=0`, `UNDEF=0`.
