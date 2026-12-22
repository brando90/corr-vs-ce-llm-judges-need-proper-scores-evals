# Independent Adversarial QA Report — Reviewer #1 (Antigravity Gemini Carbon High)

- **Repository:** `/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals`
- **Audited Commit:** `65b36c4d5a6f2e3426b20269006faee4a142a68c` (also cross-checked pre-forecast freeze commit `959071b31ef729918f408135cd46f13a69887804`, results commit `8f3d591e1f5deb87d4ec7afe4b3e88ec07e60ebe`, and draft registration commit `a3616a7`)
- **Paper Title:** *Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools* (ICML 2027 anonymized submission)
- **Audit Mode:** Strictly read-only (zero files written or edited; archive build audited in memory via `io.BytesIO`).
- **Subagent Conversation ID:** `7743a18b-d691-4377-982e-72dbb314f95c`

---

## 1. Cross-Verification Summary (What Passed 100%)

1. **Experiment 109 (`experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026`):**
   - `DRAFT_REGISTRATION_109.md` untouched (`git diff a3616a7..65b36c4` empty, blob `1d9888cbc804ef496f08a604973a5e51dc84649a`).
   - Raw SHA-256 digests and byte counts on `artidoro/frank` @ `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4` verified: MIT `LICENSE` (`1,073` B), `human_annotations_sentence.json` (`9,943,311` B, `2,246` records = `1,250` CNN/DM + `996` XSum), `benchmark_data.json` (`7,824,473` B, `2,246` records).
   - Gates & overlap exact match: `4,942/4,942` sentences release `3` per-annotator keys (`annotator_0/1/2`); CNN/DM `k = 250 × m = 5 = 1,250` summaries (`0.32 × 1,250 = 400.0 >= 150.0`); XSum overlaps `249/249` of Exp 100; CNN/DM overlaps `3/250` of Exp 98 SummEval (leaving `247` articles / `1,235` summaries, `395.2 >= 150`).
   - Agreement across `PREFLIGHT_AUDIT_12-21-2026.md`, `results/preflight_audit_12-21-2026.json`, and `paper_latex_and_notes/mega_tech_report/results/109_frank_preflight.tex`.

2. **Experiment 112 (`experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026`):**
   - Zero post-freeze edits to `PROTOCOL.md`, `scripts/build_manifest_exp112.py`, `scripts/elicit_frontier_exp112.py`, or `scripts/run_exp112.py` (`git diff 959071b..65b36c4`); zero forecast `.jsonl` files existed at `959071b`.
   - Strict prompt-cluster disjointness verified (`assert len(np.intersect1d(val_g, test_g)) == 0`); `480/480` tasks from Exp 98 `analysis` split (`0` pilot).
   - Zero test-label leakage in `val_skill > 0` (`p_val_base` and `val_base_rps` computed exclusively on `y_sel`; `13.92%` fallback).
   - All `6` `.jsonl` files match `forecast_sha256_manifest.json` SHA-256 hashes; `5/6` judges spanning `3` companies have `480/480` (`100.0%`) valid rows; `claude-opus-5-5` (`432/480 = 90.0%`) excluded automatically pre-scoring.
   - Bit-exact metric recomputation (`< 1e-12`): LOVO nRPS `0.141819`, dominance `0.0725` (`7.25%`); Primary Frontier-5 (`n=100`): CONFIRMED `+7.14 [+3.52, +11.28]` sp vs Spearman and `+4.76 [+2.17, +7.84]` sp vs Pearson (`p_Holm=0.0040`, CE `+0.151/+0.089`, TVD `+1.58/+1.05`); Leak-free `val_skill > 0`: CONFIRMED `+5.49 [+2.58, +9.08]` / `+4.14 [+1.82, +6.76]` sp (`p_Holm=0.0040`).

3. **ICML 2027 Manuscript:**
   - `verify_numbers.py` passes `211/211` checks (`0` errors), `15` pages (`<= 8`p main body, Impact p. 8, AI Disclosure p. 9), `0` overfull hboxes, `0` undefined refs/cites, clean PDF metadata.

---

## 2. Critical Findings

- **[C1] Double-Blind Workspace Leak (`"vals_codex__gpt-6.2-astra"`) Inside Generated Anonymous Supplement `.zip`:** `two_frontier_ablation_exp106.json` lines `55, 106, 157, 208` contain `"vals_codex__gpt-6.2-astra"`, missed by `FORBIDDEN_TOKENS` (`"vals.ai"`). Scrub `"vals_codex__"` -> `"openai__"` in `_sanitize_bytes()` and add `"vals_codex"`, `"vals-codex"`, `"codex-vals"`, `"claude-su"`, `"personal-google"` to `FORBIDDEN_TOKENS`.
- **[C2] `Exp 112` Sample Manifest (`manifest/exp112_sample_manifest.json`) Untracked in Git at `65b36c4` Due to `.gitignore:27` (`MANIFEST`):** On case-insensitive macOS APFS, `.gitignore:27` silently ignored `manifest/exp112_sample_manifest.json`. Force-add it (`git add -f`), scope `.gitignore:27` to `/MANIFEST`, and note in `REGISTRATION.md` that `959071b` froze deterministic `build_manifest_exp112.py`.

## 3. Major Findings

- **[M1] Four Non-Existent File Paths in `build_anonymous_supplement.py` + `~/.gemini/...` Import in `numerical_check_exp110.py`:** `lakefile.lean` -> `lakefile.toml` + `lake-manifest.json`, `AveragedRegret108.lean` -> `Regret108.lean`, `numerical_checks_110.py` -> `numerical_check_exp110.py`; fail hard instead of `if not src.exists(): continue`; remove `~/.gemini/config/skills` external dependency in `numerical_check_exp110.py` (or sanitize/fallback).
- **[M2] Abstract (`main.tex:63`) Omits `Exp 112` and Contradicts Intro (`01_intro.tex:19,47`) & Conclusion (`06_limits.tex:3,5`):** Abstract says `"Two subsequent preregistered model-output grading studies return CONFIRMED..."` while Intro/Conclusion count `3` confirmed model-output studies (`Exps 99, 100, 112`) and `4` confirmed total (`Exps 94, 99, 100, 112`). Also update section range headers (`04b_stress_tests.tex:38`, `B_overnight_appendix.tex:1`).

## 4. Minor Findings

- **[m1]** `update_meta21.py` / `meta_analysis_21sets_sensitivity.json`: rename `"Frontier-6"` -> `"Frontier-5"` and note shared `HelpSteer2` items with `Exp 98`.
- **[m2]** `Exp 109` preflight: note that `4,942` sentences and aggregate tag counts pool CNN/DM (`3,915` sentences) + XSum (`1,027` sentences), and disclose aggregate tag inspection at future freeze.
- **[m3]** `Exp 112`: note `900`/`1,200`-char elicitation cap in `B_overnight_appendix.tex:165`.
- **[m4]** Recompile and commit updated `mega_tech_report.tex` + `mega_tech_report.pdf`.

VERDICT: GO-AFTER-FIXES
