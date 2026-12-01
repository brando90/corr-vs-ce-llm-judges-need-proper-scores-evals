# Experiment 77 protocol: random-sample audit of how LLM and agent judges are validated against humans

**Pre-registered:** 2026-12-01 (America/Los_Angeles), committed before any paper in the sampling frame is downloaded or coded.
**Spend:** $0 planned (public arXiv / ACL Anthology full texts, rule-based coder, manual second coder). No paid model API, no subscription credits.
**Related folders (read, not edited):** Exp 43 (purposive survey, 49 papers), Exp 54/67 (strictly-proper recode), Exp 64 (60 papers from the newest arXiv hits, one coder; its four audit hypotheses ended `NOT_TESTED_AS_REGISTERED`). This experiment differs in three ways: a fixed, larger sampling frame with **uniform random** sampling instead of newest-first order; a pre-declared rule-based coder that anyone can rerun; and an independent second coding of a random 20% subset with agreement reported.

## Question

Among 2025–2026 papers that validate an LLM-based judge (LLM-as-a-judge, agent-as-a-judge, autorater, LLM evaluator) against human judgments, what share report correlation or agreement metrics, and what share report an item-level strictly proper score against human labels?

## Sampling frame (fixed on query date 2026-12-01)

1. **arXiv** (`export.arxiv.org` API), query, verbatim:
   `(abs:"LLM-as-a-judge" OR abs:"LLM-as-judge" OR abs:"LLM judge" OR abs:"LLM judges" OR abs:"agent-as-a-judge" OR abs:"autorater" OR abs:"autoraters" OR abs:"LLM evaluator" OR abs:"LLM evaluators") AND submittedDate:[202501010000 TO 202611302359]`
   All pages are fetched (1000 per page, 3 s apart) and saved raw.
2. **ACL Anthology** (`anthology+abstracts.bib.gz`, downloaded on the query date): entries with year 2025 or 2026 whose title or abstract matches, case-insensitively, `LLM[- ]as[- ]a?[- ]?judge|LLM judges?|agent[- ]as[- ]a[- ]judge|autoraters?|LLM evaluators?`.
3. Union, deduplicated by normalized title (lowercase, alphanumerics only). When a paper is in both sources the ACL Anthology PDF is used.
4. Frame order: a uniform random permutation with `numpy.random.default_rng(20261201)`.

## Screening and eligibility

Papers are screened in frame order until **N = 120 eligible papers** are included or 600 papers have been screened, whichever comes first. Every screened paper is logged (`results/screening_log.csv`) with its decision and reason.

Eligible = the full text is retrievable and in English, and the paper reports at least one quantitative comparison between an LLM-based judge's outputs and human judgments (ratings, preferences, labels, verdicts). Excluded: no retrievable full text; surveys or position papers with no such comparison; judges validated only against objective ground truth (unit tests, exact answers) with no human judgments; papers where "judge" is not an LLM-based evaluator.

Eligibility is decided by a pre-declared rule (`scripts/code_papers.py`): the text must (a) contain a judge term, (b) contain a human-reference term (`human annotat*`, `human judg*`, `human rating(s)`, `human preference(s)`, `human evaluat*`, `human label(s)`, `expert annotat*`, `annotators`, `crowd*`, `human score(s)`), and (c) contain at least one validation metric (codebook below) within 400 characters of a human-reference term. Exclusion for surveys uses title words (`survey`, `position`, `review`, `tutorial`, `perspective`). The second coder checks eligibility on the double-coded subset, and the rule's eligibility precision is reported.

## Codebook (per paper, from full text)

Metric codes, each yes/no, counted only when the metric appears within 400 characters of a human-reference term (the "validation context"):

