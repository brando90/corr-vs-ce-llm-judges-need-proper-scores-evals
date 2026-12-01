# Experiment 77 results: how 2025–2026 papers validate LLM and agent judges (random sample, N = 120)

**Date:** 2026-12-01 (America/Los_Angeles). **Protocol:** [PROTOCOL.md](PROTOCOL.md), committed in `52f93fe` before any paper was downloaded or coded. **Spend:** $0 (public full texts, rule-based coder, manual second coder; no model API, no subscription credits).

## TL;DR

- In a uniform random sample of 120 eligible papers from a fixed frame of 3,906 papers from 2025–2026 on LLM judges, agent judges, autoraters, and LLM evaluators (arXiv + ACL Anthology), **0 of 120** compute an item-level strictly proper score (Brier, log loss, RPS) of the judge against human labels. The Wilson 95% interval is 0% to 3.1%. A post-hoc scan of all 120 full texts finds 1 clear case (0.8%, 95% CI 0.15% to 4.6%) and 1 ambiguous one.
- **119 of 120** (99.2%, 95% CI 95.4% to 99.9%) report correlation, agreement/accuracy, F1, or kappa/alpha/ICC against humans without a strictly proper score. That number is inflated by a loose "agreement/accuracy" code. Using only correlation, kappa, and alpha/ICC, the share is 73/120 (60.8%, 95% CI 51.9% to 69.1%).
- The pasted summary's citations are real: no paper or ID is fabricated. It has 1 wrong venue, 1 claim the source does not make, and several numbers that are overstated or merged across papers ([VERIFICATION.md](VERIFICATION.md)).
- H1 and H2 are supported. H3 (proper scores go with distributional judge outputs) **cannot be tested**: there are no proper-score cases in the primary coding and only 4 papers with distributional outputs.

## 1. Citation check of the pasted summary

The full table is in [VERIFICATION.md](VERIFICATION.md), and it agrees with Exp 64's earlier check of the same text.

| Verdict | Items |
|---|---|
| Fabricated paper or ID | **none**: the 7 arXiv IDs given and the 11 papers named without an ID all exist |
| Wrong | Auto-Arena is ACL **2025**, not ACL 2026 |
| Unverifiable as stated | Rao & Callison-Burch found "zero proper scoring rules": the paper never discusses proper scores, so this is the summary's inference |
| Partly right (overstated or merged) | "24 systems" (actually 24 papers); 86.6–92.1% (gray-box only); the 82% position flips (one model and prompt format; another format gives 98%); "17–18 judges" (true for 2 of the 4 papers); "super-human" (the paper says judges "meet or exceed" the human baseline); Prophet Arena's Murphy decomposition (cited, not computed); Li et al. "abandoning" proper scoring (the Findings appendix D.5 reports item-level MSE 0.1029 against human vote fractions) |
| Confirmed | DR-Arena numbers, Zhuge et al. venue and DevAI sizes, EverydayBench weighted kappa, Drozdov et al. kappa values, Plank, Elangovan et al. Sec. 4.2/4.3 and binned JSD with 20 samples, Li et al. Tables 3/4 and App. C.1 (binarized, ties dropped), Rao & Callison-Burch binary identity |

## 2. Sampling frame and screening

