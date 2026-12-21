**Verdict: GO-AFTER-FIXES.** There are no blocking bugs. Two minor numeric or wording mismatches and one reproducibility defect should be fixed first. I modified no repository files; `git status` is clean.

## Verified Fixes
- **Leak-free splits (102, 104, 105, 106B, 106C, 107):** every `worker` splits unique original items first (`perm[:N_VAL]` vs `perm[N_VAL:]`). Bootstrap weights are applied afterward with `np.repeat`, and each split has `assert len(np.intersect1d(vi, ti)) == 0`. The `len<3` fallback reuses the unweighted side, so disjointness holds. The seven committed JSON/CSV files all changed in 87b9add.
- **`verify_numbers.py`:** I ran it and got `PDF pages=13, Impact=8, AI_Disclosure=8, Checks=73, Errors=0`. I also checked the JSON/CSV values independently.
- **Exp 101:**
  - Spearman DL +10.87 [6.54, 15.19], HKSJ [1.84, 19.89], p=0.0215, prediction interval [−7.55, 29.29].
  - Pearson DL +7.06, HKSJ [−0.40, 14.52], p=0.0619, prediction interval [−5.04, 19.16].
  - `n_ci_below_0` is 0 for both metrics, so "0/16 CIs < 0" holds.
  - Dropping Humicroedit gives p=0.0036/0.0060, and the 12-family analysis gives +13.82, p=0.0334 / p=0.0890. All match the paper.
- **Exp 103:** the CSV has raw −43.70 [−69.59, −30.97] and recalibrated −9.59 [−26.47, +1.04] for `sbic:low→high`. The paper reports both, states the −9.59 interval includes zero, and says no recalibrated Spearman CI excludes zero across all 18 shifts.
- **Exp 108:**
  - `averaged_regret_le` builds, and `#print axioms` lists only `[propext, Classical.choice, Quot.sound]`.
  - The log has no `sorryAx`, and `grep` finds no `sorry`, `admit` or custom `axiom` in the Lean source.
  - Hypotheses ($0\le f\le f_{\max}$, $p_w\le e^{-2Nx^2/w^2}$, integrability) are stated in the Theory and Appendix B text.
  - Limitations says "Lean 4 verified" without repeating the hypotheses.
- **ICML compliance:**
  - Main body ends on page 8, with the Impact Statement and AI Disclosure on page 8 before the references.
  - The PDF text has none of Brando, Miranda, Stanford, brando90, Sanmi, Koyejo, 2606.19544, YawwpIWqTi or Seoul.
  - PDF metadata author is "Anonymous Authors".
  - Figure 1 renders unclipped in full on page 6.

## Remaining Issues
**Blocking:** none.

**Minor, fix before submission:**
1. **Exp 102 count is off by one.** `04b_stress_tests.tex:35` says "11/40 small non-significant negative point estimates". `downstream_exp94.csv` has 12/40, all on DynaSent R1/R2 and all with p_Holm ≥ 0.05. The 18/40 Holm wins and 0/40 reversals are correct.
2. **Exp 107 "4/5 CIs >0" is loose.** In the verbalized regime, vs Spearman, `chaosnli_mnli` has lo = 0.0 exactly, so only 3/5 are strictly above zero. Vs Pearson it is 4/5.
3. **"Grow larger in verbalized JSON" is not uniform.** `chaosnli_alphanli` falls from +9.74 to +8.16. Say "grow on 4/5 sets" or soften the abstract's "strengthens".
4. **`hash(str)` seeding is not reproducible.** Scripts 102 (`:108`), 104 (`:140`), 105 (`:132`) and 106B (`:121`) use salted `hash(s)`; I confirmed `hash('humicroedit')%997` gave 851 and then 13 on two runs. A rerun will not match the committed JSON bit-for-bit. 106C and 107 already use `stable_offset`; switch the other four to it, or set `PYTHONHASHSEED`.
5. **`verify_numbers.py` is weak.** It matches 2-decimal strings as substrings, so "9.59" could match anywhere. It only spot-checks Exps 102/104/107, and it excludes `03_methods.tex`, `05_related.tex` and `generated/*.tex`. It missed item 1 above.
6. **Venue text:** the `icml2027.sty` "44th, Rio de Janeiro" text is correct but only renders in camera-ready mode. The submission PDF shows "Under review by ICML", which is correct for submission.
7. **Figure 1:** the fonts are very small.

## Final Assessment for ICML 2027 Submission
The leak-free reruns are correctly implemented, and the committed results match the paper on the numbers I checked. Those include the Exp 101, 103 and 108 headline claims. The paper is honest about the Pearson HKSJ result being non-significant (p=0.0619), the prediction intervals spanning zero, the raw −43.70 reversal and the recalibrated gap whose interval includes zero. The formatting is compliant and anonymous. The main residual risk is credibility: a reviewer rerunning the scripts will get different digits because of the `hash()` seeding, and the Exp 102 and 107 count/wording slips are easy to catch. Fix items 1–4, rebuild, rerun `verify_numbers.py`, and it is a GO.

**TLDR-end:** [corrce_push: Round 2 audit of 87b9add] GO-AFTER-FIXES: no blocking bugs. Splits are verifiably item-disjoint and Exps 101/103/108 are reported honestly. Fix the Exp 102 count (12/40, not 11/40), the Exp 107 CI/"strengthens" wording, and the `hash()` seeding in 4 scripts.
