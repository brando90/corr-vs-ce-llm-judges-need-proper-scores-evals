## Verdict: **GO-AFTER-FIXES**

Every number I checked for Exps 99, 100 and 101b matches its source file. Two fixes should land before submission: the page budget has zero slack and breaks on a different TeX build, and the contributions list leaves out the inconclusive preregistered tests. Nothing in the repo was modified (`git status --porcelain` is empty); all my builds and scripts ran in `/tmp/audit_e661a9e/`.

Paper: *Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools*. Sources:
- `experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026`
- `experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026`
- `experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026`

Abbreviations: RPS = ranked probability score; sp = RPS skill points; CE = cross-entropy; TVD = total variation distance; DL = DerSimonian–Laird; HKSJ = Hartung–Knapp–Sidik–Jonkman; PI = prediction interval.

## Verified checks

**Exp 99 (Arena 140k, N=4,800).** This matches the registration: 6,000 battles minus 1,200 pilot.

| Quantity | vs Spearman | vs Pearson |
|---|---|---|
| Primary RPS, sp | +34.67 [29.03, 40.82] | +32.82 [26.84, 39.16] |
| Holm p | 0.004 | 0.004 |
| CE, nats | +2.47 [2.04, 2.94] | +2.39 [1.94, 2.86] |
| TVD | −9.16 [−10.91, −7.39] | −8.14 [−10.05, −6.26] |
| No `both_bad` (N=4,260), sp | +28.09 [22.22, 34.04] | +27.10 [21.09, 33.00] |

- **Qualifier:** uniform RPS 0.2335, rounded to 0.234.
- **Best judge:** Qwen2.5-1.5B, RPS 0.280, Spearman −0.0185 (printed as −0.018), picked 60.95% of the time.
- **gemma-3-12b:** RPS 0.378, CE 3.45, Spearman 0.253, picked 45.8% (Spearman) and 35.6% (Pearson).

**Exp 100 (XSumFaith, 1,494 summaries from 396 articles).**

| Quantity | vs Spearman | vs Pearson |
|---|---|---|
| Primary RPS, sp | +53.04 [25.71, 93.18] | +30.76 [14.51, 54.40] |
| Holm p | 0.004 | 0.004 |
| CE, nats | +0.64 | +0.42 |
| TVD | +4.02 | +1.86 |
| Recalibrated RPS, sp | +18.80 [7.48, 33.23] | +15.97 [6.40, 28.76] |
| Recalibrated RPS, raw p | 0.002 | 0.002 |
| AUC regret | −2.68 | −2.86 |
| Spearman regret | −3.69 | −3.77 |
| Unanimous raters (N=1,399), sp | +68.68 | +36.53 |

- **Qualifier:** 89.45% of votes are non-factual. Base-rate RPS is 0.094; the best judge is Qwen2.5-1.5B at 0.105, picked 61.7%.
- 6 of 7 judges beat the uniform forecast (0.250).

**Exp 101b (18-set sensitivity).**
- **Independent recomputation:** my own DL and HKSJ code reproduces every reported value. The script's JSON reproduces to about 1e-11, and its CSV is byte-identical. The first 16 rows are identical to the frozen 16-set file.
- **Pooled results:**
  - vs Spearman: DL +13.13 [8.48, 17.78]; HKSJ [4.08, 22.18], p=0.0071; PI [−7.33, 33.60]; 16/18 positive.
  - vs Pearson: DL +9.17 [5.99, 12.35]; HKSJ [1.46, 16.88], p=0.0226; PI [−4.66, 23.00]; 17/18 positive.
  - 0/18 confidence intervals fall below zero.
- **14 families:** +16.66 (p=0.0096) and +12.05 (p=0.0283).
- **5 LLM-output sets:** +25.49 (p=0.0309) and +17.07 (HKSJ [−1.41, 35.56], p=0.0624).
- **Robustness (my checks):** both 18-set HKSJ intervals stay above zero in every variant I tried:
  - Using the asymmetric half-widths for the Exp 99/100 standard errors gives Spearman p 0.0068–0.0073.
  - Dropping Exp 99 or Exp 100 gives Pearson p 0.046 or 0.032.
  - Merging Arena with MT-Bench, and XSumFaith with SummEval (12 families), gives Pearson p=0.0458.

