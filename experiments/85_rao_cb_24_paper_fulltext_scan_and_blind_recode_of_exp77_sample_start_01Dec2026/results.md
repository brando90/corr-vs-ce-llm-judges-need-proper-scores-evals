# Experiment 85 results: Rao & Callison-Burch's 24 papers, a blind recode of 20 Exp 77 papers, and an independent claim check

**Date:** 2026-12-01 (America/Los_Angeles). **Protocol:** [PROTOCOL.md](PROTOCOL.md), committed in `3a8d9c2` before any blind coder or verifier started. **Spend:** $0 paid API. **Nothing was sent to anyone and nothing was published.**

**Google Doc (dated, with the QA):** https://docs.google.com/document/d/1tvnwUZqqzQv6g2q2vZvJxJoHrvWBc1UwsOJiGS68XSk/edit

**Who ran what.** Lead (reads, scans, hand coding, analysis): the assistant (ultimate_brando9). Part B coders (5, four papers each) and Part C verifiers (3): helper readers working for the assistant, each with its own context and the schema in [qa/](qa/). They share the lead's model family, so they are blind readers, not independent model families. Reviews of the Google Doc by Claude Opus 5.5 and by Google's Antigravity CLI are named in that Doc.

## TL;DR

- **Rao & Callison-Burch's "24 audited systems" are 24 papers from a descriptive, non-systematic scan, and the "zero proper scoring rules" sentence is not in their paper.** I read the full text of all 24 papers: **0 of 24** report an item-level strictly proper score of the judge against human labels (Wilson 95% CI 0%–13.8%); **23 of 24** report correlation, agreement, accuracy, F1 or kappa terms. So the claim holds in substance, by our scan, not by theirs. Four of the 24 use a proper loss only for training or fitting (cross-entropy in rows 6, 8, 15; log-likelihood in row 14).
- **Exp 77's eligibility rule over-includes.** A blind recode (helper readers) of 20 random Exp 77 papers finds **13/20 eligible** (65%, CI 43%–82%); 7/20 have no judge-versus-human comparison. Exp 77's pre-registered rule said 0/120 (post-hoc scan: 1/120, arXiv 2606.01034) and sits on a denominator that is only about 65% truly eligible; the proper-score result itself survives: **0 of 13** eligible papers report one (CI 0%–22.8%; too few papers to exclude 10%), and 12 of the 13 report correlation, agreement, accuracy, F1 or kappa.
- **Claim check:** three blind helper verifiers and my own reads agree with Exp 77's citation check on most items and add these corrections: Elangovan et al. is "partly right" (the 20 sampled labels is their experimental setting, not a requirement of binned JSD; Exp 77 said "confirmed"); Auto-Arena's 92.14% exists only in arXiv v4 and the published version (v1–v3 say 96.4%), besides the wrong venue; arXiv's title for Rao & Callison-Burch is "Agreement Metrics for LLM-as-Judge Evaluation: What to Report and Why" for v1 and v2, while the v2 document itself is headed "Agreement Measurement for Rubric-based LLM Judges: What to Report and Why"; and mean pairwise phi equals Fleiss' kappa only with matched marginals.

## Part A (exploratory): the 24 papers of Rao & Callison-Burch's Tables 1–3

The scan terms were fixed before reading hits, the scan ran before the protocol was committed, so this part is **not pre-registered**. Full texts: 23 arXiv PDFs and SEEval from the ACL Anthology, references cut. All 24 texts are readable (InstructEval's zero counts are real: it uses ChatGPT as a rubric judge for writing tasks and reports no judge-versus-human metric). Per-paper counts are in [results/rao24_coding.csv](results/rao24_coding.csv).

| Quantity | Count | Wilson 95% CI |
|---|---:|---|
| Item-level strictly proper score (Brier, log loss/CE, RPS, CRPS) of the judge vs human labels | 0/24 | 0%–13.8% |
| Terms "Brier", "scoring rule", "RPS/CRPS" anywhere in the 24 texts | 0 hits in every paper | |
| Proper loss used for training, fitting or selection only | 4/24 (rows 6, 8, 14, 15) | |
| Any correlation, agreement/accuracy, F1 or kappa/alpha term | 23/24 | 79.8%–99.3% |

Row 14 (LLM-Rubric) is the closest: it trains with log-likelihood and reports RMSE of a point prediction against the human rating, but its Table 1 caption says "more important, correlations with human judges' responses (Pearson's, Spearman's, Kendall's)". RMSE of a point prediction is an error against a human scalar, not a proper score of a distribution.

Limits of Part A: a keyword scan plus hand reading of every proper-family hit; calibration hits (ECE and similar) were counted but not all read. Rao et al.'s 24 are mostly 2023–24 papers (their table's venue years: 10 in 2023, 10 in 2024, 4 in 2025), so they say little about 2025–26 prevalence; that is what Exp 77 measures.

