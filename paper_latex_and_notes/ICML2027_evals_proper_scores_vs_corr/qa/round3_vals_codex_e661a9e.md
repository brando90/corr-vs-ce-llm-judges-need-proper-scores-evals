# ICML 2027 Reviewer 2 audit — `e661a9e`

**Verdict: GO-AFTER-FIXES**

The primary results reproduce, the 18-set sensitivity is mathematically sound, and the PDF meets the requested page and anonymity constraints. Two numerical discrepancies and three scientific reporting issues require correction before submission.

## Verified Checks

### 1. Experiments 99 and 100

All values below were independently checked against the four source JSON files. Differences are correlation-selector regret minus proper-selector regret. Positive favors proper selection. Brackets give 95% percentile bootstrap confidence intervals from 1,000 source-group replicates × 50 splits, with 100 singly rated validation tasks.

| Experiment and metric | vs Spearman | vs Pearson |
|---|---:|---:|
| 99 — Ranked probability score (RPS), skill points | +34.67 [29.03, 40.82] | +32.82 [26.84, 39.16] |
| Cross-entropy, nats | +2.47 [2.04, 2.94] | +2.39 [1.94, 2.86] |
| Total variation distance × 100 | −9.16 [−10.91, −7.39] | −8.14 [−10.05, −6.26] |
| Excluding `both_bad`, N=4,260 | +28.09 [22.22, 34.04] | +27.10 [21.09, 33.00] |
| 100 — RPS, skill points | +53.04 [25.71, 93.18] | +30.76 [14.51, 54.40] |
| Cross-entropy, nats | +0.64 [0.33, 0.99] | +0.42 [0.22, 0.66] |
| Total variation distance × 100 | +4.02 [1.14, 7.52] | +1.86 [0.22, 4.01] |
| Recalibrated RPS | +18.80 [7.48, **33.22**] | +15.97 [6.40, 28.76] |
| Held-out area under the ROC curve × 100 | −2.68 [−5.30, −0.45] | −2.86 [−5.22, −0.75] |
| Held-out Spearman × 100 | −3.69 [−6.60, −1.29] | −3.77 [−6.28, −1.58] |
| Unanimous raters, N=1,399 | +68.68 [28.64, 119.67] | +36.53 [16.65, 68.25] |

**65/66 displayed estimates and interval endpoints match.** The corrected endpoint is bold.

- **Holm correction passes.** Both primary comparisons in each experiment have adjusted \(p=0.003996\), correctly displayed as 0.004. The two filtered secondaries also reproduce. Recalibration has unadjusted \(p=0.001998\).
- **Arena passes.** 4,800 battles, one vote each. Uniform RPS 0.233542 and best judge Qwen-1.5B 0.280034. Qwen’s Spearman is −0.018495 and its proper-selector pick share is 60.95%. Gemma-12B has RPS 0.377788, cross-entropy 3.453609, Spearman 0.252853 and correlation pick shares 45.848%/35.630%.
- **XSumFaith passes.** 1,494 summaries from 396 articles, 4,001/4,473 non-factual votes (89.4%). In-sample base-rate RPS 0.094308, best judge 0.105215, Qwen pick share 61.74%, and 6/7 judges beat uniform RPS 0.250.

### 2. Experiment 101b

I independently recomputed the random-effects statistics and replayed the script with writes redirected to memory. The CSV matched byte-for-byte. Maximum absolute JSON discrepancy was \(4.53\times10^{-11}\).

| Subset | Comparator | DerSimonian–Laird estimate [95% CI] | Hartung–Knapp–Sidik–Jonkman 95% CI | p |
|---|---|---:|---:|---:|
| 18 sets | Spearman | +13.13 [8.48, 17.78] | [4.08, 22.18] | .0071 |
| 18 sets | Pearson | +9.17 [5.99, 12.35] | [1.46, 16.88] | .0226 |
| 14 families | Spearman | +16.66 [10.24, 23.07] | [4.80, 28.51] | .0096 |
| 14 families | Pearson | +12.05 [7.28, 16.81] | [1.50, 22.60] | .0283 |
| 5 model-output sets | Spearman | +25.49 [10.29, 40.68] | [3.82, 47.15] | .0309 |
| 5 model-output sets | Pearson | +17.07 [4.02, 30.12] | [−1.41, 35.56] | .0624 |

