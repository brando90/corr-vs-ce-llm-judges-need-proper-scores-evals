# A shared choice after calibration, 12-26-2026

**Status** Complete · [Dated document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit) · [Registered protocol](PROTOCOL.md)

**TLDR** All four rules selected the same judge within each of two disjoint development samples. The winning judge changed between samples. Their shared choice reduced test loss by 1.48% versus a constant conditional on these samples. Across resampled development and test prompts that gain was positive only 49.5% of the time.

## Which decisions differed?

We obtained 3,600 full-context predictions for 900 public HelpSteer2 prompts excluded from Experiment 138. This is the same previously studied corpus and a subset of its roster. All four judges passed the prespecified median digit probability check of 0.8. The four low-mass individual rows below 0.5 remained in the analysis. Each arm fitted three-bin calibration maps on 100 votes, chose exhaustively on a separate 100 votes and held out the same 500 prompts with 1,701 individual helpfulness votes. Calibration uses only each judge's expected grade. This design does not test the value of the original distribution beyond the mean.

The normalized ranked probability score (RPS) averages squared cumulative errors at each of four grade cutoffs, from 0 to 1, lower better. The test loss is equally weighted per prompt. The 200-vote marginal is specific to each arm. The final column subtracts selected loss from constant loss and divides by constant loss in percentage points. Positive favors using the judge.

| Development arm | Granite 3.3 2B | SmolLM2 1.7B | AFM 4.5B | Zephyr 7B | Common choice | Constant | Points [95% interval] |
|---|---:|---:|---:|---:|---|---:|---:|
| A | 0.17303 | 0.17633 | 0.17214 | 0.17949 | AFM | 0.17192 | −0.13 [−1.18, 1.00] |
| B | 0.16755 | 0.17563 | 0.16872 | 0.17302 | Granite | 0.17288 | +3.08 [1.12, 4.98] |

No selection objective tied and no correlation was undefined. The selectors agreed on a unique winner in each arm. This does not establish equivalence of the rules.

## Registered comparisons on the 500 test prompts

Average arm losses equally. Compare each alternative to the RPS-selected forecast (0.16985). All four pointwise 95% intervals use 10,000 paired test-prompt bootstrap samples shared across both arms and policies. Adjust two-sided tests by Holm across four contrasts. These intervals condition on both development samples.

| Alternative | Test RPS | Alternative minus RPS choice [95% interval] | Points [95% interval] | Adjusted p |
|---|---:|---:|---:|---:|
| Spearman | 0.16985 | 0 [0, 0] | 0 [0, 0] | 1 |
| Pearson | 0.16985 | 0 [0, 0] | 0 [0, 0] | 1 |
| Mean squared error | 0.16985 | 0 [0, 0] | 0 [0, 0] | 1 |
| Constant | 0.17240 | +0.00255 [0.00072, 0.00438] | +1.48 [0.43, 2.49] | 0.0216 |

The conditional test against the constant passed. Its lower pointwise bound did not clear the one-point materiality margin. The constant was better for estimating the overall fraction of ratings at least 3. The selected judge's absolute error averaged 5.14 percentage points across arms against 2.25 for the constant. Mean individual cross-entropy was 1.407 versus 1.421 nats, and total variation from sparse item histograms was 0.486 versus 0.493. All three secondary errors are lower-is-better.

## What happens if the development data change?

With 2,000 joint resamples, refit each arm on resampled prompts in its original blocks, reselect and resample the common test prompts. Keep each sampled prompt's original ballot. Intervals below describe the simulated distribution. They do not have the interpretation of the conditional confidence intervals above.

| Alternative | RPS choice better | Equal | Worse | Central 95% of point differences |
|---|---:|---:|---:|---:|
| Spearman | 28.10% | 47.45% | 24.45% | [−2.19, 2.54] |
| Pearson | 26.30% | 52.90% | 20.80% | [−1.97, 2.56] |
| Mean squared error | 18.45% | 64.90% | 16.65% | [−1.86, 2.11] |
| Constant | 49.50% | 0% | 50.50% | [−4.18, 2.88] |

## Evidence

Registration 2485097 preceded prediction. Scoring code 9828c47 preceded lock 8640f37. Both lock and scoring reproduced byte for byte. The [independent implementation](replay142.py) reproduced the eight fits, eight decisions and the conditional comparisons twice at absolute tolerance 2e−11. A [separate verifier](verify_stability.py) reproduced the secondary joint resampling summaries on both runs. The [arithmetic audit](BATCH_QA.md) reports the sensitivity of Spearman ranks to floating-point summation. See [machine-readable estimates](scores.json), [reading guide](HOW_TO_READ_RESULTS.md) and [numerical sensitivity](BATCH_QA.md).

**TLDR-end:** [Calibrated judge selection] The observed gain over a constant was shared by all four criteria and was sensitive to development sampling.
