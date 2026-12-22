# Independent Adversarial QA Report #2 — Commit `65b36c4`

**Reviewer:** Independent Adversarial QA Reviewer #2 (Antigravity Gemini Neon High)  
**Repository:** `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals`  
**Audited Commit:** `65b36c4d5a6f2e3426b20269006faee4a142a68c` (read-only audit; zero files modified)

---

## Executive Summary & Verified Passing Checks

Core experimental integrity and statistical calculations are **sound**:
- **Experiment 109 (FRANK preflight):** `DRAFT_REGISTRATION_109.md` is untouched since its original commit (`a3616a7`). All 3 reported SummEval CNN/DM overlap hashes (`2c37d44d03ce2e91310339d884d33ee5aabf9abc`, `3ba3bde4a1440134bb38ec22ba50db59986b544c`, `6721edf88c95f480a4db2c63649dbb03736aeadf`) are independently verified inside Exp 98's 100-article SummEval manifest, and Exp 100's XSumFaith manifest has 495 unique article IDs. `overall_preflight_verdict: "BLOCKERS_FOUND"` correctly reflects `zero_summeval_overlap: false`. `paper_latex_and_notes/mega_tech_report/results/109_frank_preflight.tex` (note: located under `paper_latex_and_notes/mega_tech_report/results/`, not repo root) is included in `mega_results.tex` and matches the JSON/Markdown receipts.
- **Experiment 112 (preregistered multi-frontier HelpSteer2):** Pre-forecast freeze integrity is verified (`git diff 959071b..65b36c4` is empty across `PROTOCOL.md`, `scripts/run_exp112.py`, and `manifest/exp112_sample_manifest.json`). All 480 tasks (240 prompt clusters, 1,692 votes) are a strict subset of Exp 98's 832 HelpSteer2 `analysis` items. All 6 `forecasts/*.jsonl` Secure Hash Algorithm 256-bit (SHA-256) digests match `forecast_sha256_manifest.json` 6/6 (`anthropic__claude-opus-5-5` at 432/480 = 90.0% automatically excluded pre-scoring under the frozen 95% gate; 5/6 usable across 3 companies at 100.0%). Independent in-memory recomputation of `judge_panel` (normalized ranked probability score [nRPS], skill points [sp], cross-entropy [CE], total variation distance [TVD], Spearman, Pearson, Kendall $\tau_b$, intraclass correlation coefficients `ICC(A,1)` and `ICC(C,1)`, mean absolute error [MAE], bias), leave-one-vote-out (`human_lovo`), `dominance_diagnostic`, `usability_gate`, and `exp112_summary.csv` matches `results/exp112_results.json` to `< 1e-12` (0 diffs). A 20-replicate spot check reproduces primary (`+7.76/+4.95` sp) and leak-free `val_skill > 0` (`+5.15/+3.80` sp, fallback `14.3%`) selection behavior; prompt-cluster disjointness (`assert len(np.intersect1d(val_g, test_g)) == 0`), leak-free validation filtering, and the 2-test Holm 3-bin rule match `PROTOCOL.md` §4. All Exp 112 numbers in `results.md`, `HELPSTEER2_FRONTIER_RESULTS_12-21-2026.md`, `paper_latex_and_notes/mega_tech_report/results/112_helpsteer2_multi_frontier.tex`, and the International Conference on Machine Learning (ICML) 2027 manuscript match `exp112_results.json`.
- **ICML 2027 paper compliance:** `scripts/verify_numbers.py` passes `211/211` checks (`0` errors). Main body + Conclusion + Impact Statement fit strictly within 8 pages (`Pages=15`, Impact Statement on p. 8, AI Disclosure Statement on p. 9, References start on p. 9). Portable Document Format (PDF) metadata (`pdfinfo`: `Author: Anonymous Authors`) and full extracted PDF text (`pdftotext`) contain zero author, institution, cluster, or repository leaks.

However, **1 Critical**, **3 Major**, and **6 Minor** findings require fixes before submission/release.

---

## Critical Findings

### C1. Anonymous Supplement Builder Silently Drops 4 of 29 Curated Files (Missing Exp 108 Lean Proof & Breaking Both README Verification Commands)
- **Files:**
  - `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/scripts/build_anonymous_supplement.py` (lines 70–77, 141–142, 171–174)
  - `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/tests/test_anonymous_supplement.py` (lines 15–32)
- **Evidence:** Line 173 silently skips missing paths (`if not src.exists(): continue`). Four paths in `CURATED_EXPT_FILES` do not match the actual filenames on disk (`Present: 25/29, Missing: 4`):
  1. `experiments/108_.../lean/lakefile.lean` — actual files are `lakefile.toml` and `lake-manifest.json`.
  2. `experiments/108_.../lean/AveragedRegret108.lean` — actual file is `Regret108.lean`.
  3. `experiments/110_.../lean/lakefile.lean` — actual files are `lakefile.toml` and `lake-manifest.json`.
  4. `experiments/110_.../scripts/numerical_checks_110.py` — actual file is `numerical_check_exp110.py`.