## Part B (pre-registered): blind recode of 20 random Exp 77 papers

Sample: `random.Random(796)` from the 120 INCLUDED rows ([results/blind_sample_20.csv](results/blind_sample_20.csv)). Five coders, 4 papers each, from full texts, blind to Exp 77's codes. Raw outputs: [qa/coded_slots_*.json](qa/). Join with Exp 77's rule codes: [results/blind_vs_rule.csv](results/blind_vs_rule.csv), script `scripts/compute_partB.py`. No paper was unreadable; no re-draws.

| Hypothesis | Result | Verdict |
|---|---|---|
| H85-1: fewer than 90% of the 20 are eligible | 13/20 = 65% (CI 43.3%–81.9%) | **supported**: Exp 77's eligibility over-includes |
| H85-2: fewer than 10% of eligible papers report an item-level strictly proper score vs human labels | 0/13 = 0% (CI 0%–22.8%) | **meets the pre-registered descriptive criterion (point estimate) but is statistically inconclusive: the interval is too wide to exclude 10%, and if the true rate were 10% then 0 of 13 has probability 0.9^13 = 25%** |
| H85-3: coder agreement with Exp 77 rule codes (13 papers both treat as eligible) | CORR 13/13 (kappa 1.0); KAPPA 11/13 (0.68); KAPPA or ALPHA_ICC 10/13 (0.55); F1 11/13 (0.65); AGREE 8/13 (0.08); PROPER 13/13 (no positives, kappa undefined) | correlation and proper-score codes agree; the loose AGREE code does not |

The 7 ineligible papers: slots 6, 8, 10, 11, 12, 15, 18 (no judge-versus-human comparison; e.g. slot 6 is arXiv:2604.27132, whose "Brier = 0.074" appears only in the abstract and conclusion, with no experiments section). Level of validation (item vs system) agreed on 10 of 13 (counting a "both" code as agreeing). The AGREE code in Exp 77 over-fires (11 vs 8 positives), which is why Exp 77 also reports the correlation/kappa/alpha-only share (60.8%).

**Consequence for Exp 77's headline.** Exp 77's rule coder said 0/120 and missed one case that its own post-hoc scan found (arXiv:2606.01034), so the better headline is 1/120 (0.8%, CI 0.1%–4.6%), as a lower bound (the rule's proper-score terms are Brier, log loss, NLL, cross-entropy, RPS, CRPS; a plain MSE of a probability is caught only if its metric sentence was read). Among papers that really compare a judge with humans (about 65% of the sample, so roughly 78 of 120; the share's CI of 43%–82% means 52–98 papers), one hit is 1.3% (CI 0.2%–6.9%), and the upper bound runs from 5.6% (98 papers) to 10.1% (52 papers); these are sensitivity scenarios from scaling the eligibility interval, not confidence intervals for eligible-paper prevalence (a rough plug-in, not a two-phase interval). The blind coder judged the other ambiguous Brier mention (arXiv:2604.27132, slot 6) not to be a judge-versus-human comparison. Separately, most judges in the sample do not output probabilities (Exp 77: 4/120 distributional outputs, weak coder agreement), so part of the low rate reflects judge design, not a validation choice; hard-verdict and probabilistic judges were not separated.

## Part C (pre-registered): blind claim check

Three verifiers saw only the claim text and fetched the primary papers. Raw outputs: [qa/verify_V1.json](qa/verify_V1.json), [verify_V2.json](qa/verify_V2.json), [verify_V3.json](qa/verify_V3.json). Disagreements with Exp 77's [VERIFICATION.md](../77_llm_judge_validation_metrics_random_sample_audit_start_01Dec2026/VERIFICATION.md) were settled by me reading the primary text.

