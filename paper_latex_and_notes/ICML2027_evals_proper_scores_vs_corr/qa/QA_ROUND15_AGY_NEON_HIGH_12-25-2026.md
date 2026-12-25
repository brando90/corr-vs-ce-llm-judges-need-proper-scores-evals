# Round 15 Antigravity QA — Lane 1 (`Gemini Neon High`, ICML Reviewer 2 Confirmatory & Practitioner Audit)

**Date:** 12-25-2026  
**Overall Verdict:** `GO-AFTER-FIXES`  
**ICML Score:** `7 / 10` (Accept; rises to `8 / 10` after applying B1, B2, M1, M2, and minor polish)

## Blockers
- **B1.** Exp 124 held-out test set size doubled (`12,960` is `2 × 6,480` item–comparator rows in `primary_items.csv`; unique held-out test items = `6,480` across `12,958` total complete items). Fix across `results.md`, `04b_stress_tests.tex`, `B_overnight_appendix.tex`, `STATUS.md`, and `mega_tech_report`, plus assert in `verify_numbers.py`.
- **B2.** Three per-benchmark `Shr-Sp` `nRPS` cells in `tab:exp128` (`B_overnight_appendix.tex:593-595`) and `Exp 128/RESULTS.md:22-24` read `+5.19`, `+7.22`, `+15.58` instead of exact JSON values `+5.70`, `+6.75`, `+15.54` sp (3-benchmark mean `+9.33` sp unchanged). Fix both files and extend `verify_numbers.py` to check `part_b_within_cluster_preference.per_pool`.

## Major Issues
- **M1.** Exp 124 frozen `holm_adjust` drops `None` p-values from the 4 exact-zero ties (`m = 10` conclusive tests in the 14-cell family). Under strict `m = 14` (`p = 1.0` for ties), all `8/14` verdicts are unchanged (HS2 `p_Holm = 0.2013`, still `NOT_SUPPORTED`). Disclose transparently in `results.md` and `B_overnight_appendix.tex`.
- **M2.** Missing `refs.bib` entry for `Cameron--Miller (2015)`. Add `cameron2015practitioner` and cite via `\citet{cameron2015practitioner}` at `B_overnight_appendix.tex:531`.

## Minor Polish Items
1. Exp 127B `primary_7` range in `B_overnight_appendix.tex:556`: `+9.67` to `+10.50` -> `+9.45` to `+10.50` sp (`n=200` is `+9.45`).
2. Add `prior-exposed` to Table 1 (`01_intro.tex:57`) for 100% disclosure parity.
3. Exp 124 escalation caveats: note Humicroedit negative CIs at `alpha in {0.10, 0.30, 0.40}`, with-replacement frozen-vote draws from `H = c/sum(c)`, and `hash(comparator)` RNG note in frozen `run_exp124.py`.
4. Label `n` in `tab:exp127` as nominal budget `n` (capped at `|val|`).
5. Clarify Exp 128B `"beats Spearman on 3/3 benchmarks on every metric"` as point estimates (`0/3` CI `> 0` on pair acc / BoK regret, `2/3` CI `> 0` on cal RMSE / `nRPS`), and update `run_exp128.py:10` docstring from `4` to `3` benchmarks.
6. Update `STATUS.md` after applying fixes and re-verifying.
