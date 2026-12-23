# Round 11 Antigravity QA Reviewer 1 Report (Gemini Carbon High)

**Manuscript:** *Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools* (International Conference on Machine Learning (ICML) 2027 anonymous submission, `~/corr-vs-ce-llm-judges-need-proper-scores-evals/paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/`)

- **`VERDICT`:** **`GO`** (on current disk state with `304/304` automated checks passing and `0` anonymization leaks across `119` archived supplement files)
- **`BLOCKERS`:** **None (`0`)** *(Independently caught the `"queued on SNAP"` / `c1f0f88c/730a2a9a` string in `run_exp118.py` and `exp118_results.json` and the `-32.77` vs. `-32.78` Arena Pearson $\Delta$ rounding; re-verified after the concurrent patch landed on disk that both are resolved and `304/304` checks + `0` adversarial supplement leaks pass.)*
- **`MAJORS`:** **None (`0`)**

---

## `MINORS` (Non-blocking optional polish)

1. **`[p 4/10]` Appendix B section-title range (`sections/B_overnight_appendix.tex:1`):** Verified updated to `(Exps~98--118)`.
2. **`[p 3/10]` Pool-count vs. judge-count shorthand `Frontier-4` in Table 21 (`\label{tab:exp118}`):** Disambiguate column headers as `Frontier (4p)` / `OW (4p)` / `Dom. (4p)`.
3. **`[p 3/10]` `/tmp` invariance in `load_all_local_pools_with_117()` (`run_exp118.py:34`):** Filter `if not p["name"].startswith("exp114")` so `n_pools == 12` deterministically regardless of `/tmp` state; add `" on snap"` to `FORBIDDEN_TOKENS` in `build_anonymous_supplement.py`.
4. **`[p 2/10]` 3-decimal intermediate CSV lookup in Experiment 118 Part C (`run_exp118.py:444,450`):** Rounds identically to 2 decimal places (`+34.67`, `+32.82`, $\Delta = -34.52, -32.77$ sp); no reported table value affected.

---

## `VERIFIED CHECKS` Summary

1. **Experiment 109 Pre-Forecast Freeze Integrity:** `PASS` (`REG_COMMIT = c1f0f88cae8f9af0cd78fec073333c84f87c6a08`, `POINTER_COMMIT = 730a2a9a434bdd6a13d0f751838eecac9efbf006`, `14/14` SHA-256 matches, `7/7` `token_stats.json` pass, `3.420` GPU-h reconciled prior ledger leaving `2.580 >= 1.500` GPU-h cap, `0` forecasts, `0` `.tex` mentions).
2. **Experiment 118 Code, Math, Anti-Leakage & Table Audit:** `PASS` (`3/3` pytest pass, strictly cluster-disjoint outer splits & inner 5-fold CV, algebraic additivity to 15 decimal digits, 100% cross-check of all reported numbers against `exp118_results.json`).
3. **ICML 2027 Paper & Supplement Audit:** `PASS` (`~226`-word abstract, `PDF pages=18, Impact=9, AI_Disclosure=9, Checks=304, Errors=0`, `0` overfull boxes, `0` undefined refs, `119` supplement files scanned against `FORBIDDEN_TOKENS` + expanded adversarial regex suite with `0` leaks).
