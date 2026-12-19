# Exp 99 stage 1: CPU sample-size plan (12-19-2026, $0, CPU only, planning not evidence)

**Goal check.** Exp 99 tests the project goal (an argument, theory and evidence for choosing LLM judges with a proper score at evaluation time, not correlation) by asking whether picking an as-is judge by normalized ranked probability score (RPS) beats picking by Spearman or Pearson on human pairwise preferences with ties. This stage only sizes that test. It changes nothing in Exp 98, whose verdict stays INCONCLUSIVE.

**Method (and how it differs from the review's suggestion).** REVIEW_PRIMARY asked for a rerun of the frozen group bootstrap on the Exp 98 forecasts at k = 2, 4, 8 times the groups. The human vote counts that rerun needs are kept off Git on the Mac and are not reachable from here. So this plan uses the published Exp 98 cell statistics instead (`primary_results.json`: mean, 95% interval, p). It takes the standard error as (hi - lo) / 3.92 (normal approximation), scales it by 1/sqrt(k) for k times as many groups, and asks for the smallest k at which the raw two-sided p falls under alpha / m, where m is the Holm family size (1, 2 or 6; the weakest comparison needs raw p <= alpha / m at best). Each cell is also run at 75% and 50% of its observed effect, because the three weak cells were picked for follow-up and winner's-curse inflation is likely. The normal approximation is rough (the bootstrap intervals are skewed); treat k as a planning figure to within a factor of about 1.5.

Script: [`sample_size_plan.py`](sample_size_plan.py). Output: [`sample_size_plan.json`](sample_size_plan.json).

## Result: k = multiple of the Exp 98 group count needed (observed effect / 75% / 50%)

| Exp 98 cell | Effect (RPS skill points) | SE | k for raw p <= 0.025 (family of 2) | k for raw p <= 0.0083 (family of 6) |
|---|---|---|---|---|
| MT-Bench vs Pearson | +1.74 | 2.08 | 7.2 / 12.8 / 28.7 | 9.9 / 17.7 / 39.8 |
| MT-Bench vs Spearman | +2.53 | 2.74 | 5.9 / 10.4 / 23.5 | 8.1 / 14.5 / 32.5 |
| SummEval vs Pearson | +5.33 | 4.75 | 4.0 / 7.1 / 16.0 | 5.5 / 9.9 / 22.2 |
| SummEval vs Spearman | +32.43 | 11.04 | 1.0 / 1.0 / 2.3 | 1.0 / 1.4 / 3.2 |

The three cells that already passed Holm in Exp 98 (HelpSteer2 both, SummEval-Spearman) need about 1x. The weak MT-Bench-type cells need about 6x to 10x at the observed effect, 10x to 18x at 75%, and 23x to 40x at 50% of it.

## Decision: group count for Exp 99

- Exp 98's MT-Bench analysis had 64 source groups (80 questions, 16 in the pilot). Arena groups are single conversations (one battle, one vote), so a group is much smaller than a question with about 23 model pairs. The mapping from MT-Bench groups to Arena groups is therefore only a proxy: Arena has more independent groups per unit of information, but more noise per group.
- **Set 2,000 deduplicated Arena groups per stratum, three strata, 6,000 in total** (1,600 per stratum analysis, 400 per stratum pilot after the registered 20% pilot split). That is 25x the 64 MT-Bench analysis groups per stratum, which covers the weak MT-Bench cells down to roughly 75% of the observed effect for a family of 6 (k = 14.5 to 17.7) and the family of 2 up to about half the effect for Spearman. A true effect of half the observed size, or less, would still end INCONCLUSIVE; that is stated in the registration.
- The clean Arena pool is far larger than this (about 41,000 distinct prompts after the frozen filters), so the cap is cost, not data. 6,000 groups x 7 judges = 42,000 forecasts, an estimated 1.5 to 3 H200-hours at the Exp 98 rate (25,004 forecasts in about 49 minutes), under the 6 GPU-hour cap.
- This stage does not run, and was not meant to run, the group-bootstrap rerun on Exp 98 forecasts. If Brando wants it, the Mac run in REVIEW_PRIMARY next experiment 1 is still open.

## Stage 1b (added at QA, before any model output): power of the pooled design

QA found the three-strata plan (six Holm tests, each stratum 1,600 analysis groups) under-powered. The registered design is now **one pooled confirmatory set** of 4,800 analysis groups and **one Holm family of two** (Spearman, Pearson); the three random thirds are descriptive. [`power_pooled_1b.py`](power_pooled_1b.py) / [`power_pooled_1b.json`](power_pooled_1b.json) give normal-approximation power for the two Exp 98 MT-Bench cells with SE_new = SE_98 / sqrt(r x 4,800 / 64), where r is how much information one Arena group (one battle, one single vote) carries relative to one MT-Bench group (about 23 model pairs, several raters). r is **unknown**; the table covers r = 1, 0.2, 0.05. At the Exp 98 point estimates, power is 0.84 to 0.91 at r = 0.2 and only 0.27 to 0.33 at r = 0.05; at half the point estimate it is 0.27 to 0.33 at r = 0.2. **Power is therefore stated as unknown and plausibly low; an INCONCLUSIVE outcome is a likely, honest result, not a failure of the registration.** (The earlier text above that called 25x the MT-Bench groups per stratum sufficient assumed r near 1 and is superseded.)
