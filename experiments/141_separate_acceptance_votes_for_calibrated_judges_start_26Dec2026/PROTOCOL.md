# Reserving human votes for a deployment decision (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/141_separate_acceptance_votes_for_calibrated_judges_start_26Dec2026/PROTOCOL.md>

**TLDR:** Does spending 40 of 100 validation votes on a separate deployment decision lower held-out loss enough to justify choosing and calibrating a judge with only 60 votes?

As of 12-26-2026, the results of Experiments 137 and 139 are known. This is a prespecified exploratory sensitivity to their reuse of validation votes for both selection and acceptance. All six multi-vote panels have prior exposure. No new forecasts, training, human observations or test-based exclusions. No Arena or Experiment 138 inputs. The historical decisions remain unchanged.

## Same test groups as Experiments 137 and 139

Use the frozen readers in [137](../137_cross_validated_constant_fallback_start_26Dec2026/run137.py) and [139](../139_calibrated_fallback_on_weak_open_weight_judges_start_26Dec2026/run139.py), with their input checks, eligibility, orientation and probability floors. Retain 12 uniform replacements on HelpSteer3 and 18 on frontier FRANK. Select among every eligible judge. The exploratory event measure uses the same grade cut as the earlier experiments.

| Panel and source | Judges | Validation groups | Held-out test groups | Test items | Event |
|---|---:|---:|---:|---:|---|
| Humicroedit 94 | 7 | 515 headlines | 516 headlines | 1,514 | Funniness ≥2 |
| HelpSteer2 112 | 5 | 10 blocks | 10 blocks | 240 | Helpfulness ≥3 |
| HelpSteer3 117 | 6 | 40 batches | 40 batches | 240 | Displayed B preferred, grade ≥4 |
| Frontier FRANK 113A | 6 | 99 articles | 99 articles | 297 | Factual |
| XSumFaith 100 | 7 | 198 articles | 198 articles | 747 | Factual |
| Open-weight FRANK 109 | 7 | 99 articles | 99 articles | 495 | Factual |

For each source number n, reproduce the split and test bootstrap streams using the first and third children of NumPy SeedSequence([20261231, n]), respectively. Permute sorted groups once, retaining the first floor of half for validation. All other groups remain held out. Verify the partition against the archived mask digests. Use separate streams spawned from [20261241, n] for sampling validation groups and items, votes and tie priorities, and grouped cross-validation folds.

## Same 100 votes for every policy

Run 2,000 paired draws. Randomly permute validation groups per draw. Assign the first floor of 60 percent of groups to fitting and selection and the remainder to acceptance. Uniformly sample 60 distinct items from the first part and 40 from the second without replacement. Redraw if either pool is too small or the first sample represents fewer than five groups. Count rejected draws. Keep all copies of an article, source headline or HelpSteer block in a single part. Sample one recorded vote per item uniformly. Share the union of these votes across policies. This group-first design changes the draw distribution from 137 and 139, so rerun the original rule on the identical union for a fair contrast.

Select by normalized ranked probability score (RPS). For either 60 or 100 items randomly permute represented groups and assign them modulo five to folds, independently for the two budgets. Fit each judge's map on four folds and forecast the excluded groups. Minimize RPS over the Experiment 137 cumulative-logit grid, slopes 0.5, 1 or 2 crossed with shifts −0.5, 0 or 0.5. Prefer identity then lexicographic order on exact ties. Pool the excluded-fold forecasts, choose the judge with lowest average RPS by exhaustive search, and break ties within 1e−12 using common uniform priorities. Refit its grid map using the same 60 or 100 votes. Each constant uses the corresponding observed frequencies with the same one-millionth probability floor.

1. **Separate acceptance, the target.** Choose and refit on the first 60 votes only. Score the fixed chosen map and the fixed 60-vote constant on the 40 items from disjoint groups. Deploy the judge if its average RPS is lower by more than 1e−12. Never refit or reselect it after seeing the 40 votes. If declined, deploy the constant derived from all 100 votes.
2. **Reused acceptance.** Recompute the calibrated fallback from Experiment 137 on the same 100 votes. Compare the winner's pooled out-of-fold RPS with that of constants fitted on the same training folds. Use the same improvement margin. If accepted, deploy the winner refitted on 100 votes. Otherwise deploy the pooled 100-vote constant.
3. **Always use the constant.** Use the same pooled 100-vote marginal.
4. **Always deploy the 60-vote choice.** Use the target's judge and map without consulting the 40 acceptance votes. This isolates the consequence of accepting or declining that choice.

## Evaluation and uncertainty

Normalized RPS averages squared cumulative probability errors over nonterminal cutpoints against one observed rating, on [0, 1], lower better. Average test losses over votes within each item, items equally, then draws. Skill equals 100 times the fraction of constant loss saved. Gain equals comparator loss minus target loss, divided by the mean loss of the 100-vote constant and multiplied by 100. Positive favors separate acceptance.

Report deployment counts, judge and grid selections, ties, cases where a deployed judge lost to the 100-vote constant and cases where a declined judge would have beaten it. Use 1e−12 tolerance for these per-draw loss comparisons. Compare final actions including maps and count how often a switch helps or harms the target. Record absolute test event-rate error in percentage points and area under the receiver operating characteristic curve (AUC), both descriptive. Use observed positive and negative vote fractions as item weights, including same-item pairs, with half credit for tied event predictions. A constant scores 0.5 when both classes occur. Missing classes give undefined AUC.

Draw 10,000 paired whole-test-group bootstrap resamples per panel. Keep item weight equal by preserving each group's multiplicity. Calculate intervals and unadjusted tails within each component. Export only panel summaries, including the constant risk on every panel. No resample vectors leave the archive. Join all six panels before applying Holm or making any decisions. Give pointwise percentile 95% intervals on loss, skill and paired gain using ratios of replicate means. Use two-sided inclusive bootstrap tails against zero with a plus-one correction, twice the smaller tail capped at one. Apply one Holm correction to all 18 comparisons, retaining ties and reversals. A positive finding needs positive gain and adjusted p below 0.05. Reproduce twice and check the aggregate output.

These estimates condition on the one fixed split and 2,000 validation draws per panel. The comparison changes the number of fitting votes as well as their reuse. It does not identify a pure effect of reuse or variation over new rosters. The two FRANK panels share articles, frontier FRANK articles can share judge calls, and XSumFaith covers flagged summaries only. No pooling across panels.
