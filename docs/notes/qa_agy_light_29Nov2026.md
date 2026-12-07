# Light QA Record (1 model, 1 stage: `agy` `gemini-pro-orchestrator`), 11-29-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/notes/qa_agy_light_29Nov2026.md>

**TLDR:** **Light QA (1 model, 1 stage: `agy` `gemini-pro-orchestrator`, Tier 2)** — single-round review only (no multi-stage Mega QA chain) over base `918245cadc795339393657a16858d274333abbc4` through [`b91215d`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/b91215d) (`e40bef9`, `f225490`, `b91215d`). Returned `VERDICT: FIXED` (`0` critical, `2` major, `3` fixes applied, `STRUCTURAL: IMPROVED`) at \$0.00 API spend, plus a read-only audit of all 17 slides in [`slides/aaai27_phd_defense_style/`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/tree/main/slides/aaai27_phd_defense_style). Local full scratch log (`qa_29Nov_light_agy_carbon_orch.log`) is untracked.

## Scope & Invocation Audit

- **QA Tier:** Light QA (`1` model, `1` stage; Tier 2 single independent pass + deterministic checks).
- **Original base (`QA_BASE`):** `918245cadc795339393657a16858d274333abbc4`
- **Audited HEAD (`origin/main`):** [`b91215d42fbf364195216c269b435b431297d2b0`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/b91215d42fbf364195216c269b435b431297d2b0)
- **Owned paths audited:** `slides/aaai27_phd_defense_style`, `paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL`, `experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026`, `experiments/65_elangovan_table6_recompute_binned_jsd_and_alpha_start_28Nov2026`, `experiments/66_sampled_vs_mean_readout_rank_correlations_counterexample_start_28Nov2026`, `experiments/67_audit_item_level_strict_scores_against_human_ratings_counts_start_28Nov2026`, `docs/STATE_OF_EVIDENCE.md`, `docs/LEAN_TODO.md`, `docs/notes`
- **Requested model / effort:** `agy` Carbon Orchestrator (`gemini-pro-orchestrator` / `--effort high`)
- **Actual invocation & note:** `agy --dangerously-skip-permissions --model gemini-pro-orchestrator -p ...` (`agy` CLI rejected `--effort high` as unsupported for `gemini-pro-orchestrator`)
- **Paid API spend:** \$0.00 (subscription CLI only; frozen `experiments/01`–`63`, `~/agent-sync`, `slides/`, and open Brando decisions untouched)

