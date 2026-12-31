# Prospective feasibility protocol · 12-31-2026

**WIP.** This plan precedes any new measurements. The 12-31 assignment checks
dated records and synthetic fixtures offline. It does not open real labels,
score the final test, fit calibrators, choose model pins or authorize collection
or inference. A later dated lock must identify the actual source, rubric,
authorization, provenance and prior-exposure review, independent recruitment,
pre-frozen distributional roster and calibration specification before the
pilot. Retain the roster, even when some judges have nonpositive pilot skill.

## Design and endpoints

Use model answers with one native ordinal quality rubric (at least three ordered
grades). Freeze five partitions before looking at labels: calibration, pilot
selection, pilot evaluation, validation, and test, with the pilot comprising its
two partitions. The five named partitions are pairwise disjoint by answer,
prompt family, canonical rater identity and recruited rater pool. Canonicalize
paraphrases and template variants upstream and use stable cross-pool rater
identifiers. The manifest describes one assignment per answer and rater; repeated
assignments are invalid. Exposure and authorization are source-custodian
attestations. Calibration, pilot evaluation and test have at least two distinct
raters per answer. For both selection partitions assign one vote per answer,
prompt family and rater. Use exactly 100 validation votes, shared by both rules,
and at least 200 independent vote opportunities in pilot selection. The latter
allows a pilot estimate of variation across new 100-vote panels. All eligible
rows in the locked validation manifest form the single final selection panel.

Each judge forecasts the individual grade distribution. Freeze comparable
distribution-preserving calibration fits using the calibration partition only.
The constant is the empirical calibration distribution, giving equal weight to
families, then answers within family, then individual votes within answer.
At least three different judge families must have strictly positive observed
pilot evaluation skill versus this constant, with the same unit weights. This
is a point-estimate eligibility screen, with no new significance claims.
Retain missing or invalid slot counts. Any incomplete judge panel, invalid
forecast, split leak or failed calibration blocks the study.

On the shared validation panel exhaustively minimize either normalized ranked
probability score (nRPS) or expected-grade mean squared error (MSE), using the
same calibrated roster, votes and frozen roster order for ties. nRPS averages
squared differences of cumulative probabilities from an individual grade's
threshold indicators. Its range is 0–1, lower is better. Expected-grade MSE is
the squared difference of the forecast mean and the observed ordinal index
(0 through K−1), with range 0–(K−1)², lower is better. Final nRPS weights
families, answers and votes as above. Report both paired gains in skill points,
100 times (comparator test nRPS minus nRPS-selected judge test nRPS) divided by
the calibration constant's test nRPS. Positive favors nRPS selection. The
comparators are MSE selection and deploying the calibration constant. A zero
constant risk makes the relative gains undefined.

For the later final analysis condition on the one realized validation panel
and frozen calibration. Resample independent test blocks, formed by connecting
prompt families that share raters, using the same sampled blocks for both
contrasts. Keep each block's families, answers and individual votes together
and recompute weighted risks and the constant denominator. This design assumes
independent recruitment blocks drawn from the same target population. Use 3,999
paired bootstrap draws (seed 15002), Bonferroni two-sided simultaneous 95%
percentile intervals, and two-sided centered bootstrap tests of zero using
(1 + count of absolute deviations at least as large as observed) / 4,000.
Apply Holm adjustment across the two contrasts. Support requires an estimated
gain of at least +1 point over MSE and strictly positive gain over the constant,
with both simultaneous lower endpoints strictly positive and both Holm-adjusted
p-values below 0.05. A nondegenerate simultaneous upper bound below +1 counts
against material advantage. Report selection identities, both estimates and
intervals, the individual roster and constant risks, and any inconclusive
comparison. No further confirmatory endpoints.

## Registered offline power screen

The pilot selection receipt aggregates the ordered pair of winners across
4,000 draws (seed 15001), each drawing 100 pilot slots with replacement and using
those identical slots in both rules. This represents sampling new validation
votes from the pilot population. The draws overlap and supply a distribution
over selection choices. They are not independent pilots. The pilot evaluation
receipt supplies one vector of family-mean-loss sums per independent block,
including the constant. Use the pilot's paired block variation, including
variation of the constant denominator, to estimate standard errors at the
proposed test block count by a ratio linearization. Require at least 30 effective
blocks in both evaluation partitions, using squared total family count divided
by the sum of squared block sizes. Treat future blocks as exchangeable with
pilot blocks and require the planned test's effective-block fraction to be at
least the pilot's, so a more concentrated design cannot inherit its precision.

For each distinct winning pair, estimate two marginal normal-approximation
powers using the two-sided Bonferroni cutoff for two contrasts. Combine them
into a lower and upper bound on simultaneous power under those assumed
marginals using the intersection bounds, without assuming the contrasts are
independent. Average over the pilot selection frequencies. A same-judge pair
contributes zero to joint power. Report the disagreement ceiling. Treat observed
scales at or below 1e-12 skill points as uninformative for planning and
assign a conservative zero lower power to any affected contrast.

Require the lower planning bound to reach 80% at the proposed capacity for
both of these tasks:

1. Detect positive effects at a design alternative of +1 point over MSE and
   +1 over the constant.
2. Clear the full decision, including the observed +1 point threshold, at a
   design alternative of +2 over MSE and +1 over the constant.

Also report the full-decision calculation at the exact +1 boundary and a
pilot plug-in scenario using each pair's observed pilot effects. The +1
constant alternative is the sizing anchor for a positive effect. Effects
arbitrarily close to zero have no uniform 80% power guarantee. The fixed-effect
scenarios assign their stated gains to each distinct pair as planning
sensitivities. They are neither estimates of a population effect nor a
jointly specified generative model for all judge rankings. The plug-in scenario
shows what happens if actual pair effects resemble the pilot. This is an
approximation to the later bootstrap operating characteristics. The decision
uses the unrounded lower bounds. Fix the proposed capacity from an eligible
manifest and register the final lock before opening test labels. A missing
receipt, inadequate power or insufficient competent families leaves it blocked.
