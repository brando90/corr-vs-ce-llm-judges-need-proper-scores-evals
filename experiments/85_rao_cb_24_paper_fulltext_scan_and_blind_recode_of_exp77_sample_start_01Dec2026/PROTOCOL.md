# Experiment 85 protocol: Rao & Callison-Burch's 24 papers, and an independent blind recode of 20 Exp 77 papers

**Written:** 2026-12-01 (America/Los_Angeles), AT-3796. **Spend:** $0 paid API (public full texts; reviewers run on Brando's plans or in the assistant's own session). **Folders read, not edited:** Exp 43, 45, 54, 64, 67, 77.

## Question

Gemini's pasted summary says the field validates judges with correlation, agreement and kappa rather than strictly proper scores, that Rao & Callison-Burch (arXiv 2606.00093) found "zero proper scoring rules across 24 audited systems", and that the gap is "wide open". Three checks:

1. **Part A (what Rao & Callison-Burch's 24 papers report).** Does a full-text read of the 24 papers in their Tables 1–3 find an item-level strictly proper score used to validate the judge against humans?
2. **Part B (does Exp 77's headline survive an independent coder).** Exp 77 reports 0/120 papers with a strictly proper score, from a rule-based coder, a second coder that was the same agent that wrote the rules, and an eligibility rule that its own second coding said over-includes (17/24 eligible). An independent blind coder recodes a random 20 of the 120.
3. **Part C (independent claim check).** Three independent verifiers re-check the 18 checkable claims of the pasted summary from primary texts, blind to the verdicts of Exp 64 and Exp 77, and we compare.

## Status of each part (honest ordering)

- **Part A is exploratory.** The term list in `scripts/scan_rao24_fulltext.py` was written first, and the scan was run on 2026-12-01 at about 15:56, **before this protocol was committed**. The terms were fixed before any hit was read, but this part is not pre-registered. Hits are read by hand and coded in `results/rao24_coding.csv`.
- **Parts B and C are pre-registered here**, committed before any blind coder is started.

## Part A: design

- Papers: the 24 rows of Tables 1–3 of arXiv 2606.00093v2 (HTML, read 2026-12-01). arXiv PDFs for 23 papers; SEEval (Wu et al., Findings of NAACL 2025) from the ACL Anthology (no arXiv version).
- Scan terms (case-insensitive, references cut): Brier; cross-entropy / negative log / log loss / log-likelihood / NLL; scoring rule / proper score; RPS / CRPS / ranked probability; calibrat* / ECE; KL / Jensen / JSD / total variation / Wasserstein; Pearson / Spearman / Kendall; kappa / Krippendorff; accuracy / agreement / F1.
- Coding of every proper-score-family hit, by hand, into one of: `validation_metric_vs_human` (reported as a judge-vs-human score), `selection_or_training_only` (a proper loss used to train or select the judge, not reported as validation), `not_judge` (about something else), `false_hit` (author name, reference list, etc.).
- A text-extraction failure is recorded as unread, never as a zero.

## Part B: design

- **Sample:** 20 papers drawn with `random.Random(796)` from the 120 INCLUDED rows of Exp 77's `screening_log.csv` (`scripts/draw_sample.py`, output `results/blind_sample_20.csv`).
- **Coders:** 5 independent model coders, 4 papers each, working only from the paper's full text (arXiv PDF or ACL Anthology PDF) and the schema below. They are **not shown** Exp 77's rule codes, results or README. Each returns one JSON object per paper with a verbatim quote and a location for every positive code.
- **Schema (per paper):**
  - `eligible` (yes/no + reason): the paper reports an empirical comparison of an LLM-based judge/evaluator/autorater against human judgments **on the same items** (system-level-only leaderboard comparisons count as eligible with `level=system`).
  - `judge_output_scale`: binary / nominal / ordinal / continuous / pairwise / mixed.
  - `human_target`: single label / majority or consensus / mean score / empirical distribution / unclear.
  - `metrics_reported` (judge vs human only): correlation (Pearson/Spearman/Kendall), raw agreement or accuracy, F1/precision/recall, kappa/alpha/ICC, error vs human scalar (MAE/MSE/RMSE), **item-level strictly proper score vs human labels** (Brier, log loss/CE/NLL, RPS, CRPS; a squared error between a probability and a 0/1 human label counts as Brier), other distribution metric (KL/JSD/TVD), none.
  - `proper_score_other_role`: a proper loss used only for training/selection or on non-human targets (never counted in the primary indicator).
  - `evidence`: quote + page/table/section per positive code.
- **Pre-registered outcomes:**
  - **H85-1:** the independent coders judge fewer than 90% of the 20 eligible (tests whether Exp 77's eligibility over-includes). Reported with Wilson 95% CI.
  - **H85-2:** among papers an independent coder judges eligible, fewer than 10% report an item-level strictly proper score against human labels (Exp 77's H2 on an independent denominator). Reported with Wilson 95% CI; with n near 14 the interval will be wide and is stated.
  - **H85-3:** agreement between the independent coder and Exp 77's rule codes on CORR, KAPPA, ALPHA_ICC and PROPER over papers both treat as eligible (percent agreement and Cohen's kappa; undefined when there are no positives).
  - **Primary indicator** for H85-2 is the independent coder's `item-level strictly proper score vs human labels`; a flagged case is then confirmed by a second read of the quote in the full text before it is counted.
- **No top-ups and no re-draws** after seeing results. A paper whose full text cannot be opened is reported as unreadable and removed from the denominators of H85-1 to H85-3, not replaced.

## Part C: design

- 18 claims from `notes` of the pasted summary (the same list Exp 77's `VERIFICATION.md` covers: Rao & Callison-Burch's 24 and "zero proper scores"; Zhuge et al.; Auto-Arena and DR-Arena; arXiv 2506.22316 and the search-query paper; 2608.29517, 2610.02877, 2611.26073 and Prompt Lottery; EverydayBench and the legal-grading papers; Prophet Arena; the 82% position flips; Plank; Elangovan et al.; Li et al.).
- 3 independent verifiers get the claim text only, fetch the primary text, and return `confirmed` / `partly right` / `wrong` / `unverifiable` with a verbatim quote and location. They are not shown Exp 64 or Exp 77 verdicts.
- Outcome: a claim-by-claim table of verdict agreement with `VERIFICATION.md`; every disagreement is resolved by the assistant reading the primary text and is listed.

## Reporting rules

- Proper scores (RPS, CE, Brier, TVD) are the headline metric of the project; this audit is about their absence in judge validation, so the primary indicator is the proper-score code and correlation, kappa and agreement are reported after it.
- Each reviewer or coder is named with its model and harness in `results.md`.
- Nothing is published or sent; no PR or issue is opened.
