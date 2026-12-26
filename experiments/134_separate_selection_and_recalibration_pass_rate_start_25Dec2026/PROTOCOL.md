# Separate judge selection and recalibration on three previously examined panels (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/PROTOCOL.md>

**TLDR:** Choose a judge on 100 ratings, fit its probabilities on another 100, and evaluate on disjoint test groups. Compare absolute skill, paired skill gains and pass-rate errors before and after fitting.

As of 12-25-2026, we know earlier results including Experiments 112, 113, 117, 132 and 133. This is a prespecified exploratory reanalysis. It cannot supply independent replication or change earlier verdicts. We use no new calls, no private human data and no test-skill eligibility filter.

## Panels, grouping and event definitions

| Source | Items and outer groups | Judges | Event counted as passing |
|---|---|---|---|
| HelpSteer2 helpfulness, Experiment 112 | 480 responses, 20 contiguous manifest blocks of 24, nested prompts | Five complete original judges, excluding Opus | Grade at least 3 of 0–4 |
| HelpSteer3 preferences, Experiment 117 | 480 pairs, 80 original elicitation batches of six distinct contexts | All six | Grade at least 4 of 0–6, favoring displayed B over A. Ties do not pass. Use the stored swap-adjusted counts. |
| FRANK summary factuality, Experiment 113A | 594 summaries, 198 articles of three summaries each | All six | Grade 1 of 0–1, factual under the original annotator rule |

FRANK uses the two original public source files. Recreate task identifiers, verify article and summary hashes, and count each annotator once. A non-NoE tag on any sentence makes the summary nonfactual for that annotator. Do not store raw texts or individual labels in Git. FRANK groups by source article. Correlation across articles sharing an elicitation call may remain.

Use the original judges in Experiments 133 and 113A. Require all inputs and validate joins. Preserve 12 missing forecasts in HelpSteer3 and 18 in FRANK as uniform distributions. Renormalize predictions and constant forecasts and apply the Experiment 132B floor of one millionth. Record input hashes, exclusions, failures and ties.

## Randomization and choice

Use NumPy with seed 20261228 and separate deterministic streams by panel and phase. Run 2,000 paired allocations per panel on the complete data. Randomly permute the distinct groups, assigning the first 5, 17 or 34 respectively to selection, the same number of other groups to recalibration and all remaining groups to test. This leaves 10, 46 and 130 test groups respectively. Within each of the first two partitions sample 100 distinct items uniformly without replacement, then one observed vote uniformly per item. No group or prompt crosses partitions within an allocation. Repeated allocations reuse items.

Exhaustively select a judge by each criterion on the same selection votes. Minimize normalized ranked probability score (RPS), minimize squared error of the expected grade, maximize Spearman correlation or maximize Pearson correlation of expected grade and rating. Use average ranks, exclude constants from correlation, use all judges if undefined for all, and break ties within 1e-12 by shared uniform random priorities.

Keep the selected judge fixed. Report its original forecast and its forecast after fitting to the independent 100 recalibration votes. For each judge exhaustively minimize normalized RPS across slopes 0.5, 1 and 2 crossed with shifts −0.5, 0 and 0.5 on the cumulative logits. Use the same map at every cutpoint. Prefer identity then lexicographic order for exact ties. No test labels inform either step. Use the pooled validation rating distribution as a constant with equal budget, 100 votes before recalibration and 200 votes after.

## Outcomes and inference

Normalized RPS is the mean squared error of cumulative probabilities against an individual vote across nonterminal cutpoints, from 0 to 1, lower better. Average votes within test item, items equally, then allocations. Absolute skill is 100 times one minus the ratio of mean risk to mean constant risk. Paired gain uses comparator risk minus RPS-selected risk in points of that same reference. Higher favors proper selection. Separately report the absolute difference between the mean predicted probability of passing and the item-weighted observed vote fraction passing, in percentage points, computed within each allocation before averaging. Include the human and predicted pass rates and the constant error. Pass-rate comparisons are descriptive.

For each panel bootstrap the full number of whole source groups with replacement 1,000 times. Within each replicate repeat the complete procedure on 20 paired allocations of distinct represented groups. Selection and recalibration each still sample 100 distinct items from their own distinct groups. Test items carry their group's bootstrap multiplicity. Record and redraw any replicate with insufficient distinct groups for both budgets and at least one test group. Report the distribution of distinct test-group counts. This conditions on feasible samples and may be unstable on HelpSteer2 in particular. Recompute ratios on replicate means. Report pointwise paired percentile 95% intervals. Neither the allocations nor the bootstrap replicates are independent data.

The nine primary comparisons are post-recalibration risk gains against the other three selectors on each panel. Include any structural ties. Test zero paired gain by twice the smaller inclusive bootstrap tail with plus-one correction, capped at one. Apply Holm across all nine tests at 0.05. Require positive gain and adjusted p below 0.05 for a positive finding. All raw, absolute and pass-rate estimates are descriptive. Retain all nulls and reversals. Run twice, compare hashes and verify direct per-vote scoring and selection.
