# Sensitivity to hardware batch size, 12-26-2026

**Doc link** [Numerical QA](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/142_calibrated_individual_judges_disjoint_replication_start_26Dec2026/BATCH_QA.md)

**TLDR** The first unpadded numerical check changed one modal grade among 84 selected predictions. Test the entire pipeline at batch size one before interpreting the registered results as insensitive to numerical details.

This is a post-outcome reproducibility check within Experiment 142. The primary results are known and unchanged. Do not replace them or count this check as new evidence. Rerun predict142.py with identical software, device, weights and examples, changing only the hardware batch argument to one. Unlike check_batch.py the full rerun retains explicit masks and position IDs. Check all original metadata including weight hashes. Summarize changes in modal rating and probability vector (total variation distance) over all 900 cases per model. Run the original lock and scoring commands into an independent directory with the same frozen human votes, calibration, selectors, bootstrap and decision thresholds. Report any changes in selections, estimated primary effects and decisions. A difference invalidates claims of exact invariance. This cannot identify which kernel or precision setting caused it.

## Observed numerical changes

The first [unpadded check](batch_check.json) compared 21 cases per judge. The full run with explicit masks then repeated all 3,600 forward passes with one item per tensor, including the 84 cases from the check. The [comparison](batch_one/comparison.json) uses every item, across development and test. Total variation distance is half the sum of absolute differences in the five conditional probabilities, from zero to one. Zero would indicate identical distributions.

| Checkpoint | Modal changes / 900 | Median distance | Largest distance |
|---|---:|---:|---:|
| Granite 3.3 2B | 7 | 0.00048 | 0.19982 |
| SmolLM2 1.7B | 22 | 0.01290 | 0.06455 |
| AFM 4.5B | 23 | 0.02141 | 0.09483 |
| Zephyr 7B | 7 | 0.00001 | 0.12734 |

All eight choices were unchanged despite 59 modal grade changes. On the same 500 held-out prompts the common calibrated forecast scored 0.16988 versus 0.17240 for the same 200-vote constant. Constant loss minus selected normalized ranked probability score (RPS) was +1.46 points [0.49, 2.40] relative to constant loss. Lower RPS is better. The conditional comparison again passed Holm over four tests (adjusted p = 0.0096) but missed the one-point lower-bound threshold. The 95% interval uses 10,000 paired held-out prompt resamples with both development arms fixed. In 2,000 descriptive joint resamples including refitting, the fraction with positive gain was 45.05%, versus 49.50% for the registered run. This variation limits claims about repeatability on new validation samples.

Use the [original commands](README.md) with hardware batch one for all four models and an independent output path for predictions. The saved forecasts, lock and scores under batch_one reproduce the numerical comparison without a GPU.

~~~sh
python3 analyze142.py lock --data "$DATA" --pred batch_one/predictions --out batch_one
python3 analyze142.py score --data "$DATA" --pred batch_one/predictions --out batch_one
python3 replay142.py --data "$DATA" --pred batch_one/predictions --lock batch_one/lock.json --scores batch_one/scores.json
python3 compare_batches.py | diff - batch_one/comparison.json
~~~

## Arithmetic in the stability check

An initial independent replay used a matrix product to calculate expected grades. Its aggregate Spearman choices disagreed with the registered program. The discrepancy came from the order of floating-point additions before assigning ranks to nearly equal bin means. Using the registered grade order in the independent implementation recovered all 2,000 stability draws' published counts, central ranges and medians for each run. The original scorer, outputs, decisions and statistical thresholds were unchanged.

As a paired numerical check, changing only the validation grade arithmetic before Spearman ranking changed 4 of 2,000 decisions in A and 6 in B with the registered forecasts. For the single-input forecasts it changed 10 and 5, respectively. See the [registered-batch receipt](stability_receipt.txt) and [single-input receipt](batch_one/stability_receipt.txt). The comparison concerns sensitivity of the simulation, not a new deployment test. The common point-estimate decisions survived both arithmetic implementations.

~~~sh
python3 verify_stability.py --data "$DATA"
python3 verify_stability.py --data "$DATA" --root batch_one
~~~
