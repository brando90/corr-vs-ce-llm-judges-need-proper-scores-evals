# Experiment 94 AMENDMENT_02: fixes from the plan QA (Cursor CLI and Gemini via agy, both GO-AFTER-FIXES), before any forecast was scored | 12-13-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/AMENDMENT_02.md>

Filed before `run_exp94.py` was run on real labels. Raw reviews: `qa/plan_review_cursor_12-13-2026.txt`, `qa/plan_review_gemini_carbon_12-13-2026.txt`.

| # | issue | Cursor | Gemini | adopted |
|---|---|---|---|---|
| 1 | DynaSent R1 and R2 are one family, so 3 of 4 sets could be 2 of 3 families | must-fix (at least 2 families) | must-fix (all 3 families) | **CONFIRMED vs a comparator now needs at least 3 of 4 sets Holm-significant for proper selection *and* all 3 families (Humicroedit, SBIC, DynaSent) among them, and no set significant the other way.** The stricter of the two. |
| 2 | Resume counts a replicate as done after any split | must-fix | must-fix | a replicate counts only with all its splits; incomplete ones are dropped and rerun |
| 3 | Split noise inflates replicate intervals, so the +1-point REFUTED gate may be unreachable | — | must-fix (at least 50 splits) | **50 splits per replicate** (was 10) |
| 4 | Asymmetric overall verdict | — | must-fix | symmetric labels: CONFIRMED, REFUTED, CONFIRMED AGAINST SPEARMAN ONLY or PEARSON ONLY (other comparator inconclusive), SPLIT (confirmed against one, refuted against the other), otherwise INCONCLUSIVE with both sub-decisions shown |
| 5 | The +1-point gate was also applied to TVD (different units) and to H3 | — | fix | REFUTED and CONFIRMED labels only on the primary raw-nRPS cells; TVD and calibrated cells are descriptive; H3 equivalence is reported per set as "95% interval inside +/-1 point" |
| 6 | p-value floor | — | (count + 1) / (B + 1) | adopted |
| 7 | DynaSent shape | assert K = 3 | assert | assert forecast and count shapes match, and forecasts are finite |
| 8 | Pooled mean double-weights DynaSent | note | per-family weights | both equal-set and per-family (1/3 each) pooled means reported; secondary |
| 9 | H3 calibrator was left open | — | freeze it | **frozen to Exp 93's rule-chosen calibrator F3** (log q clipped at 1e-3, ridge 0.1 toward identity, maxiter 2,000; 100% converged in Exp 93's check) |
| 10 | Only mid-size judges | nice-to-have: one stronger model | nice-to-have: 27B-70B | **added google/gemma-3-27b-it (7 judges)**, same prompt and elicitation; 70B does not fit on the free GPU memory |
| 11 | Low label-token mass tails | — | audit p01, p05, share below 0.5 | audited before scoring: p01 at least 0.997 for every judge and set; one SBIC item (Llama) below 0.5. Gate passes |

**Not adopted, with reason.**
- Gemini says the pool draw ignores bootstrap multiplicity, because one labeled item is drawn per distinct item. This was a deliberate Exp 92 Amendment 01 choice (one rating per distinct labeled item, as in deployment), and the PROTOCOL fixed a verbatim copy. Cursor did not flag it. Kept, with this disclosure.
- B2 (temperature selection) scored on the affine-calibrated target: Exp 92 design, secondary only.
- 4-way DynaSent Brier sensitivity on `counts4`: not run tonight.
- Summing over all whitespace paths: the label mass is already about 1.

Primary estimand, data, prompts and comparators are unchanged.