- **Standard errors pass.** Percentile interval width divided by \(2(1.959964)\) gives 3.008345/3.141448 for Arena and 17.209928/10.175165 for XSumFaith.
- **Statistical implementation passes.** DerSimonian–Laird weighting, truncated Hartung–Knapp adjustment and prediction intervals reproduce. The [modified Hartung–Knapp formulation](https://pmc.ncbi.nlm.nih.gov/articles/PMC4647507/) matches the implementation.
- **Prediction intervals** are [−7.33, 33.60] and [−4.66, 23.00]. Both span zero. Positive estimates number 16/18 and 17/18, with zero wholly negative intervals.
- All 16 frozen input rows remain unchanged. I independently checked the original Exp 93/94 bootstrap standard errors against the saved draws.

### 3. Preregistration and ICML compliance

| Check | Result |
|---|---|
| Exp 98 remains separate and INCONCLUSIVE | PASS — 6/6 positive, 3/6 Holm-significant |
| Exp 99/100 registration hashes and analysis settings | PASS — `c4b901a`, `26ab07b` |
| Pilot–analysis source-group overlap | PASS — zero in both studies |
| 18-set analysis labeled descriptive sensitivity | PASS |
| `python3 …/scripts/verify_numbers.py` | PASS — 111 checks, zero errors |
| Main-body length | PASS — conclusion ends on page 8 |
| Impact Statement and AI Disclosure Statement | PASS — page 9, zero preceding body lines |
| PDF anonymity, metadata, hyperlinks and withdrawn IDs | PASS |
| Stale “Exp 99 is running” language | None found |

The committed PDF has 14 pages and meets the requested [ICML 2027 submission requirements](https://icml.cc/Conferences/2027/AuthorInstructions).

## Blocking Issues

Paths below are relative to the ICML paper directory unless indicated otherwise.

| Location | Finding and required fix |
|---|---|
| `sections/01_intro.tex:19` | **Incorrect preregistration characterization.** The paper calls the rules symmetric. Exp 99 `PROTOCOL.md:51` and Exp 100 `PROTOCOL.md:59–63` explicitly establish asymmetry. Both comparators must pass for confirmation, while either can trigger refutation. Replace “symmetric decision rules” with “prespecified decision rules” and disclose the asymmetry. |
| `main.tex:63`, `sections/04b_stress_tests.tex:7,9`, `sections/06_limits.tex:3,5`, `sections/B_overnight_appendix.tex:100–102,129` | **XSumFaith external validity is overstated.** Exp 100 `PROTOCOL.md:24–25` restricts the sample to hallucination-flagged summaries from four older summarization systems. The [original dataset documentation](https://github.com/google-research-datasets/xsum_hallucination_annotations) confirms the selection. State this restriction explicitly and rename the five-set subgroup “model-output grading.” |
| `main.tex:63`, `sections/01_intro.tex:43`, `sections/04b_stress_tests.tex:7`, `sections/B_overnight_appendix.tex:121–123,129` | **Incomplete XSumFaith qualification.** Carry the least-harmful-forecaster caveat into the abstract and status table. Explicitly identify the 0.094 reference as in-sample. Clarify that recalibration reruns selection, whereas discrimination evaluates the original primary selections. Both are descriptive secondaries outside the confirmatory Holm family. |
| `sections/04b_stress_tests.tex:7`, `sections/B_overnight_appendix.tex:121` | **Incorrect interval endpoint.** Change **33.23 → 33.22**. Exp 100 `primary_analysis/primary_results.json:277` gives 33.22484646110538. |
| `sections/04b_stress_tests.tex:30` | **Incorrect frontier subgroup p-value.** Change **.0272 → .0267**. Exp 101 `results/meta_analysis_16sets.json:463` gives 0.026684644816440745. |

## Minor Polish Issues

| Location | Fix |
|---|---|
| `sections/B_overnight_appendix.tex:1` | Update the stale experiment range from “98, 101–108” to “98–108.” |
| `sections/B_overnight_appendix.tex:129` | Document the approximate standard errors, truncated Hartung–Knapp adjustment and conservative family-level standard errors. |
| `sections/04b_stress_tests.tex:6` | Distinguish Arena’s uniform reference (0.234) from its empirical in-sample base rate (0.232). Mention that single-vote total variation distance is a sparse-label diagnostic. |
| `main.tex:63`, `sections/06_limits.tex:3,5` | Exp 103 improves on 18/18 point estimates, with 17/18 intervals above zero. Exp 107’s 4/5 increase applies to Spearman, while Pearson increases on 5/5. Correct the abstract’s “(v) are larger” grammar. |
| `sections/04b_stress_tests.tex:40` | Replace “Full per-dataset tables” with “Selected per-dataset tables.” Exp 102 and 103 tables are absent from the appendix. |
| `scripts/verify_numbers.py:15–24,36,55,68–74` | Replace global substring and absolute-value matching with signed, field-specific checks. The current verifier misses both numerical errors above. |
| `scripts/verify_numbers.py:125`, `qa/round2_personal_claude_post_fix.md:19` | Keep the verifier and internal review notes outside any anonymous supplementary archive. They contain withdrawn IDs and identifying information. |

**Additional project-standard concern:** `sections/B_overnight_appendix.tex:7,26,48,78` reports 300–500 outer bootstrap replicates for older stress tests, below the repository’s 1,000-draw requirement. This predates the integration and does not invalidate the new Exp 99/100 analyses.

---

**TLDR-end:** [corrce: ICML 2027 audit] **GO-AFTER-FIXES.** Both standalone confirmatory verdicts and the complete 18-set sensitivity reproduce. Correct the two numerical discrepancies and scientific scope qualifications before submission. Strictly read-only audit completed, working tree clean. 1 model, 1 stage.===CODEX_END===
===CLAUDE_START===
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
===CLAUDE_END===

