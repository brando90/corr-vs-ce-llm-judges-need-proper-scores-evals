# Experiment 87 results: preregistered rating-budget crossover of CE-fit vs Pearson-fit vs Pearson-then-calibrate on four fresh task families

**As of:** 12-07-2026. Protocol `PROTOCOL.md` (commit 0fb0f2c) and `AMENDMENT_01_12-07-2026.md` were committed before any label join or score. Run 12-07-2026 on skampere1 CPU (Python 3.12, numpy 2.2.6) by code written with Claude Code (headless worker, claude-sonnet-5-5); the five judges are the frozen Exp 86 gateway forecasts (GPT-6 Astra, Claude Opus 5.5, Kimi K3, GLM 5.3, DeepSeek V4.1 Flash, verbalized, temperature 0). No new model call, \$0.

## Bottom line

- **CE-fit beats raw Pearson-fit on held-out RPS in every cell at every budget up to N = 256** (20 of 20 cells at each N from 8 to 128, 15 of 15 at 256, 14 of 15 at 512, none reversed; simultaneous 97.5% one-sided bootstrap, 20,000 draws). H87-1 (N = 16) and H87-4 (N = 256) hold. CE-fit is also better than uniform in every cell and better than the pooled histogram in 19 of 20 (14 of 15 at N >= 256).
- **CE-fit beats Pearson-then-calibrate at small budgets but the advantage fades with N.** CE better in 19 of 20 cells at N = 8 and 16 (H87-2 holds), 14 of 20 at N = 32, 10 at 64, 9 at 128, 6 of 15 at 256 and 512. Pearson-then-calibrate is significantly better in 4 of 20 cells at N = 64, 5 at N = 128 and 1 of 15 at N = 256 and 512. The preregistered Claim C ("CE beats Pearson-then-calibrate at every budget up to 256") is therefore **MIXED**: it fails the 70% bar from N = 32 on, and the REFUTED bar (comparator better in 30% of cells at N = 256) is not met (1 of 15).
- The cells where Pearson-then-calibrate wins are concentrated: MHS with GPT-6 Astra, Kimi K3 and GLM 5.3 at N = 64 to 128 (about 0.005 to 0.011 RPS), and Wikipedia Toxicity with DeepSeek V4.1 Flash at N >= 64. At N = 256, 6 cells are CE better (3 of 5 judges on POPQUORN, 3 on MD-Agreement), 8 indeterminate, 1 comparator better.
- RPS-fit (the matched proper score) is not preregistered as a CE competitor but is reported: CE-fit and RPS-fit tie or trade (CE better in 15 of 20 cells at N = 8, 3 of 15 at N = 256; RPS-fit better in 5 of 15 at N = 256, a descriptive count).
- **Descriptive, not preregistered:** the unfitted frontier forecast (raw judge, no calibration) has lower mean RPS than CE-fit in 7 to 12 of 20 cells at N <= 128 (CE-fit is lower in 8 to 13 of 20, and 9 of 15 at N >= 256). On MD-Agreement the raw forecast beats CE-fit at N = 16 for all five judges. A fit on a few ratings does not reliably beat simply using a good judge's own probabilities; the gain is clear against Pearson-fit and the uniform/histogram baselines, not against the raw forecast. (Mean scores only; no interval was computed for this contrast.)
- **Prior expectation versus outcome:** I expected H87-1 and H87-2 to hold and Claim C to be MIXED or REFUTED at N = 256. H87-1 and H87-2 held; Claim C is MIXED. The post-hoc Exp 78 crossover (Pearson-then-calibrate ahead from about 64 ratings) generalizes only partly: on these four families it is ahead in a minority of cells, not in most.

## Setup in one paragraph

Four public families: Measuring Hate Speech (281 items, 3 classes), Wikipedia Talk Toxicity (350, 5), POPQUORN offensiveness (350, 5), MD-Agreement (350, 2). Judges: 5 frozen Exp 86 forecasts per item, 20 (set, judge) cells. Fit on N human ratings (one per item; N = 512 is 256 items x 2 ratings), 5 folds x 200 training draws, test against each held-out item's full empirical rating distribution. MHS has no N = 256 or 512 cell (training pool 224). Forecast validity: invalid-to-uniform outputs in 26 of 6,655 forecasts, the largest cell DeepSeek on MHS 10 of 281 (3.6%), none above the 5% flag (`results/forecast_status.csv`). Corrected description: MHS items have median 5 ratings (Amendment 01).

