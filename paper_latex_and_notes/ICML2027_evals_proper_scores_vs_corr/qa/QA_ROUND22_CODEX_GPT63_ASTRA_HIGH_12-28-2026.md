# Round 22 Opposite-Family QA Report — Codex `gpt-6.3-astra` (`high`, `12-28-2026`)

- **Pre-Fix Commit Audited:** `8069494`
- **Post-Fix Resolution:** All verified Blockers (`B1`–`B3`), Majors (`M1`–`M5`), and Minors (`m1`–`m4`) resolved in Post-QA Amendment 01 (`analyze_exp146_postqa_corrections.py`), manuscript sections, `build_review_supplement.py`, `README.md`, and `HONEST_ICML2027_ASSESSMENT_12-28-2026.md`.

---

# ICML 2027 Area Chair Audit — Round 22

**VERDICT: HOLD** · Commit `8069494` · 12-28-2026  
Independent Codex review, 1 model, 1 stage. Read-only throughout.

The primary D3CODE results reproduce exactly. However, **one coding error reverses a published comparison**, the statistical inference is overstated, and neither supplement supports its advertised reproduction workflow.

| Assessment | Independent estimate |
|---|---:|
| ICML score | **2.8/5.0 · 5.6/10** |
| Accept | **35%** |
| Spotlight | **3%** |
| Best Paper Award | **<0.1%** |
| Reviewer confidence | 4/5 |

These are subjective estimates for the current submission.

## Blockers

**B1 — The 60/40 comparator is broken.** `analyze_exp146.py:592` averages over the wrong NumPy axis. It selects an item index as a calibration-map index.

My corrected in-memory replay of 100 splits × 5 draws produced the following held-out normalized ranked probability score gains over the constant, in skill points.

| Policy | Published | Corrected |
|---|---:|---:|
| Margin gate | +1.68 | +1.68 |
| 60/40 split | −0.57 | **+5.93** |
| Margin minus 60/40 | +2.25 | **−4.25** |

The corrected paired 95% split-percentile interval is **[−8.02, −0.28]**. The claimed advantage reverses. Moreover, lines 49–52 use a different calibration grid from Experiment 145. Restoring that grid gives −4.50 points.

**B2 — Invalid inferential interpretation.** Lines 190–209 correctly implement the frozen arithmetic, including Holm adjustment. But repeatedly partitioning the same 300 items estimates split stability. Its tail proportions do not establish population-level significance. Increasing the split count reduces Monte Carlo granularity without acquiring independent evidence. The manuscript's “decisively passing” language and unconditional confidence intervals overstate what was established.

**B3 — Supplement reproduction fails.** Both Round 22 archives retain repository-specific dependency paths in Experiments 144–146 despite renaming directories. Experiment 146's archived registration also has three missing frozen files and one changed protocol hash. The review audit at lines 759–784 hardcodes four Holm checks without performing them. My negative control removed 40 forecasts and corrupted a Holm value. The audit still passed.

## Majors

- **M1 — Preregistration deviation.** Protocol §5 requires all 5,000 rater-disjoint draws. Line 451 executes only 1,000. My independent full replay gives **+5.82 [3.27, 8.51]**, preserving the constant advantage. Recalibration likewise uses 200×1 instead of 100×5 and omits `Pr+2p`.
- **M2 — Duplicate forecasts.** There are 1,891 rows for 1,800 judge-item pairs, including 90 duplicate Neon predictions, 83 differing. First-valid selection is deterministic. Last-valid sensitivity retains the primary conclusions (+5.72 versus constant). Disclose the duplicates.
- **M3 — Narrative overclaim.** `06_limits.tex:15` claims superiority over correlation despite both new studies being **INCONCLUSIVE**. `04b_stress_tests.tex:45`, `D_individual.tex:166–167`, and README rank 2 overstate equivalence, mechanism and generalization. Proper selection and mean squared error selection disagree on 1,007/5,000 draws.
- **M4 — Locked diagnostic.** The analyzer hashes Experiment 116's model but never applies its fitted coefficients. The reported +1.07/+0.86 values are direct out-of-fold estimates. The locked one-feature predictions are +0.82/+0.39, changing the Spearman regime classification.
- **M5 — Readiness assessment is excessively optimistic.** The claimed 62–70% acceptance probability and closure of previous blockers are unjustified. Experiment 145's Humicroedit margin gate still loses on six of nine deployments.

## Minors

- **m1.** The sample contains 3,935 distinct raters. The 4,309 figure describes the source corpus. Test splits contain 9–11 subcategories.
- **m2.** The sharp forecast's probability floor perturbs its allegedly exact mean by up to \(8.97\times10^{-6}\).
- **m3.** The ranked guide claims exhaustive coverage but omits Experiments 65–89 and 91.
- **m4.** Both archives passed identity scans. Only the review archive excludes CodeSpec. Keep the internal anonymous archive out of submission.

## What passed independently

- Registration chain `cafe431 → d233501 → 5e24a3c`, all eight frozen hashes, and all forecast timestamps passed.
- All 9,627 votes matched the source data. The original results JSON reproduced byte-for-byte.
- Polarized subgroup denominators, individual-vote scoring, first-draw rater exclusion, and Holm arithmetic passed.
- All four experiment guards and 764 manuscript checks passed. The abstract's 6 confirmed / 6 inconclusive / 1 refuted tally is correct.

## Three highest-priority fixes

1. **[p 10/10]** Repair the 60/40 comparator, reproduce the actual Experiment 145 grid, and correct all affected conclusions.
2. **[p 10/10]** Complete the registered secondary analyses and add item-clustered uncertainty. Explicitly separate split stability from statistical inference.
3. **[p 9/10]** Make both supplements independently executable, validate unique forecast coverage and recomputed Holm values, and narrow the conclusion to supported findings.

**Area Chair judgment.** The strongest contribution remains the distinction between selecting a relatively better judge and establishing that it is worth deploying. The new studies strengthen that argument. They still leave the incremental practical value of distributional selection over mean-error selection unresolved.

**TLDR-end:** [ICML 2027: Round 22 audit] **HOLD.** The primary result survives independent replay, but the reversed 60/40 comparison, inferential overstatement and broken supplement reproduction require correction before submission. No files edited.