- **Impact:** Inside the packaged supplement zip, `experiments/exp108/lean/` contains **only** `lean-toolchain` (the entire Exp 108 Lean proof `Regret108.lean` is absent), and **both** reviewer verification commands documented in `README_ANONYMOUS_SUPPLEMENT.md` (lines 141–142: `lake build` inside `experiments/exp110/lean`, and `python3 experiments/exp110/scripts/numerical_checks_110.py`) fail immediately upon extraction. Additionally, Exp 90 and Exp 95 Lean files (cited in `sections/A_appendix.tex` Table `tab:lean`) are not in `CURATED_EXPT_FILES`.
- **Required Fix:** Update the 4 paths to `lakefile.toml` (plus `lake-manifest.json`), `Regret108.lean`, and `numerical_check_exp110.py`; replace `if not src.exists(): continue` with a hard `FileNotFoundError` for required curated files; fix `README_ANONYMOUS_SUPPLEMENT.md` line 142; and assert completeness of all curated Lean/script artifacts in `tests/test_anonymous_supplement.py`.

---

## Major Findings

### M1. Double-Blind Anonymization Leak (`snap` Cluster Name) in Archived `exp112_sample_manifest.json`
- **Files:**
  - `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/manifest/exp112_sample_manifest.json` (line 3)
  - `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/scripts/build_anonymous_supplement.py` (lines 25–51, 100, 106–118)
- **Evidence:** `exp112_sample_manifest.json` is archived verbatim into `experiments/exp112/manifest/exp112_sample_manifest.json`, and line 3 reads:
  `"source_manifest": "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/manifest/task_manifest.jsonl.gz"`
  This exposes the institutional compute cluster acronym `snap` (Stanford Network Analysis Project) and internal experiment directory naming inside the double-blind archive. `_sanitize_bytes()` sanitizes `lean_check_report.json` and `exp112_results.json`, but skips `exp112_sample_manifest.json`, and `FORBIDDEN_TOKENS` omits `snap`.
- **Required Fix:** Sanitize `source_manifest` (and `experiment`) in `exp112_sample_manifest.json` inside `_sanitize_bytes()`, and add `"_snap_"` (or word-bounded `snap`) to `FORBIDDEN_TOKENS`.

### M2. Abstract–Body Contradiction: Abstract Omits Preregistered Exp 112
- **Files:**
  - `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex` (line 63)
  - Contrast with `sections/01_intro.tex` (line 19, Table 1 line 47), `sections/04b_stress_tests.tex` (line 47), `sections/06_limits.tex` (lines 3, 5), and `sections/B_overnight_appendix.tex` (lines 163–183).
- **Evidence:** The abstract (`main.tex:63`) still reports only *"Two subsequent preregistered model-output grading studies return CONFIRMED: Chatbot Arena 140k (Exp 99...) and XSumFaith (Exp 100...), with the qualifier that all 7 judges fall below the base rate in both pools."* It omits Exp 112 entirely, contradicting `01_intro.tex:19` ("four CONFIRMED: Exps 94, 99, 100, 112") and `06_limits.tex:5` ("three preregistered model-output studies: Exps 99, 100, 112") and hiding the paper's key resolution of the below-base-rate caveat (`3/5` frontier judges above base rate; leak-free `val_skill > 0`: `+5.49/+4.14` sp, $p_{\text{Holm}}=0.0040$).
- **Required Fix:** Update the abstract to reflect all three preregistered confirmatory model-output studies (Exps 99, 100, 112) and Exp 112's above-base-rate frontier result while keeping main body $\le 8$ pages.

### M3. Exp 112 `meta_analysis_21sets_sensitivity.json` Double-Counts Overlapping HelpSteer2 Items and Mislabels Pool as "Frontier-6"
- **Files:**
  - `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/scripts/update_meta21.py` (lines 78, 100–122)
  - `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/meta_analysis_21sets_sensitivity.json` (lines 2, 6, 33)
- **Evidence:**
  1. `meta_analysis_18sets_sensitivity.json` already contains Exp 98's `helpsteer2` row (`+21.80` sp on 416 prompts / 832 responses). Appending Exp 112's 480 HelpSteer2 responses—verified 100% (`480/480`) contained within Exp 98's 832 analysis responses—as an independent 21st study in `dl_hksj()` double-counts overlapping items without family clustering or deduplication, inflating $k=21$ and narrowing DerSimonian–Laird (DL) / Hartung–Knapp–Sidik–Jonkman (HKSJ) standard errors. (Note: the ICML manuscript does not cite this 21-set JSON, though `STATUS.md:4` mentions `Exp 101d 21-set`.)
  2. Lines 104, 106, and 122 label the Exp 112 pool `"Frontier-6"` / `"frontier6_3co"` / `"helpsteer2_frontier6"`, whereas only **5** usable frontier judges passed the 95% gate (`claude-opus-5-5` excluded at 90.0%).