## Verbatim Reviewer Verdict

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 2
FIXES_APPLIED: 3
STRUCTURAL: IMPROVED
SUMMARY: Fixed the 32-vs-33-page arXiv count mismatch in paper README.md, clarified the 60-vs-57 denominator wording in 11-supplementary-related-work.tex (rebuilt both PDFs with 0 warnings/overfull boxes/anonymization hits), and appended the missing Experiments 65–67 ledger row in docs/STATE_OF_EVIDENCE.md; all 32 pytest checks, Lean 4.36.0 proofs, and slides SHA-256 verification pass, with slide-by-slide Google Slides recommendations listed above.
```

## Three Fixes Applied in Repo

1. [`paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/README.md`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/README.md#L5): Updated `**32-page arXiv companion edition**` → `**33-page arXiv companion edition**` to match line 3 and `pdfinfo` (`33` pages).
2. [`paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/11-supplementary-related-work.tex`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/11-supplementary-related-work.tex#L67): Clarified the `60` vs. `57` denominator/union wording (`54 of 60 (90%) use point-estimate verdict outputs and 59 of 60 (98%) use sparse/aggregated human labels (covering 57 of 57 non-proper evaluations)`) and rebuilt [`00_main_aaai_2027.pdf`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/00_main_aaai_2027.pdf) (`16` pages) and [`00_main_arxiv.pdf`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/00_main_arxiv.pdf) (`33` pages).
3. [`docs/STATE_OF_EVIDENCE.md`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/STATE_OF_EVIDENCE.md#L81): Appended the missing \$0.00 spend-ledger row covering Experiments 65–67 and [`f225490`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/f225490).

**11-29-2026 scope correction.** The recommendations below record the review at `b91215d`. Experiment 64’s 20-paper second stratum includes single-model judges of agent outputs. Its 20/20 count describes the coded sample. The current [experiment report](../../experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/README.md) gives the screening and metric-coding deviations.

## Read-Only Slide Audit (`slides/aaai27_phd_defense_style/`)

Verified [`judges-psychometrics-corr-slides.txt`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.txt) matches [`judges-psychometrics-corr-slides.sha256.json`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.sha256.json) verbatim (`49,728` bytes, SHA-256 `240da78a3f3be63a96ab3420ee25da96ba72a72d217a85db2c0b9083f740fc3e`). Left untouched on disk; apply the edits below directly in [Google Slides](https://docs.google.com/presentation/d/1q8mMb8Sz2CeSwYttd0EitcJlE9gojnKyzDYGPjz9UeI/edit) and re-export.

| Slide(s) | Face / Notes | Exact Change Needed in Google Slides |
|---|---|---|
| 1, 6, 11, 14 | Both | Accurate as written against `.tex`/`.bib`/experiment outputs; no changes needed. |
| 2 | Face & Notes | Qualify `4 of the 5 score against human ratings` → `4 of the 5 against human ratings under the frozen preprint coding (5 of 5 with the Li et al. proceedings paper)`; separate `FineWeb-Edu thresholds at 3 of 5 a classifier trained on LLM-judge scores` (not "raw judge scores"); cite Exps. 54 & 67 in notes and mention Exp. 64 (`N = 60`, `57/60 = 95.0%` without item-level strict proper scores; `20/20` agentic/agent-eval). |
| 3 | Face | Table row 1: `Conditional mean μq` → `Linear / rank order of μq (not level or scale)`; Table row 3: `Mode only (against individual ratings)`; Banner: `Correlation keeps resolution` → `Correlation keeps a form of resolution`. |
| 4 | Notes | `Kumar 2000` → `Kumar & Hoerling, 2000` (`kumar2000analysis`); add Exp. 66 Q&A caveat (sampled-vs-mean ordering holds for **Pearson**, reverses for Spearman `+0.0357` vs. `-0.1890` and Kendall `+0.0323` vs. `-0.1796`); cite `Point2.FinLaw.r_sq_eq_one_sub_min` alongside `r_sq_identity`. |
| 5 | Face | Label `Brier` column/footnote `Brier (unnorm.)` so `1.188 > 1` is distinct from normalized `[0, 1]` Brier on Slides 3 & 9. |
| 7 | Face & Notes | Notes: `(Murphy, 1989)` → `(Murphy & Epstein, 1989)`; Face source line: cite `Exps. 46, 58` and optionally write `item-weighted human rate` for `32.7%` to distinguish from `22.9%` majority-label rate. |
| 8 | Face | Source line: cite `Exps. 46, 48, 56, 59, 61`; Row 3: `cross-validated calibrated proper-score selection` to contrast with Row 5 (`Raw proper-score selection`). |
| 9 | Face & Notes | Face step 3: `calibration error and resolution` → `estimated calibration error and resolution`; Notes: specify `|a−r|/5` is for the 6-point scale (`|a−r|/(K−1)` in general). |
| 10 | Face | Use `cross-validated calibrated proper-score selection` on `20 of 20 cells` and match Slide 2's FineWeb-Edu classifier-on-judge-scores wording. |
| 12 | Face & Notes | Clarify that `MegaQA.decomposition_any_score` (Exp. 63) and per-item RPS propriety (`Point2.rps_strictly_proper`) are already Lean-checked; what remains Lean-pending in `docs/LEAN_TODO.md` is divergence nonnegativity for cross-entropy / general finite-law proper scores (plus Exp. 66's rank-correlation counterexample). |
| 13 | Face | Align wording with Slides 3, 8, and 9: `keeps a form of resolution`, `estimated calibration error & resolution`, and `than cross-validated calibrated proper-score selection` (`20 / 20`). |
| 15 | Notes | Add `Exp. 61` alongside `Exps. 46, 48, 58, 59` for the `11/20` random-pick comparator. |
| 16 | Face | Under `ChaosNLI & DICES`, add `(sustained on DICES from 64–128)` and add `Exps. 41, 53` to the source line for the `0.0024` / `0.0098` linear-head caveat. |
| 17 | Face & Notes | Row 2 face: `29 / 30 direct-score` (overall 49-paper correlation is `33 / 49`); Row 3 face: `Li et al. 2026 (vote-fraction MSE; Brier / log RL)`; Notes: optionally mention Exp. 64 (`N = 60`, `20/20` agent judges) and late-2026 additions in `00_main.bib`. |

## Final Deterministic Verification (After Last Edit)

- `pytest -q experiments/64_*/tests experiments/65_*/tests experiments/66_*/tests experiments/67_*/tests`: `32 passed`.
- `python3 -I -B docs/notes/abstract_wordcount_28Nov2026.py`: `219` words; `latex_sentence_lines.py --check 1-abstract.tex`: pass.
- `pdfinfo` & LaTeX logs (`00_main_aaai_2027.log`, `00_main_arxiv.log`): `16` pages (venue) and `33` pages (arXiv), `0` errors, `0` overfull boxes, `0` undefined refs/cites.
- `pdftotext` double-blind anonymization check on `00_main_aaai_2027.pdf`: clean; `slides/` SHA-256 & byte count intact (`49728` bytes); `git diff --check`: clean.