| Claim | Exp 77 | Blind verifiers | Settled |
|---|---|---|---|
| Rao & Callison-Burch: 24 systems | partly right | partly right (24 papers; descriptive scan; "no claim of a systematic screening protocol"; the v2 document carries a different heading than arXiv's metadata title) | partly right |
| ... "zero proper scoring rules" | unverifiable (amended in Exp 77 to misattributed) | not in v1 or v2; no hits for Brier, log loss, scoring rule | misattributed (not in v1 or v2); our scan agrees in substance (Part A) |
| ... binary r = rho = tau_b = phi = MCC; alpha vs Fleiss kappa vs mean pairwise phi | confirmed | partly right: binary identity confirmed; alpha = Fleiss kappa + a finite-sample term; mean pairwise phi equals Fleiss kappa only if all judges share the same marginal rate | confirmed for the binary identity; qualified for panels |
| Zhuge et al. ICML 2025, DevAI 55 tasks, 365 requirements | confirmed | confirmed | confirmed |
| ... 86.6–92.1% vs ~70% | partly right | partly right (gray-box only; black-box 83.9–90.4% vs 60.4–84.2%) | partly right |
| Auto-Arena, ACL 2026, 92.14% | partly right (venue) | partly right: ACL 2025; 92.14% only in v4 and the published version, v1–v3 say 96.4% | partly right; the version point is new (I confirmed it in v1, v3, v4 text) |
| DR-Arena ACL 2026, Spearman 0.94, Pearson 0.74, kappa | confirmed | confirmed; "trustworthy proxy" is the authors' own self-assessment | confirmed |
| arXiv 2506.22316: GPT-4.1 "golden judge ... solely" for highest correlation | partly right | partly right: the paper calls GPT-4.1's scores "golden LLM scores" (confirmed in the text); "solely" is not in the paper; GPT-4 has higher Pearson on FLASK | partly right; "solely" overstated |
| Search-query-parsing paper | partly right | metrics confirmed (Exact Match, kappa); Frontiers in Big Data | partly right |
| 2608.29517, 2610.02877, 2611.26073, "Prompt Lottery" with 17–18 judges | partly right | partly right (12, 17, 18 judges; Prompt Lottery is 2610.38076) | partly right |
| EverydayBench, linearly weighted kappa | confirmed | partly right: title differs from the paraphrase; a pairwise-ordering figure is not a judge metric | confirmed for the kappa figures |
| Legal-grading SoK and Drozdov et al. "super-human" | partly right | partly right; "super-human" appears in neither | partly right; Drozdov describes its 0.644 human baseline inconsistently (prose: attorneys vs the majority label; Table 2 caption: pairwise attorney-to-attorney), found in the GPT-6 Astra review and confirmed in the text |
| Prophet Arena: Brier and Murphy decomposition | partly right | partly right (Brier yes; Murphy only in a footnote, not computed) | partly right |
| 82% position flips | partly right | partly right (one cell; up to 98% in another format) | partly right |
| Plank, EMNLP 2022 | confirmed | confirmed | confirmed |
| **Elangovan et al., ICLR 2025: recommendations and 20 samples** | **confirmed** | **partly right** | **partly right**: Sec. 4.3 recommends stratifying by human uncertainty, reporting several metric families, and perception charts; 20 machine labels per example is their experimental setting; binned JSD is "suggested" for when labels per item are too few for item-level distributions |
| Li et al. Tables 3/4, App. C.1 | confirmed | confirmed | confirmed |
| ... "abandon proper scoring rules entirely" | partly right | wrong as stated (they report Brier, ECE and MSE) | wrong as stated; Findings App. D.5 reports item-level MSE vs human vote fractions |

Net: no fabricated paper or ID, the same single wrong venue (Auto-Arena), one Exp 77 verdict that was too generous (Elangovan et al.), and several figures that are overstated or merged.

## What this means for the "wide open" opportunity

See the Google Doc named in the task for the committed opinion and the usable sentence. Short version: the gap is open as a **prevalence audit and reporting standard** (the post-hoc scan found one qualifying paper among the 120 random-sample papers, arXiv 2606.01034, and our exploratory scan found none among Rao's 24; detected use was uncommon, but population prevalence stays uncertain because screening sensitivity and frame coverage were not established), not open as "first to use proper scores for judges" (Lyu et al., who train with RPS/CE and also report annotation-level RPS and Brier next to JSD, Li et al. Brier/log rewards and App. D.5 MSE, Zhu et al. 2606.01034 Brier, Elangovan et al. binned JSD, LLM-Rubric log-likelihood). The claim that correlation misranks miscalibrated judges after in-domain calibration is **not supported** by our own Exps 46, 59 and 81.

## Caveats

- Doc QA added 2026-12-01 (AT-3823): GPT-6 Astra (high effort, Codex CLI on Brando's Stanford plan) and Google agy Carbon medium reviewed the Doc and this file; findings are applied here and in the Doc's section 7.

- Part A is exploratory and keyword-driven; Part B's n is 20 (13 eligible); coders and verifiers share one model family with the lead. Part A's extra scan for MSE, RMSE, squared error and log-probability terms found only LLM-Rubric's RMSE of a point prediction (row 14) and a win-rate mean squared error in row 24 that is not a judge-versus-human validation metric.
- Part B's coders were not shown prior results, but the single-label vs multi-label mapping between the schema and Exp 77's rule codes is imperfect (the schema pools kappa and alpha), which depresses the KAPPA/ALPHA_ICC agreement figure.
- V3 searched PDFs by keyword rather than reading every section; G-Eval and MT-Bench dates in one sub-claim came from the verifier's memory and were not re-fetched.