## Main table (RPS; mean over the five judges of a set; lower is better; full tables for N = 16, 64, 256, CE and TVD in `results/tables_87.md`)

| set | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| MHS | 16 | 0.1837 | 0.2230 | 0.1943 | 0.1871 | 0.2443 | 0.2661 |
| MHS | 64 | 0.1779 | 0.2188 | 0.1741 | 0.1769 | 0.2356 | 0.2661 |
| Wikipedia Toxicity | 16 | 0.0922 | 0.1363 | 0.0995 | 0.0916 | 0.1009 | 0.1296 |
| Wikipedia Toxicity | 256 | 0.0875 | 0.1462 | 0.0860 | 0.0868 | 0.0959 | 0.1296 |
| POPQUORN | 16 | 0.1288 | 0.1561 | 0.1534 | 0.1295 | 0.1529 | 0.2419 |
| POPQUORN | 256 | 0.1219 | 0.1318 | 0.1258 | 0.1217 | 0.1447 | 0.2419 |
| MD-Agreement | 16 | 0.1960 | 0.2473 | 0.2142 | 0.2017 | 0.2418 | 0.2500 |
| MD-Agreement | 256 | 0.1795 | 0.1900 | 0.1835 | 0.1797 | 0.2301 | 0.2500 |

Verdict counts, RPS (cells = set x judge; `ce_better / indeterminate / comparator_better`):

| comparator | N=8 | 16 | 32 | 64 | 128 | 256 | 512 |
|---|---|---|---|---|---|---|---|
| raw Pearson-fit | 20/0/0 | 20/0/0 | 20/0/0 | 20/0/0 | 20/0/0 | 15/0/0 | 14/1/0 |
| Pearson-then-calibrate | 19/1/0 | 19/1/0 | 14/6/0 | 10/6/4 | 9/6/5 | 6/8/1 | 6/8/1 |
| pooled histogram | 19/1/0 | 19/1/0 | 19/1/0 | 19/1/0 | 19/1/0 | 14/1/0 | 14/1/0 |

CE and TVD against Pearson-then-calibrate (CE better / comparator better): CE 11/1 at N = 8, 13/0 at 16, 14/0 at 32, 12/2 at 64, 9/6 at 128, 6/3 at 256; TVD 20/0, 20/0, 19/0, 15/1, 10/2, 8/3. Spearman and Pearson of the expected score against the human mean are secondary and nearly equal for CE-fit and raw Pearson-fit (mean Spearman 0.71 vs 0.71 at N = 16); Pearson-then-calibrate ranks worse (0.52 at N = 16, 0.66 at N = 256), as expected from four bins. Figures: `results/fig1_rps_vs_budget.png`, `results/fig2_ce_advantage_over_pcal.png` (grid on).

## Caveats (read these)

1. **Test targets are noisy.** Each item's label is its empirical distribution of only 5 to 10 ratings (median 5 on MHS and MD-Agreement), the same for every method; scores are biased upward by label sampling noise and the absolute RPS values should not be read as distances to a human floor.
2. **Intervals are conditional on the training draws.** The bootstrap resamples held-out items; the 200 training draws per fold are averaged, not resampled (as Exps 28 and 79). They describe test-item noise, not rerunning the selection on new ratings. Cells in one set share items, so the 20 cells are not 20 independent replications; five judges are not a sample of judges.
3. **Four families, one frozen prompt each, verbalized probabilities only**, from frontier judges that may have seen these public sets; contamination cannot be excluded.
4. **Pearson-then-calibrate is the Exp 28 four-bin version**, not the Exp 78 continuous ridge calibrator, so its slow convergence at large N (bins) may flatter CE-fit relative to the stronger calibrator; the Exp 78 comparator was not run.
5. **The raw-forecast comparison is descriptive** (mean scores, no interval, not preregistered).
6. N = 512 is a different design (256 items x 2 ratings); MHS has no N >= 256 cells.
7. QA by other agents (Gemini, Codex, Grok) is recorded in the combined QA record for experiments 87 to 89 (`../QA_87_88_89_12-07-2026.md`), if present when you read this.

## Files

`PROTOCOL.md`, `AMENDMENT_01_12-07-2026.md`, `scripts/` (`lib87.py`, `run87.py`, `hypotheses87.py`, `make_figures87.py`, `fetch87.py`), `tests/test_exp87.py`, `results/` (`scores_absolute.csv`, `contrasts.csv`, `correlations.csv`, `raw_judge_scores.csv`, `forecast_status.csv`, `hypotheses.json`, `tables_87.md`, figures).
