# When to deploy a judge after cross-validation (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/137_cross_validated_constant_fallback_start_26Dec2026/results.md>

**Status** DONE · **Last updated** 12-26-2026 · [Google results document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

As of 12-26-2026, **falling back to a constant prevented a large loss on Humicroedit and gave up the judge's ability to rank edits.** The calibrated judge selected by normalized ranked probability score (RPS) failed the validation comparison with the constant in every Humicroedit draw. It passed every time on the other three panels. With the same fallback available to all selectors, none of the 12 comparisons with mean error or correlation met the adjusted significance threshold.

This is an exploratory reanalysis of previously examined forecasts and ratings. The [protocol](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/2191b81) froze the rule before these outcomes were computed. Every result is conditional on one fixed split per panel.

## The deployment decision

Each of 2,000 draws uses one vote per item on 100 distinct validation items. In five folds of whole groups, we fit each judge's calibration map and the constant on four folds, then predict the remaining fold. All selectors search the same eligible judges using the resulting 100 out-of-fold forecasts. The target selects the judge with smallest RPS, then uses it only if its RPS is lower than the constant's by more than 1e−12. Otherwise it uses the constant. We refit the selected map and the constant on all 100 votes for deployment.

Normalized RPS is the average squared error of cumulative probabilities across nonterminal cutpoints against an individual vote. It ranges from 0 to 1, lower better. Average over observed test votes within item, items equally, then validation draws. The constant forecasts the rating frequencies in the 100 votes. Gain is comparator loss minus target loss, divided by mean constant test loss and multiplied by 100. Positive points favor the target. Brackets show paired pointwise 95% intervals. Each p-value is Holm-adjusted across all 20 planned tests.

| Panel | Draws deploying a judge out of 2,000 | Target loss | Always deploy selected judge | Constant loss | Gain vs always deploying [95% interval], p | Gain vs constant [95% interval], p |
|---|---:|---:|---:|---:|---:|---:|
| Humicroedit | 0 | 0.17716 | 0.25810 | 0.17716 | +45.69 [41.96, 49.60], 0.0040 | 0.00 [0.00, 0.00], 1.0000 |
| HelpSteer2 | 2000 | 0.14294 | 0.14294 | 0.17055 | 0.00 [0.00, 0.00], 1.0000 | +16.19 [8.72, 22.53], 0.0068 |
| HelpSteer3 | 2000 | 0.13566 | 0.13566 | 0.19999 | 0.00 [0.00, 0.00], 1.0000 | +32.17 [23.68, 39.51], 0.0040 |
| FRANK | 2000 | 0.16814 | 0.16814 | 0.25668 | 0.00 [0.00, 0.00], 1.0000 | +34.49 [27.23, 41.73], 0.0040 |

All four calibrated selectors would have deployed a worse forecast than the constant in every Humicroedit draw without fallback. The RPS selector chose Mistral-7B-Instruct-v0.3 in 1,909 draws and Llama-3.1-8B-Instruct in 91. Falling back rejected both. All seven candidates always refit to the edge of the available calibration grid, slope 0.5 and shift +0.5. A wider or different calibration family could change this outcome.

## Does the choice of selector matter once all can decline?

Here every selector has the same calibration and fallback. Each cell gives gain in points for RPS selection versus the named selector, a 95% interval and adjusted p. Mean error minimizes mean squared error of expected grade. Spearman and Pearson maximize correlation of expected grade with individual validation ratings.

| Panel | Mean error | Spearman | Pearson |
|---|---:|---:|---:|
| Humicroedit | 0.00 [0.00, 0.00], 1.0000 | 0.00 [0.00, 0.00], 1.0000 | 0.00 [0.00, 0.00], 1.0000 |
| HelpSteer2 | −0.11 [−0.44, 0.22], 1.0000 | +1.42 [0.22, 2.58], 0.2704 | +0.65 [0.11, 1.16], 0.2464 |
| HelpSteer3 | −0.12 [−0.28, 0.05], 1.0000 | +0.80 [0.23, 1.34], 0.1184 | +0.52 [0.13, 0.87], 0.1440 |
| FRANK | 0.00 [0.00, 0.00], 1.0000 | +0.02 [−0.25, 0.30], 1.0000 | +0.07 [−0.01, 0.16], 1.0000 |

A tie on Humicroedit reflects universal fallback. On binary FRANK, RPS and mean error selected the same judges in every draw. On HelpSteer2, switching from RPS to Spearman changed 1,045 deployment decisions. Of those changes, 99 lowered loss and 946 increased it. The fallback rejected a judge that would have beaten the constant in 12 Spearman draws and five Pearson draws. The other calibrated selectors retained every choice in the three frontier panels. These dependent counts describe the fixed test sample.

## Ranking and event rates

The area under the receiver operating characteristic curve (AUC) compares predicted event probabilities for positive and negative votes. Each item contributes its observed positive and negative fractions. Ties receive half credit, including constant predictions. Higher is better on [0, 1]. A constant scores 0.5. Event error is the absolute difference in percentage points between predicted and observed test event rates, computed before averaging over draws. Lower is better. These outcomes are descriptive.

| Panel and event | Target AUC | Always deploy AUC | Target event error | Always deploy event error | Constant event error |
|---|---:|---:|---:|---:|---:|
| Humicroedit, funniness ≥2 of 0–3 | 0.500 | 0.548 | 3.59 | 9.49 | 3.59 |
| HelpSteer2, helpfulness ≥3 of 0–4 | 0.754 | 0.754 | 4.09 | 4.09 | 3.38 |
| HelpSteer3, displayed B preferred, ≥4 of 0–6 | 0.851 | 0.851 | 5.58 | 5.58 | 4.05 |
| FRANK, factual, 1 of 0–1 | 0.830 | 0.830 | 3.46 | 3.46 | 7.96 |

On both HelpSteer panels the constant's mean event-rate error was smaller despite its higher individual-rating loss. On Humicroedit the constant reduced both errors but had no discrimination.

## The raw controls

For these descriptive comparisons the target still uses cross-validated calibration and fallback. The comparators choose by RPS on the original forecasts. The table gives gains over each raw comparator and pointwise 95% intervals in the same units. The final column counts target deployments that used the identity map.

| Panel | Gain vs raw always deployed | Gain vs raw with fallback | Identity map deployments |
|---|---:|---:|---:|
| Humicroedit | +61.12 [56.56, 65.96] | 0.00 [0.00, 0.00] | 0 |
| HelpSteer2 | +2.59 [−0.53, 6.54] | +2.83 [−0.18, 6.61] | 30 |
| HelpSteer3 | −0.40 [−0.64, −0.15] | −0.40 [−0.64, −0.15] | 1588 |
| FRANK | −0.36 [−1.66, 0.87] | −0.36 [−1.66, 0.87] | 417 |

The calibrated policy had slightly higher loss than raw selection on HelpSteer3. On HelpSteer2, raw RPS selection rejected a judge that would have beaten the constant in 32 draws. The calibrated target made neither type of deployment error on these fixed test groups. This does not establish an error rate on future data.

## Scope and verification

| Panel | Judges | Validation groups and items | Held-out groups and items | Held-out votes |
|---|---:|---|---|---:|
| Humicroedit | 7 | 515 headlines, 1,510 edits | 516 headlines, 1,514 edits | 7,655 |
| HelpSteer2 | 5 | 10 blocks, 240 responses | 10 blocks, 240 responses | 838 |
| HelpSteer3 | 6 | 40 batches, 240 pairs | 40 batches, 240 pairs | 720 |
| FRANK | 6 | 99 articles, 297 summaries | 99 articles, 297 summaries | 891 |

For each judge we exhaustively minimized RPS over the nine cumulative-logit maps combining slopes 0.5, 1 and 2 with shifts −0.5, 0 and +0.5. Out-of-fold forecasts share the same validation votes for selection and fallback, so the winner can still look too good on validation. There were no selection ties, map ties or undefined-selector fallbacks. HelpSteer2 excluded incomplete Opus. HelpSteer3 and FRANK retained 12 and 18 uniform missing-forecast replacements. HelpSteer3 ties count as nonpasses.

Intervals are paired percentiles from 10,000 whole-test-group bootstrap resamples. Each item keeps its group's multiplicity. Two-sided inclusive tail tests use a plus-one correction. A positive finding requires a positive gain with adjusted p below 0.05. Intervals condition on the split and the 2,000 validation draws. HelpSteer2 has only 10 test blocks. FRANK articles can share judge calls. The results cannot establish how often to trust the fallback on new rosters. This analysis covers one of the four previously studied weak open-weight panels. Its FRANK panel uses frontier forecasts.

[Full output](results137.json) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Reproduction](README.md) · [Source](run137.py) · [Tests](test137.py)

Two runs gave byte-identical output and all nine tests passed twice. The checks include direct scalar replay on every panel, fold isolation, tie handling, weighted discrimination and unequal-size group resampling.

**TLDR-end:** [corr-vs-ce: ICML 2027 readiness] The fallback protected forecast loss on one weak panel at the cost of all discrimination. These comparisons do not establish a preferred selector once every selector can fall back.