| Code | Matches |
|---|---|
| `CORR` | Pearson, Spearman, Kendall, correlation coefficient, r / rho / tau reported as correlation |
| `AGREE` | accuracy, agreement rate, percent agreement, exact match, alignment rate, consistency with humans |
| `F1` | F1, precision/recall |
| `KAPPA` | Cohen's / Fleiss' / weighted / quadratic weighted kappa, QWK |
| `ALPHA_ICC` | Krippendorff's alpha, ICC, Gwet's AC |
| `ERR` | MAE, MSE, RMSE, mean absolute / squared error |
| `PROPER` | Brier, log loss, negative log-likelihood, cross-entropy, ranked probability score (RPS), CRPS |
| `CALIB` | expected calibration error (ECE), calibration error, reliability diagram |
| `DIV` | KL divergence, Jensen-Shannon, total variation, Wasserstein, earth mover's distance |

Context codes:

- `output_type`: `distribution` if the judge's output is a probability or distribution over outcomes (token probabilities / logprobs used as the forecast, verbalized confidence, a predicted label distribution, soft labels); else `pairwise` if the judge compares two responses; else `scalar` (point rating, verdict or label).
- `level`: `system` if the only human comparison is aggregated over systems (leaderboard, Chatbot Arena, system-level correlation); `item` otherwise.
- `labels_per_item`: largest number of human labels per item stated (`k annotators per item`, `each ... by k`), else `unreported`.

**Strictly proper item-level code (`PROPER_ITEM`)**: every paper the rule-based coder flags for `PROPER`, `CALIB` or `DIV` is manually checked from the full text. `PROPER_ITEM = 1` only if a strictly proper score (Brier, log loss / NLL / cross-entropy, RPS, CRPS) is computed at the item level for the judge's output **against human labels** (not training loss, not objective ground truth, not model-vs-model). The manual verdict overrides the rule. ECE, KL/JSD/TVD and MSE on point ratings are reported separately and are **not** strictly proper item-level scores under this codebook.

## Second coding (reliability of the coding)

A random 20% of included papers (`ceil(0.2 N)`, `numpy.random.default_rng(77)`) is coded a second time by a manual reader working from human-context excerpts (all sentences containing a human-reference term), without looking at the rule-based codes. Per-code percent agreement and Cohen's kappa between the two codings are reported, with every disagreement listed. Headline numbers use the rule-based codes plus the manual `PROPER_ITEM` verification; the second coding measures how far to trust them.

## Hypotheses (one-sided, decided on the full included sample)

- **H1 (majority correlation/agreement):** the share of eligible papers that report at least one of `CORR`, `AGREE`, `F1`, `KAPPA`, `ALPHA_ICC` against humans and have `PROPER_ITEM = 0` exceeds 50%. Supported if the Wilson 95% lower bound > 0.50.
- **H2 (proper scores are rare):** the share with `PROPER_ITEM = 1` is below 10%. Supported if the Wilson 95% upper bound < 0.10; "point estimate only" if the share is below 10% but the upper bound is not.
- **H3 (proper scores go with distributional outputs):** `PROPER_ITEM = 1` is more common among papers with `output_type = distribution` than among the rest. Supported if a one-sided Fisher exact test gives p < 0.05. Reported with both conditional shares and their Wilson intervals. If fewer than 3 papers have `PROPER_ITEM = 1`, H3 is reported as underpowered regardless of p.

All proportions get Wilson 95% intervals. Secondary, descriptive only: each metric code's share, `CORR` among scalar-output papers, system-level-only share, labels-per-item distribution, and the share reporting any of `PROPER`, `CALIB`, `DIV` before manual verification.

## Citation verification (separate from the audit)

Every paper, ID, venue and number in the pasted literature summary is checked against arXiv, ACL Anthology, PMLR, ICLR proceedings or the publisher and recorded as confirmed / partly right / wrong / unverifiable in `VERIFICATION.md`. Verification results do not enter the audit sample unless the paper is drawn from the frame.

## Known limitations declared in advance

- The rule-based coder reads text, not tables rendered as images; metrics reported only in figures can be missed.
- A 400-character window can attach a metric to a human-reference term it does not describe (for example, human-human agreement). Such codes count as reporting the metric in a human-validation context, as in Exp 64.
- The second coder is the same agent that wrote the rules, working from a different view of the text. That is weaker than two independent humans.
- The frame is keyword-based; papers that validate judges without these phrases in the abstract are outside it.
