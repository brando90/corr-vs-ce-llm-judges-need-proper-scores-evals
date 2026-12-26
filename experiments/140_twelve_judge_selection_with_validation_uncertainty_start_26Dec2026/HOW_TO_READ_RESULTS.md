# Reading Experiment 140, 12-26-2026

**Doc link** [Reading guide](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/140_twelve_judge_selection_with_validation_uncertainty_start_26Dec2026/HOW_TO_READ_RESULTS.md) · [Dated research update](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

**TLDR** Start with the [six registered contrasts](results.md#conditional-test-results). The raw judge chosen by normalized ranked probability score (RPS) outperformed the judges chosen by the other three rules on average, but lost to the constant. The last two comparisons ask whether a validation rule that permits falling back to the constant improves deployment.

## What one observation represents

One item is one complete assistant response to one distinct HelpSteer2 prompt, with at least two individual human helpfulness ratings on the ordered scale 0–4. Each model sees an independent context. [Experiment 138](../138_full_text_individual_judges_start_26Dec2026/PROTOCOL.md) documents the 2,000-byte length cap, exclusions for known earlier analyses, conditioning on the five digit tokens and model revisions. This public training split is used for evaluation here. There is no training or calibration in Experiment 140. No prompt spans partitions. The records do not identify raters across prompts. The same panel supplied Experiment 138, so the studies share sources of uncertainty.

Held-out numbers average over all observed votes within each of 400 test items and give each item equal weight. Selector scores use only 100 validation prompts. The 100 separate calibration prompts in the file are unused. For each validation draw the same one sampled vote per prompt is used across methods. The 2,000 fixed ballot draws repeat this operation on those same prompts.

## Choices and fallback

Every rule exhaustively searches all twelve raw models in [roster order](../138_full_text_individual_judges_start_26Dec2026/roster.json). There is no optimizer, starting point or hyperparameter search. The winner is best under that draw's empirical objective among the listed forecasts, with the lowest index breaking ties within 1e-12. A constant predictor has undefined correlation. Use a defined correlation when available and choose the first candidate if all are undefined.

| File name for policy | Selection criterion on validation |
|---|---|
| `rps` | Minimize normalized ranked probability score, which compares the predicted distribution with each sampled vote. |
| `mse` | Minimize mean squared error between the expected numeric rating and the vote. |
| `spearman` | Maximize rank correlation between expected rating and vote, using average ranks for ties. |
| `pearson` | Maximize linear correlation between expected rating and vote. |
| `constant` | Predict the distribution of the 100 sampled validation votes for every response. |
| `gated_*` | Apply the corresponding selector. Replace the winner with the constant if its validation RPS is greater than or equal to the constant's validation RPS. |

All forecasts use the same one-millionth probability floor and normalization. The fallback reuses the selection data. This can favor a judge that qualified by chance. Every deployment decision precedes test scoring.

## File map

| Artifact | Interpretation |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | Design, random streams, primary family and scope. |
| [lock.json](lock.json) | The `fixed` and `joint` records contain candidate indices in `selector_order`, fallback flags, and five validation rating counts per draw. Divide counts by 100, floor and normalize to obtain the constant. |
| [scores.json](scores.json) → `primary` | Six test contrasts. `p` is the nominal two-sided bootstrap probability. `holm_p` adjusts for the six registered comparisons together. A positive or negative support flag requires the specified direction and adjusted probability below 0.05. |
| `conditional` | Test means and pointwise percentile 95% intervals. The 10,000 paired test-prompt bootstrap samples keep the full validation lock fixed. |
| `fixed_draw_descriptive` | Frequencies and quantiles across 2,000 ballot draws with the original test set unchanged. |
| `joint_stability` | Frequencies and quantiles across 10,000 validation and test prompt resamples. Each copy of a repeated validation prompt carries the same sampled vote and its full multiplicity. |
| `draw_sha256` | Digests of aggregate policy losses for auditing on a matching numerical environment. Floating-point library changes may affect the final bits. |

In a name such as `pearson_minus_rps`, subtract the same held-out metric of the RPS-selected judge from that of the Pearson-selected judge. Positive loss differences favor the second policy. The descriptive fields `second_better`, `tie` and `second_harmed` give fractions of draws by sign of that loss difference. The threshold for a numerical tie is 1e-12. Choice agreement counts matching model indices. After fallback, two decisions to use the same constant count as agreement.

### Metrics

- `rps` is the average of four squared cumulative probability errors against the indicators of a vote at or below grades 0, 1, 2 and 3. It ranges from 0 to 1. Lower is better. The constant reference scored 0.18197 on the fixed-draw test analysis.
- `rps_points` is 100 times the paired RPS difference divided by the corresponding constant's RPS. In the conditional analysis this is a ratio of draw averages. The descriptive distributions use the ratio within each draw.
- `ce_nats` is individual-vote cross-entropy in natural-log units, lower is better. `tvd` is total variation distance, half the summed absolute discrepancy between the forecast and observed histogram. Zero is a match and one is the maximum. Sparse histograms limit its interpretation.
- `pass_rate` is the average predicted probability of a rating of 3 or 4. `pass_bias` subtracts the corresponding empirical human fraction. `abs_pass_bias` takes its absolute value after averaging items in each draw. Smaller absolute error is better. These fields are proportions.

## What the public audit can check

Run the independent [public verifier](verify_public.py) from this directory with Python 3.11 and NumPy 2.2.6.

```sh
python3 -B verify_public.py
```

The verifier uses the two locks, aggregate scores, analysis file hashes, model metadata and published forecasts. It imports neither analysis program and opens no individual vote files. It checks all 7,200 probability vectors and identifiers, the selection and fallback frequencies, prompt multiplicity digests, agreement tables, all six reported differences and Holm adjustment. It regenerates the shared test-prompt draws to check predicted pass-rate intervals and stability summaries independently of human labels.

For three raw selectors it reweights the public Experiment 138 test losses of the chosen models by the recorded choices. It checks the constant's RPS and cross-entropy using linear combinations of published constant loss summaries at different forecast distributions. One candidate selected by Spearman in four of the 2,000 fixed draws has no individual test loss in the earlier summary. The bounded score limits the resulting uncertainty in this cross-check to a range of 0.247068–0.249068 for Spearman selection. The archived mean is 0.247653.

The public audit verifies numerical consistency. Recreating the ballot draws, raw judge choices from votes, test RPS resamples and nominal tail probabilities independently requires the original human votes. A correct hash chain by itself cannot validate those computations.

## Complete replay

Use the three public NVIDIA HelpSteer2 files pinned by [prepare.py](../138_full_text_individual_judges_start_26Dec2026/prepare.py). Follow the original terms of use. Place the two top-level compressed files and the disagreements file under the source directory. Set `DATA` and `OUT` to separate fresh directories outside this checkout. From the Experiment 140 directory run

```sh
P=../138_full_text_individual_judges_start_26Dec2026
python3 -B "$P/prepare.py" --source "$SOURCE" --out "$DATA"
python3 -B "$P/partition.py" "$DATA"
python3 -B analyze.py lock --data "$DATA" --pred "$P/predictions" --out "$OUT"
cmp lock.json "$OUT/lock.json"
python3 -B analyze.py score --data "$DATA" --pred "$P/predictions" --out "$OUT"
cmp scores.json "$OUT/scores.json"
```

The registered lock digest is `7b6f32576412e3baa4ab3c528b692ae93c44d46ee75f999536f0cbeee6dbdd59`. The reported score digest is `b84d1e3f12e7907060b9d8dd3d583a7db6ccc369ebe1e40cb8bfd886d69bf2fa`. A byte difference calls for checking the file pins and numerical environment before interpreting any difference in results.