| Step | Count |
|---|---|
| arXiv API hits (query in protocol, submitted 2025-01-01 to 2026-11-30) | 3,584 |
| ACL Anthology 2025–2026 title/abstract matches | 716 |
| Overlap removed (same normalized title) | 394 |
| **Frame** | **3,906** (one row, ranked 1,154 and never screened, is withheld from `frame.csv` under the repo's withdrawn-record policy; ranks are unchanged) |
| Screened in random order (seed 20261201) | 235 |
| Excluded: no human reference / no metric near a human reference / no judge term / survey-position title / no full text | 54 / 48 / 8 / 4 / 1 |
| **Included** | **120** |

Files: [frame.csv](results/frame.csv), [screening_log.csv](results/screening_log.csv), [rule_codes.csv](results/rule_codes.csv) (codes with the text snippet behind each code).

## 3. Pre-registered hypotheses

| Hypothesis | Coding | Count | Share | Wilson 95% CI | Verdict |
|---|---|---:|---:|---|---|
| H1: majority report correlation/agreement (CORR, AGREE, F1, KAPPA, ALPHA_ICC) with no item-level strictly proper score | primary | 119/120 | 99.2% | 95.4%–99.9% | **supported** |
| H1, second coder (papers it judged eligible) | second | 17/17 | 100% | 81.6%–100% | consistent |
| H2: < 10% report an item-level strictly proper score against human labels | primary | 0/120 | 0.0% | 0.0%–3.1% | **supported** |
| H2, post-hoc full-text scan | sensitivity | 1/120 | 0.8% | 0.15%–4.6% | supported |
| H2, counting the ambiguous case | sensitivity upper | 2/120 | 1.7% | 0.5%–5.9% | supported |
| H3: proper scores more common when the judge outputs a distribution | primary | 0/4 vs 0/116 | | | **not testable** (fewer than 3 positives; one-sided Fisher p = 1.0) |

The one clear case, found only by the post-hoc scan, is [arXiv:2606.01034](https://arxiv.org/abs/2606.01034) ("A Finite-Calibration Regime Map for LLM Judge Panels"). It scores a calibrated judge-panel probability against held-out human labels by MSE, and it states that on pairwise tasks this is the Brier score. The rule-based coder missed it because the word "Brier" is more than 400 characters from a human-reference term. The ambiguous case, [arXiv:2604.27132](https://arxiv.org/abs/2604.27132), reports "Brier = 0.074" from a human study without saying what is scored against what. All 6 papers the rule flagged for a proper, calibration, or divergence term were false positives for H2; see [proper_verification.csv](results/proper_verification.csv). Two of them were an author's first name ("Ece") in a citation, two were training losses or KL divergences that were not judge validation, one was a Brier score mentioned but not computed, and one was a Wasserstein distance between pooled IRT ability distributions.

## 4. What metrics are reported (rule-based codes, N = 120)

| Code | Count | Share | Wilson 95% CI |
|---|---:|---:|---|
| Agreement / accuracy (AGREE) | 112 | 93.3% | 87.4%–96.6% |
| Correlation (Pearson / Spearman / Kendall) | 49 | 40.8% | 32.5%–49.8% |
| Cohen / Fleiss / weighted kappa, QWK | 35 | 29.2% | 21.8%–37.8% |
| Krippendorff alpha / ICC / Gwet | 20 | 16.7% | 11.1%–24.4% |
| F1 / precision-recall | 19 | 15.8% | 10.4%–23.4% |
| MAE / MSE / RMSE | 6 | 5.0% | 2.3%–10.5% |
| Any proper, calibration, or divergence term (before manual check) | 6 | 5.0% | 2.3%–10.5% |
| Kappa or alpha/ICC | 48 | 40.0% | 31.7%–48.9% |
| Correlation, kappa, or alpha/ICC (post hoc, drops AGREE) | 73 | 60.8% | 51.9%–69.1% |

Other descriptive codes:

- **Judge output type:** 70 scalar, 46 pairwise, 4 distributional. The second coder agreed on only 65% of these (kappa 0.27), so treat the split as rough.
- **Correlation among scalar-output papers:** 27/70, or 38.6% (95% CI 28.1% to 50.3%).
- **Labels per item:** a number is stated in the text the rule can parse in only 14/120 papers (values 2 to 13). Most papers do not state it in a recognizable form.
- **System-level-only validation:** 19/120 by the rule. The second coder disagreed often (kappa −0.16), so this number is not reliable.

## 5. Second coding (random 20%, 24 papers, seed 77)

The second coder (a manual reading by this agent) judged **17/24 (70.8%, 95% CI 50.8% to 85.1%) eligible**. The 7 ineligible papers cite human agreement from prior work, use an LLM judge inside a pipeline, or report human and LLM scores side by side with no comparison metric. So the rule-based eligibility filter over-includes. Both codings agree that none of the 24 papers reports a strictly proper score.

Per-code agreement on the 17 papers both coders treat as eligible:

| Code | % agreement | Cohen's kappa | Rule yes | Second yes |
|---|---:|---:|---:|---:|
| CORR | 82% | 0.64 | 7 | 8 |
| AGREE | 47% | −0.01 | 15 | 8 |
| F1 | 76% | 0.19 | 3 | 3 |
| KAPPA | 82% | 0.61 | 7 | 4 |
| ALPHA_ICC | 94% | 0.82 | 4 | 3 |
| ERR | 94% | 0.00 | 0 | 1 |
| PROPER | 100% | undefined (no positives) | 0 | 0 |
| CALIB | 94% | 0.00 | 1 | 0 |
| DIV | 100% | undefined (no positives) | 0 | 0 |
| output_type | 65% | 0.27 | | |
| level | 71% | −0.16 | | |

Every disagreement is listed in [second_coding_disagreements.csv](results/second_coding_disagreements.csv). The proper-score codes, which drive H2, agree perfectly. Correlation, kappa, and alpha agree moderately to well. The AGREE code is unreliable: the words "accuracy" and "agreement" occur near "annotators" in many contexts that are not judge validation, which is why the post-hoc count without AGREE is reported.

## 6. How this fits with the rest of the repo

The audit is the empirical leg that the proofs needed. Exp 68 shows that correlation is maximized by any positive affine copy of the conditional mean, so it cannot see calibration. Exp 69 shows that fitting a frozen judge by Pearson gives a worse proper score on all 5 real datasets. Exp 76 shows that a plausible-looking alternative, single-label L1/TVD, is improper and flips judge rankings on SNLI, while Brier and log loss are not fooled. This experiment shows that the field's actual validation practice sits almost entirely on the metrics whose blind spots those experiments prove:

- correlation, agreement, and kappa/alpha in essentially every sampled paper;
- an item-level strictly proper score against human labels in at most 2 of 120.

The protocol in Exp 22 is the fix:

- Score held-out human labels with Brier, log loss, or RPS, as a skill score against a base rate.
- It works with one label per item, because the per-sample proper risk is unbiased (Exps 52 and 76).

That matters here because 106 of the 120 papers give no labels-per-item count the rule can parse. A strictly proper score does not need dense human histograms, so the barrier the pasted summary calls a "myth" is not a real requirement.

Two earlier audits point the same way, with different designs:

- **Exp 64:** 57/60 newest-first arXiv papers used correlation or agreement without a strictly proper score, and 3/60 had one. That was a single coder, and its hypotheses were not tested as registered.
- **Exps 43/67:** a purposive set of 49 papers, enriched for known proper-score papers.

This experiment adds what those lacked: a uniform random sample from a fixed frame, a rule-based coder anyone can rerun, and a double-coded subset with agreement reported.

## 7. Limitations

- **Eligibility over-includes.** About 29% of included papers were judged ineligible on re-read. The H1 and H2 conclusions survive restricting to the second coder's eligible set (17/17 and 0/17), but that subset is small.
- **The rule-based coder misses metrics far from human-reference words** (the one Brier case) and **over-codes AGREE**. Output type and validation level are coded poorly. Only the proper-score, correlation, kappa, and alpha codes have acceptable agreement.
- **The second coder is the same agent that wrote the rules,** not an independent human. It worked from human-context sentences and up to nine metric-bearing sentences per paper, plus targeted full-text searches for 6 papers. That is a deviation from the protocol's "human-context excerpts only", and it may still miss metrics that appear only in tables or figures.
- **The frame is keyword-based** (abstract or title phrases) and covers arXiv and ACL Anthology only. Papers that validate judges without these phrases, and venues like NeurIPS, ICLR, or ICML without an arXiv copy, are outside it.
- **H3 cannot be tested** at this prevalence. Answering it would need a purposive sample of distribution-output judge papers, which is a different design.
- **Counts describe reporting, not practice.** A paper may compute a metric it does not report.
- **Not checked:** whether reported correlations are item-level or system-level, beyond the weak `level` code.
- **What the post-hoc and sensitivity analyses are:** the full-text scan, the count without AGREE, and the sensitivity bounds were all added after seeing the data, and are labelled as such.

## Files

- `PROTOCOL.md`, `VERIFICATION.md`, this `results.md`, `README.md`.
- `scripts/build_frame.py` (frame), `scripts/code_papers.py` (screening and rule codes), `scripts/make_second_coding_packets.py`, `scripts/metric_sentences.py` (second-coder views), `scripts/analyze.py`, `scripts/stats_utils.py`.
- `results/`: `frame.csv`, `frame_summary.json`, `screening_log.csv`, `rule_codes.csv`, `proper_verification.csv`, `second_coding_subset.csv`, `second_coding.csv`, `second_coding_disagreements.csv`, `summary.json`, `analyze_output.txt`, `run_log.txt`, `pytest_output.txt`.
- `tests/test_exp77.py` (6 tests: Wilson, Fisher, and kappa values; deterministic rerun; and two false claims tested as failing).
- Full texts and raw API pages are not committed (copyright and size). `build_frame.py` and `code_papers.py` re-download them. arXiv papers can receive new versions, so a rerun can differ slightly from the 2026-12-01 texts.
