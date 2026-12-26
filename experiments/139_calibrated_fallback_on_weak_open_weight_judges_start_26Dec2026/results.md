# When the fallback costs more than the selected judge (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/139_calibrated_fallback_on_weak_open_weight_judges_start_26Dec2026/results.md>

**Status** DONE · **Last updated** 12-26-2026 · [Google results document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

As of 12-26-2026, **the fallback made the wrong decision in all 55 FRANK draws where it rejected the selected judge.** It increased loss by 0.23 points of constant risk compared with always deploying the selected judge. The full policy still beat the constant on FRANK. On XSumFaith it had higher mean loss than the constant and the adjusted comparison was inconclusive.

These exploratory results reuse the same seven open-weight judges across three previously studied panels chosen for poor raw performance. The [protocol frozen before the new comparison](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/b3d70f6) leaves the historical outcomes unchanged. Arena has one vote per battle and is a separate diagnostic.

## What the fallback changes

For each of 2,000 draws we sampled one vote on each of 100 distinct validation items. We divided their source groups among five folds. On four folds we chose each judge's best calibration map and fitted the constant to vote frequencies. We predicted the remaining fold and pooled the excluded-fold predictions. The target selected the judge with the smallest normalized ranked probability score (RPS). It deployed that judge only when its validation loss was lower than the constant's by more than 1e−12. Otherwise it used the constant. Both were refitted on the same 100 votes.

Test RPS averages the squared cumulative probability error over nonterminal cutpoints against one recorded vote. It ranges from 0 to 1, lower better. We averaged votes within item, items equally and then draws. Always deploying uses the same selected and refitted judge, skipping only the comparison with the constant.

| Panel | With fallback | Always deploy | Always use constant | Judge deployed | Deployed and worse than constant | Fell back | Rejected a better judge |
|---|---:|---:|---:|---:|---:|---:|---:|
| XSumFaith | 0.09892 | 0.10044 | 0.09145 | 1,364 | 1,339 | 636 | 42 |
| FRANK | 0.23475 | 0.23417 | 0.25686 | 1,945 | 13 | 55 | 55 |
| Arena diagnostic | 0.23848 | 0.25158 | 0.23649 | 223 | 222 | 1,777 | 9 |

Counts refer to draws on one fixed test set per panel. The comparison within each draw uses the constant fitted to that draw's votes. XSumFaith selection still chose Qwen2.5-1.5B-Instruct in 1,563 draws and deployed it in 991. The fallback therefore did not eliminate this small model. FRANK deployed Llama-3.1-8B-Instruct in 1,516 draws and Qwen2.5-1.5B-Instruct in 415.

## Paired comparisons

Gain equals comparator test loss minus target test loss, multiplied by 100 and divided by mean constant loss. Positive favors RPS selection with calibration and fallback. A point is one percent of constant loss. Brackets give paired pointwise 95% intervals. Each cell ends with its Holm-adjusted p-value.

| Panel | Gain vs always deploying [95% interval], p | Gain vs always using constant [95% interval], p |
|---|---:|---:|
| XSumFaith | +1.65 [−1.52, 5.30], 1.0000 | −8.17 [−16.92, −0.67], 0.1980 |
| FRANK | −0.23 [−0.38, −0.07], 0.0368 | +8.61 [2.59, 14.78], 0.0462 |
| Arena diagnostic | +5.54 [4.83, 6.23], 0.0010 | −0.84 [−0.95, −0.73], 0.0010 |

The XSumFaith interval against the constant excludes zero before multiple-testing adjustment. Its adjusted result does not pass the 0.05 threshold. On FRANK, the full policy improved on the constant despite the harm from the fallback itself.

## Same calibration and fallback for every selector

All selectors exhaustively searched the same seven judges. Mean error minimizes squared error of expected grade. Spearman and Pearson maximize correlation of expected grade with the observed vote. Each cell gives the same target's gain over the named selector in points of constant loss, with 95% interval and adjusted p.

| Panel | Mean error | Spearman | Pearson |
|---|---:|---:|---:|
| XSumFaith | 0.00 [0.00, 0.00], 1.0000 | −3.53 [−9.12, 1.27], 0.7679 | +0.66 [−2.83, 3.73], 1.0000 |
| FRANK | 0.00 [0.00, 0.00], 1.0000 | +11.84 [7.75, 15.98], 0.0020 | +10.15 [7.90, 12.37], 0.0020 |
| Arena diagnostic | −0.024 [−0.030, −0.018], 0.0010 | −0.55 [−0.62, −0.47], 0.0010 | −0.49 [−0.56, −0.42], 0.0010 |

Mean error and RPS selected identically on both binary panels. None of the five XSumFaith comparisons passed adjustment. FRANK favored the RPS selector over both correlation rules. In the Arena diagnostic, all three alternatives and the constant had lower loss than the target. Arena's Spearman and Pearson rules deployed a judge in only 41 and 51 draws, respectively.

## Discrimination and event rates

The event is a factual vote for XSumFaith and FRANK or a right-side win on Arena. Area under the receiver operating characteristic curve (AUC) weights each item's positive and negative vote fractions, including same-item pairs. Ties get half credit. Higher is better on [0, 1] and a constant scores 0.5. Event error is the absolute difference in percentage points between predicted and observed test event rates, averaged over draws. Lower is better. Both measures are descriptive.

| Panel | Target AUC | Always deploy AUC | Target event error | Always deploy event error | Constant event error |
|---|---:|---:|---:|---:|---:|
| XSumFaith | 0.637 | 0.696 | 2.21 | 1.94 | 2.42 |
| FRANK | 0.732 | 0.738 | 15.57 | 15.77 | 7.89 |
| Arena diagnostic | 0.508 | 0.574 | 4.48 | 10.28 | 4.05 |

Discrimination fell on all three panels with fallback. On FRANK, the target predicted a mean factual rate of 61.61% against 46.40% observed. Despite better individual forecast loss it missed the aggregate rate by more than the constant did.

## Raw forecast controls

These descriptive comparisons keep the target unchanged and choose the comparator by RPS on original forecasts. Positive gains again favor the target. Brackets give paired pointwise 95% intervals. The final column counts draws deploying a judge whose refit selected the identity map.

| Panel | Gain vs raw always deployed | Gain vs raw with fallback | Identity deployments |
|---|---:|---:|---:|
| XSumFaith | +14.49 [7.82, 22.68] | +3.78 [2.70, 4.83] | 35 |
| FRANK | +16.23 [13.43, 19.09] | +13.84 [11.46, 16.32] | 0 |
| Arena diagnostic | +22.01 [19.80, 24.18] | −0.70 [−0.80, −0.60] | 0 |

## Scope and uncertainty

| Panel | Validation groups, items and votes | Held-out groups, items and votes |
|---|---|---|
| XSumFaith | 198 articles, 747 summaries, 2,238 votes | 198 articles, 747 summaries, 2,235 votes |
| FRANK | 99 articles, 495 summaries, 1,485 votes | 99 articles, 495 summaries, 1,485 votes |
| Arena diagnostic | 2,400 prompts, battles and votes | 2,400 prompts, battles and votes |

For each judge we exhaustively crossed slopes 0.5, 1 and 2 with shifts −0.5, 0 and +0.5 on the cumulative logits, choosing the lowest validation-fold training loss. The held-out test groups played no role. The 100 votes served both selection and acceptance, which can favor a validation winner by chance. Forecasts were complete. Spearman selection ties numbered nine, five and zero on raw forecasts, and six, eight and two after calibration in table order. No map ties or undefined-selector fallbacks occurred.

We used 10,000 paired whole-test-group bootstrap resamples, preserving each item's group multiplicity. Percentile intervals condition on the one split and the same 2,000 validation draws. They omit variation over new splits, rosters and rating collection. Two-sided inclusive bootstrap tails used a plus-one correction. We adjusted ten multi-vote tests together and the five Arena diagnostics separately. A positive finding required positive gain and adjusted p below 0.05.

XSumFaith contains only hallucination-flagged summaries. FRANK links three annotator keys across sentences and counts grammar errors. Its inherited prompt mentions a single sentence even on longer summaries. It shares source articles with the frontier FRANK panel in Experiment 137. Single-vote Arena cannot measure within-item disagreement. These previously exposed panels cannot establish how often the rule helps in new settings.

Two runs on the authorized archive gave identical aggregate files. Seven [portable checks](test139.py) passed, including both correction families, failure counts and reported losses. The checks do not reconstruct restricted input rows.

[Full estimates](results139.json) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Reproduction](README.md) · [Analysis](run139.py)

**TLDR-end:** [corr-vs-ce: ICML 2027 readiness] The fallback raised loss on FRANK and left the XSumFaith policy below the constant in mean skill. Choosing a calibrated judge and deciding whether to deploy it have distinct consequences.
