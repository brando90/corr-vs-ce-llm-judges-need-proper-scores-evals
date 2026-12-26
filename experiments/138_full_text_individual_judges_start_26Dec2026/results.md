# Relative gains and absolute losses on individual HelpSteer2 prompts

**Status** Complete on 12-26-2026 · [Dated document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

**TLDR** Using individual human votes to choose the smaller ranked probability score (RPS) reduced test loss relative to both correlations and mean squared error. Every selected judge still had higher observed loss than a constant. The registered deployment criterion failed.

We collected 7,200 full-context forecasts from 12 small public checkpoints on 600 distinct prompts from the public HelpSteer2 training partition. We excluded previously identified prompts and responses. The corpus was used before. No claim about pretraining exposure, unseen corpora or frontier judges follows. The six fixed pairs share 400 held-out prompts with 1,415 human helpfulness votes. One ballot per prompt on 100 other prompts determined the choices, with no model fitting. A further 100 disjoint calibration prompts enter only the secondary analysis.

## Four registered comparisons

RPS is mean squared cumulative probability error at the four nonterminal grade cutoffs against individual votes, from zero to one, lower better. Equal weight per prompt and per pair. The last two effect columns use comparator loss minus RPS-selected loss. A point is 1% of constant risk. Positive favors selection by RPS. Pointwise percentile 95% intervals use 10,000 paired test-prompt resamples conditional on validation, shared across pairs. Two-sided tails with Holm adjustment across the four comparisons.

| Choice on validation | Held-out RPS | Loss difference [95% interval] | Points [95% interval] | Adjusted p |
|---|---:|---:|---:|---:|
| Proper score | 0.22026 | reference | reference | — |
| Spearman | 0.23723 | +0.01697 [+0.01240, +0.02153] | +9.44 [+6.57, +12.54] | 0.00080 |
| Pearson | 0.23520 | +0.01494 [+0.01125, +0.01867] | +8.30 [+6.31, +10.28] | 0.00080 |
| Mean squared error | 0.22698 | +0.00671 [+0.00485, +0.00854] | +3.73 [+2.65, +4.86] | 0.00080 |
| Constant | 0.17988 | -0.04038 [-0.04881, -0.03196] | -22.45 [-27.29, -17.66] | 0.00080 |

## Which models changed the choice?

Entries name the chosen model in each exhaustive two-judge search. The last two columns give observed test loss for that pair. No individual pair carries a separate inferential verdict.

| Pair | RPS | Spearman | Pearson | Mean squared error | RPS-selected loss | Constant loss |
|---|---|---|---|---|---:|---:|
| 00 / 01 | 00 | 00 | 00 | 00 | 0.26070 | 0.17988 |
| 02 / 03 | 03 | 03 | 03 | 03 | 0.22333 | 0.17988 |
| 04 / 05 | 05 | 04 | 04 | 04 | 0.20941 | 0.17988 |
| 06 / 07 | 06 | 07 | 07 | 07 | 0.19806 | 0.17988 |
| 08 / 09 | 08 | 08 | 09 | 08 | 0.22668 | 0.17988 |
| 10 / 11 | 11 | 10 | 11 | 11 | 0.20339 | 0.17988 |

The single forward pass predicts a rating digit, conditional on the next token being one of five bare digits. A low total probability on those tokens makes this interpretation fragile. All rows and models stayed in the comparisons, including low-mass predictions. One launcher failed before any prediction due to an import path. Retrying the unchanged model worked. The five GPU and seven CPU jobs used different hardware and two PyTorch versions. See the [run log](CKPT_corr-individual-judges.md).

| ID | Checkpoint | Minimum digit mass | Median | Below half out of 600 | Longest context, tokens |
|---|---|---:|---:|---:|---:|
| 00 | ibm-granite/granite-3.3-2b-instruct | 0.9139 | 0.99998 | 0 | 983 |
| 01 | stabilityai/stablelm-2-zephyr-1_6b | 0.007285 | 0.11912 | 596 | 895 |
| 02 | TinyLlama/TinyLlama-1.1B-Chat-v1.0 | 0.0009682 | 0.013163 | 600 | 976 |
| 03 | tiiuae/Falcon3-1B-Instruct | 0.003591 | 0.99994 | 2 | 996 |
| 04 | Qwen/Qwen3-0.6B | 0.9899 | 1 | 0 | 895 |
| 05 | allenai/OLMo-2-0425-1B-Instruct | 0.1646 | 0.97872 | 1 | 704 |
| 06 | HuggingFaceTB/SmolLM2-1.7B-Instruct | 0.2197 | 0.97017 | 2 | 950 |
| 07 | arcee-ai/AFM-4.5B | 0.9903 | 0.99994 | 0 | 880 |
| 08 | LiquidAI/LFM2-1.2B | 0.04531 | 0.9501 | 6 | 723 |
| 09 | HuggingFaceH4/zephyr-7b-beta | 0.4535 | 0.99225 | 1 | 979 |
| 10 | h2oai/h2o-danube3-500m-chat | 0.01738 | 0.38359 | 444 | 975 |
| 11 | microsoft/Phi-3-mini-4k-instruct | 1.303e-06 | 1.2347e-05 | 600 | 964 |

## Secondary diagnostics

The first budget uses 100 prompts with one vote each. The other uses two different ballots on each of 50 prompts. For recalibration we fit one of nine cumulative-logit transformations on 100 additional votes and use all 200 votes for the constant. For each rule the table gives test RPS, then mean cross-entropy in nats, total variation from sparse item vote histograms and absolute error in the predicted fraction of votes at least three in percentage points. Lower is better throughout. These are descriptive.

| Budget | Deployment | Rule | RPS | Nats | Total variation | Rate error |
|---|---|---|---:|---:|---:|---:|
| 100x1 | raw | Proper score | 0.22026 | 2.717 | 0.572 | 13.90 |
| 100x1 | raw | Spearman | 0.23723 | 2.904 | 0.628 | 16.07 |
| 100x1 | raw | Pearson | 0.23520 | 3.490 | 0.595 | 19.88 |
| 100x1 | raw | Mean squared error | 0.22698 | 2.968 | 0.612 | 15.17 |
| 100x1 | raw | Constant | 0.17988 | 1.439 | 0.497 | 0.86 |
| 100x1 | recalibrated | Proper score | 0.19370 | 1.738 | 0.513 | 8.81 |
| 100x1 | recalibrated | Spearman | 0.20012 | 1.833 | 0.533 | 12.71 |
| 100x1 | recalibrated | Pearson | 0.20696 | 2.073 | 0.520 | 15.84 |
| 100x1 | recalibrated | Mean squared error | 0.19550 | 1.814 | 0.524 | 12.06 |
| 100x1 | recalibrated | Constant | 0.17960 | 1.430 | 0.497 | 1.14 |
| 50x2 | raw | Proper score | 0.22026 | 2.717 | 0.572 | 13.90 |
| 50x2 | raw | Spearman | 0.22698 | 2.968 | 0.612 | 15.17 |
| 50x2 | raw | Pearson | 0.23520 | 3.490 | 0.595 | 19.88 |
| 50x2 | raw | Mean squared error | 0.22698 | 2.968 | 0.612 | 15.17 |
| 50x2 | raw | Constant | 0.18029 | 1.445 | 0.499 | 0.86 |
| 50x2 | recalibrated | Proper score | 0.19370 | 1.738 | 0.513 | 8.81 |
| 50x2 | recalibrated | Spearman | 0.19550 | 1.814 | 0.524 | 12.06 |
| 50x2 | recalibrated | Pearson | 0.20696 | 2.073 | 0.520 | 15.84 |
| 50x2 | recalibrated | Mean squared error | 0.19550 | 1.814 | 0.524 | 12.06 |
| 50x2 | recalibrated | Constant | 0.17968 | 1.430 | 0.497 | 1.14 |

Against Spearman, the validation rule predicted whether switching would save more than one point correctly for 5/6 pairs. Always predicting no material gain got 3/6.

Against Pearson, the validation rule predicted whether switching would save more than one point correctly for 5/6 pairs. Always predicting no material gain got 3/6.

## Audit

[Registration](PROTOCOL.md) at 6cdb300 preceded inference. The [validation decisions](lock.json) were committed at 1a4aad6 before test scoring. Both steps reproduced exactly. The [independent replay](replay.py) recalculated all 48 selections, 12 maps, 168 losses and four paired intervals from individual votes twice. See the [receipt](replay_receipt.json), [full results](scores.json) and [reading guide](HOW_TO_READ_RESULTS.md). No new human labels or metered calls were purchased.

**TLDR-end:** [HelpSteer2 selection] Choosing the less costly judge in a pair did not justify deploying it.
