# Round 11 Antigravity QA Review 2 (Gemini Neon High) — ICML 2027 Area Chair & Reviewer 2 Audit

- **Target repo:** `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals`
- **Paper dir:** `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr`
- **VERDICT:** **`GO-AFTER-FIXES`**
- **Mock ICML 2027 Score:** **`7/10`** as currently written (**`8/10` — Strong Accept** once the 1 blocker and 4 majors below are resolved; all fixes are clean text/table/sanitizer edits requiring zero new compute).

---

## Executive Summary of Findings

The core science, Lean 4.36.0 formalization (0 `sorry`), preregistered boundary mapping (Exps 94, 99, 100, 112, 113A confirmed; Exp 114 refuted; Exp 117 inconclusive), Exp 109 pre-forecast freeze integrity, and 8-page ICML formatting (`Impact Statement` on p. 8, `AI Disclosure Statement` on p. 9, `302/302` automated checks passing) are strong. However, **Round 11 introduced one double-blind supplement blocker, one factual attribution regression in the tightened abstract, one rounding mismatch in Exp 118 Part C, and three statistical/denominator reporting gaps** that a strict ICML Reviewer 2 or Area Chair will catch immediately.

---

## BLOCKERS (Must Fix Before Submission / Commit)

1. **[BLOCKER] Double-blind leak in `run_exp118.py` / `exp118_results.json` packaged by `build_anonymous_supplement.py`, plus stale `icml2027_anonymous_supplement.zip`:**
   - `experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts/run_exp118.py:516` and `results/exp118_results.json` contain the literal string:
     `"Exp 109 (OW-7; frozen c1f0f88c/730a2a9a, queued on SNAP)"`
   - Round 11 added both files to `CURATED_EXPT_FILES` in `scripts/build_anonymous_supplement.py`, but `_sanitize_bytes()` only replaces `_snap_` -> `_cluster_` and `FORBIDDEN_TOKENS` only checks `_snap_`. Rebuilding the zip will leak **Stanford Network Analysis Project (`SNAP`)** and **public Git commit hashes (`c1f0f88c/730a2a9a`)** into the double-blind supplement.
   - In addition, `icml2027_anonymous_supplement.zip` on disk has not been rebuilt since Round 10 (`Dec 22 20:41`): it still holds the old Round 10 `main.tex`/`main.pdf` and has `0` Exp 118 files.
   - **Fix:** Sanitize `"queued on SNAP"` and the commit hashes (or drop the unexecuted Exp 109 placeholder entry in `_sanitize_bytes` for both `run_exp118.py` and `exp118_results.json`), add `"queued on snap"` / `"c1f0f88"` / `"730a2a9"` to `FORBIDDEN_TOKENS`, rebuild `icml2027_anonymous_supplement.zip`, and re-run `pytest tests/test_anonymous_supplement.py`.

---

## MAJORS (Strongly Recommended Before Submission)

1. **[MAJOR — Abstract Factual Attribution Regression] `main.tex` line 63 misattributes open-weight downstream/shift results to "frontier simplices" and drops the FRANK reversal caveat:**
   - Current tightened sentence (200 raw tokens / ~227 cleaned words):
     `...while frontier simplices add $+23.4\text{--}25.9$~sp of dispersion skill over sharp collapse and transfer downstream (0/40 reversals; 18/18 shift recalibration wins).`
   - **Fix:** Split the subject cleanly, e.g.: `...while frontier simplices add $+23.4\text{--}25.9$~sp of dispersion skill over sharp collapse, and open-weight stress tests transfer downstream (0/40 reversals; mixed on frontier FRANK pass-rate) and under shift (18/18 recalibration wins).`

2. **[MAJOR — Exp 118 Part A Statistical Transparency] Undisclosed budget capping at $n \in \{100,150,200\}$ and unlabeled Spearman-only columns in `tab:exp118`:**
   - At $n=200$, **8/12 pools cap** (`Exp 96` $\approx 95$, `HS2/HS3` $\approx 151$, `FRANK` $\approx 188$).
   - Label Part A's `r_Pe`, `1-split SD`, and `Regime acc.` as `(vs. Sp)` (or report Pe's `75.0--100.0%` / `0.980--0.999` alongside), and disclose capping in `tab:exp118` caption and `RESULTS.md`.

3. **[MAJOR — Exp 118 Pool Count & Part B Framing] Silent drop of Arena 140k (`Exp 114/114c`) from `12` pools and over-broad framing of non-dominant `Top-2 Proper` gains:**
   - Explicitly note Arena 140k's exclusion from the 12 Git-tracked pools (and HS2 F5/F6 overlap), and qualify that non-dominant `Top-2 Proper` gains over `Top-1 Proper` are concentrated in DynaSent (`2/4` OW CIs $>0$, `1/4` CI $<0$ on Humicroedit; `0/4` Frontier CIs $>0$).

4. **[MAJOR — Cross-Section Denominator Conflation] `sections/06_limits.tex` line 3 conflates 13-pool means with 14-pool CI counts:**
   - Tag `(0/14 CIs $<0$; 13-pool mean $+11.87$ vs.\ $+11.56$~sp)` in `06_limits.tex` and `(13-pool $r{=}0.992/0.994$; prospectively predicting...)` in `main.tex`.

---

## MINORS (Polish & Exact Fidelity)

1. Exact rounding in Exp 118 Part C: Arena 140k `delta_pe_frontier_minus_ow = -32.7738...` rounds to **`-32.77`**, not `-32.78`.
2. Update `sections/B_overnight_appendix.tex` line 1 header to `(Exps~98--118)`.
3. Clarify Part C subset & elicitation differences (`N=832` vs `480`, `4,800` vs `540`; native logprobs vs verbalized JSON).
4. Expand `HKSJ`, `LODFO`, `OOF` on first use; tighten `sections/01_intro.tex` line 22 to `(IDs 90--118 retain repository/preregistration numbering)`.

---

## Verification Checklist (Passed Items)

- **Exp 109 Pre-Forecast Freeze & Zero Paper Leakage:** **PASS** (`14/14` SHA-256 match, `0` forecasts, `0` `.tex` mentions).
- **Automated Number & ICML Compliance Checks:** **PASS** (`PDF pages=18, Impact=8, AI_Disclosure=9, Checks=302, Errors=0`).
- **Cross-Section Set Counts (`16`/`18`/`20`/`24`):** **CONSISTENT.**