- **Required Fix:** Fix the label to `Frontier-5` and report a family-clustered (HelpSteer2 merged) or non-overlapping sensitivity alongside any naive pool-level row.

---

## Minor Findings

- **m1. Exp 109 §6 Feasibility Floor Omits the 20% Pilot Split (Overstates Pool-Half Size by 25%):**  
  `DRAFT_REGISTRATION_109.md` §4 (line 36) reserves `floor(20%)` of articles for pilot and §6 (line 48) defines the floor over **analysis** articles (`0.32 × k_analysis × m >= 150`, illustrating `k=200, m=5 -> 320`). `scripts/preflight_frank_audit.py:150`, `results/preflight_audit_12-21-2026.json:56`, `PREFLIGHT_AUDIT_12-21-2026.md:9,19`, and `paper_latex_and_notes/mega_tech_report/results/109_frank_preflight.tex:11` compute `0.32 × 1,250 = 400.0` (and `0.32 × 1,235 = 395.2` post-overlap) on *all* articles. After removing 3 SummEval overlaps (`247` articles) and `floor(0.20 × 247) = 49` pilot articles, `198` analysis articles (`990` summaries) yield **`0.32 × 990 = 316.8 >= 150`**. The gate still passes comfortably, but the reported number should match §6.
- **m2. Exp 109 Annotation-Count Scope & Pre-Freeze Checklist Completeness:**  
  (i) `error_label_counts` in `preflight_audit_12-21-2026.json:76–86` sum to `15,961` across all `4,942` sentences (CNN/DM + XSum combined, multi-label per annotator-sentence), whereas `PREFLIGHT_AUDIT_12-21-2026.md:18` places them next to `3,915 CNN/DM sentences` without noting the combined multi-label denominator. (ii) `PREFLIGHT_AUDIT_12-21-2026.md:23–27` omits `GramE` (`708` tags) inclusion/exclusion (`DRAFT_REGISTRATION_109.md` §4) and §10.8–§10.11 (tokenizer preflight, exact Exp 99/100 GPU-hour ledgers, Hub creation dates, owner go + opposite-family review) as remaining pre-freeze actions. (iii) `preflight_frank_audit.py:123` sets `per_annotator_released = True` if *any* sentence has `>= 2` annotators rather than *all* sentences (benign here because `annotator_counts_per_sentence == {"3": 4942}`).
- **m3. Internal Lab Shorthand & Stale Experiment Range in Appendix B Title:**  
  `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnight_appendix.tex:1` (rendered on p. 11 of `main.pdf`) is titled `\section{Overnight Reviewer-2 Stress Tests (Exps~98--108)}`. "Overnight Reviewer-2" is internal lab jargon unsuitable for an ICML submission, and the range `98--108` is stale because Appendix B now includes Exps 111 and 112.
- **m4. `verify_numbers.py` Coverage Gap on Exp 112 Secondary & CI Fields:**  
  `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/scripts/verify_numbers.py:191–208` checks Exp 112 means, Spearman `p_holm`, and Spearman CE/TVD, but not 95% CI bounds, Pearson CE/TVD, `val_filter_fallback_rate` (`13.92%`), or judge-panel numbers (`0.1478`, `+15.63`, `7.25%`). (All verified manually to match `exp112_results.json`.)
- **m5. Uncommitted Local Edit & Older PDF on `mega_tech_report`:**  
  In the working tree at `65b36c4`, `paper_latex_and_notes/mega_tech_report/mega_tech_report.tex` has an uncommitted local modification replacing the stale "experiment 34" intro sentence, and `mega_tech_report.pdf` (mtime `21:50`) predates that edit (`21:59`).
- **m6. Minor Probability-Smoothing Formula Difference Between `A_appendix.tex` and `run_exp112.py`:**  
  `sections/A_appendix.tex:3` specifies convex mixing `(1 - K*1e-6)*q + 1e-6`, whereas `run_exp112.py:27–30` uses clip-and-renormalize (`np.clip(p, 1e-6, None) / sum`). Numerical impact is $O(10^{-6})$ with zero effect on any reported digit.

---

**VERDICT: GO-AFTER-FIXES**

(Specifically, resolve **C1**, **M1**, **M2**, and **M3** before ICML submission / release; **m1–m6** are quick cleanups that can be folded into the same fix commit.)