**Honesty.**
- Exp 98 is never pooled into the Exp 99 or 100 verdicts (`04b:5`, the appendix, and each JSON's own Holm family of two).
- The 18-set analysis is labeled descriptive everywhere it appears.
- The qualifiers and the AUC/Spearman trade-off are stated correctly.

**Compliance.**
- `verify_numbers.py`: 111 checks, 0 errors, identical output on two runs.
- Committed PDF: the Conclusion ends at the bottom of page 8. Page 9 opens with the Impact Statement and the AI Disclosure Statement, with no main-body lines.
- Anonymization: PDF Author is "Anonymous Authors". No names, affiliations, repository names or withdrawn IDs (`2606.19544`, `YawwpIWqTi`) in the sources, the bib, the PDF text or the raw PDF.
- No stale text: the "Exp 99 is running" line is gone, and the counts (16 primary, 18 sensitivity, 12/14 families) are consistent.

## Blocking issues

1. **The 8-page fit is fragile.** The committed PDF was built with TeX Live 2026 and fits. A clean rebuild with this Mac's TeX Live 2024 pushes two Conclusion lines onto page 9 ("…alongside correlation and selecting as-is judges by the proper score."). Every fix below adds text.
   - **Fix:** trim at least 5 body lines. For example, `06_limits.tex:3` repeats the 16-set Pearson HKSJ numbers that the Conclusion states again. Then rebuild on the submission TeX version.
2. **The contributions list is selective (`01_intro.tex:19`).** "Three preregistered confirmatory selection experiments (Exps 94, 99, 100)" leaves out the preregistered INCONCLUSIVE Exps 92, 96 (H4f) and 98.
   - **Fix:** "Six preregistered confirmatory tests: three CONFIRMED (Exps 94, 99, 100), three INCONCLUSIVE (Exps 92, 96, 98)."

## Minor polish issues

1. **Unlabeled recalibration p-values** (`04b_stress_tests.tex:7`, `B_overnight_appendix.tex:121`). The protocol (section 6.6) registers the Exp 100 recalibration, AUC and Spearman analyses as descriptive, outside every Holm family. Label them "descriptive, unadjusted p=0.002".
2. **Exp 99 TVD reversal is significant but not marked as such** (`04b:6`, `B:115`). It has p_Holm=0.004 against correlation. State that, and add the protocol's caveat that TVD against a single vote is biased.
3. **Abstract (`main.tex:63`):**
   - Add the XSumFaith base-rate qualifier (all 7 judges are worse than 0.094).
   - Define "sp".
   - Change "(v) are larger" to "is larger".
4. **"Uniform base rate"** (`04b:6`, `B:129`) mixes two references: the uniform forecast (0.2335) and the in-sample base rate (0.2324).
5. **Status table (`01_intro.tex:43–44`).** The Exp 100 row lacks its base-rate and AUC caveat. The row for Exps 101–107 implies all of them use Exps 99/100; only 101b does.
6. **Inclusion depends on the outcome** (`run_exp101_18set_sensitivity.py:33`). It asserts `verdict == "CONFIRMED"`, so it would refuse to pool a failed study. The numbers are unaffected, but it should record the verdict instead of asserting it.
7. **HKSJ variant.** The script uses the truncated (q≥1) HKSJ. For the 5 LLM-output sets vs Pearson, p is 0.0624 truncated and 0.0544 untruncated. Say so in methods.
8. **Gaps in `verify_numbers.py`:**
   - Lines 85–86 hard-code "43.70" and "9.59" and never compare them to the CSV.
   - Checks are plain substring matches.
   - The base-rate qualifier numbers, sample sizes and the 101b PI and family values are not checked. I checked them by hand.
   - Line 122 reads the committed PDF instead of rebuilding it.
9. **Skill-point scale.** XSumFaith's base-rate denominator (about 0.094) is roughly 2.5× smaller than Arena's (about 0.233), which inflates its skill-point effect. One clause in the limitations would cover it.

Two process notes: `~/agents-config` could not fast-forward (diverged), so I used the local copy. I did not append the agent-sync log line, to keep the audit strictly read-only.

**Next steps:**
- [p 9/10] Trim the main body for slack, then rebuild.
- [p 9/10] Reword the contributions list.
- [p 6/10] Polish items 1–5.
- [p 4/10] Fix the script and verifier (items 6–8).

**TLDR-end:** [corrce_push: ICML 2027 Reviewer-2 audit of e661a9e] GO-AFTER-FIXES. Every Exp 99, 100 and 101b number checks out, and the 18-set meta-analysis reproduces independently. Before submission, add page slack (a TeX Live 2024 rebuild spills onto page 9) and list the three inconclusive preregistered tests in the contributions.
