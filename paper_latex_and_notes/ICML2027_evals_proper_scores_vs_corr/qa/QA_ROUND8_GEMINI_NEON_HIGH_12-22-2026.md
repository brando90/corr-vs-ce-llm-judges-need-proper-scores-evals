# Round 8b Cross-Family QA Audit (`Google Gemini Neon High`, 12-22-2026)

- **Verdict:** `GO-AFTER-FIXES` (1 wording blocker in Abstract, 6 minor precision / Reviewer-2 hardening items; `0` anonymization leaks across `main.pdf`, `.tex`/`.bib`, and all `98` files in `icml2027_anonymous_supplement.zip`; `260/260` `verify_numbers.py` checks pass; `6/6` Lean 4.36.0 `OrdinalShape115.lean` declarations pass with `0 sorry` and core axioms only).
- **Verified Findings (all fixed below):**
  1. **[BLOCKER]** `main.tex` line 63: "fifth preregistered frontier study" -> "fifth preregistered model-output study (third multi-frontier)".
  2. **[MINOR]** `sections/B_overnight_appendix.tex` line 1: update heading from `(Exps~98--113)` to `(Exps~98--115)`.
  3. **[MINOR]** `sections/04b_stress_tests.tex` line 47: "near-zero CV5 optimism (<= 0.22 sp)" -> "near-zero in-sample vs. CV5 gap ($[-0.28, +0.22]$~sp)".
  4. **[MINOR]** `main.tex` & `sections/06_limits.tex`: qualify `+24.9--25.9` sp dispersion skill as "over sharp mean-matched collapse" and note `Full-MaxEnt` contrast (`+1.17` Arena vs `-2.93` HS2) in Appendix C.9.
  5. **[MINOR]** Appendix C.9: explicitly note `all_23` includes both OW & frontier pools on HS2/Arena while remaining significant when clustered across 16 families (`+13.33/+9.07` sp, `p = 0.0106/0.0330`), and report `dedup_19` excl. Humicroedit (`p = 0.0037/0.0037`).
  6. **[MINOR]** Appendix C.9: disclose the 6 preregistered candidates and exclusion of `claude-opus-5-5` (`359/540 = 66.5%`, context limit) and `claude-sonnet-5-5` (`0/540`, quota limit) prior to scoring.
  7. **[MINOR]** `sections/01_intro.tex` Contribution 1: add `115A` to Lean 4 citation; fix `Exp 114 RESULTS.md` Spearman TVD `-0.09`; clarify `Exp 115 RESULTS.md` `Full-Adj` exact `0.0` vs `MaxEnt` tie-break `4.10e-6` and `Arena F4`; replace `hash(ds["name"])` with deterministic `zlib.crc32` in `run_exp115_synthesis.py`; mention `exp114/` and `exp115/` in `README_ANONYMOUS_SUPPLEMENT.md`.
