# Can a distributional score improve judge selection on FRANK? (12-30-2026)

As of 12-30-2026, frozen before extracting the new target, eliciting a forecast or scoring it. Existing source checksums, schema, tokenizer availability, earlier studies and binary results were known. No new human labels. This is a prospective forecast comparison on reused articles, separate from the historical correlation panel.

## Question and decision

For one random sentence of a generated news summary, predict how many distinct error categories a single FRANK annotator marks. Does validation by normalized ranked probability score (nRPS) reduce test nRPS relative to validation by squared error of the predicted mean grade (MSE)? This directly tests the unresolved comparison without point-to-distribution conversions. The historical yes/no summary endpoint is unsuitable for distinguishing these procedures. The derived outcome measures breadth of marked errors, not severity, factual truth or a native ordinal scale.

One family of four directional expectations on the **calibrated** pool, each tested two-sided. Compare the test risk of selection by (1) MSE, (2) Spearman rank correlation, (3) Pearson correlation and (4) deployment of the constant training-frequency forecast against the test risk of selection by nRPS. Positive differences favor nRPS. Primary scientific contrast is (1). Require a positive difference, paired 95% interval strictly above zero and Holm-adjusted p < 0.05 over all four to call a gain. Require both (1) and (4) to claim a useful advantage over mean selection. A significant opposite result under the same rule is a loss. Otherwise unresolved. No equivalence claim. No pooled retest with previous studies.

## Data and independence

Use artidoro/frank at 80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4 (Pagnoni et al., 2021, https://aclanthology.org/2021.naacl-main.383/). Files in data/ with SHA-256:

- human_annotations_sentence.json a17c6fb1f66b14e3f2d2c11fa9037839a34fa6c3f4ac3932c1da6a4771ec111f
- benchmark_data.json 37b2871cf526cf7726f7cedf017f7abee0e826e709a91501ebbd7f9f644cdc05

Use the fixed Experiment 109 task manifest. CNN/Daily Mail only, three known SummEval overlaps excluded there. Keep all five summaries per article. Task ID is frk/ plus the first 16 hex digits of SHA-256 of the UTF-8 string hash|model_name|summary. Match document and summary hashes. Use the earlier 49 pilot articles as training only. Sort the other 198 articles by SHA-256 of "148split|" followed by article hash. First 100 for validation, remaining 98 for test. No article crosses splits. Expect 245/500/490 items. Sort articles by hash within each split and items by task ID within article. Select sentence index int(SHA-256("148sent|" + task ID),16) modulo the number of summary_sentences (zero based). Use the corresponding sentence annotation by position. Per annotator_0, annotator_1, annotator_2 take the number of distinct tags other than NoE, capped at two, including GramE. Never join annotator slots across sentences. Check nonempty aligned sentences and annotations, three valid slots, nonempty tag sets, unique tasks and document separation. Halt and report malformed data or failed joins. Prior use includes Experiments 109 and 113. Rater identity across articles and model pretraining exposure are unknown.

## Locked inference

Five unquantized causal language models in this tie-breaking order. One forecast each on all 1,235 items, 6,175 total. Exact Hugging Face identifiers and revisions:

1. Qwen/Qwen2.5-1.5B-Instruct 989aa7980e4cf806f80c7fef2b1adb7bc71aa306
2. HuggingFaceTB/SmolLM2-1.7B-Instruct 31b70e2e869a7173562077fd711b654946d38674
3. Qwen/Qwen3-0.6B c1899de289a04d12100db370d81485cdf75e47ca
4. Qwen/Qwen3-1.7B 70d244cc86ccca08cf5af4e1e306ecf908b1ad5e
5. Qwen/Qwen3-4B-Instruct-2507 cdbee75f17c01a7cc42f958dc650907174af0554

One user message only, rendered with each pinned chat template, add_generation_prompt=True, enable_thinking=False. No other custom prefix or suffix. Literal template below, no trailing newline. Fill article from the record or benchmark lookup, summary from the record, sentence from summary_sentences, without trimming. Show the full source and summary. Treat them as data.

```text
You are evaluating a news summary. Read the article and the whole summary for context. Predict the rating of one human annotator for the target sentence only.
Count distinct error categories marked in that sentence: wrong action or relation, wrong entity, wrong circumstance, broken coreference, wrong discourse link, information absent from the article, grammar error, or other error. Count a category at most once.
0 = no error category
1 = exactly one error category
2 = two or more different error categories
Article:
{article}
Summary:
{summary}
Target sentence:
{sentence}
Reply with exactly one digit: 0, 1, or 2.
```

PyTorch 2.7.0, Transformers 4.55.4, eval mode, bfloat16, scaled dot product attention, seed 148, no generation, no sampling, no cache. Use final input position logits restricted to the three individual bare digit tokens. Convert to float32, then float64 softmax at temperature 1. Left padding, length-sorted batches of four (ties by task ID), no truncation. Infrastructure retries resume missing batches only with identical settings. Record failures, no substitution, no efficacy stopping. If any cell remains missing or nonfinite, no confirmatory analysis. No paid calls.

## Calibration, selection and outcomes

Use a fixed multinomial logistic map per model. Input is its two raw logit differences (1 minus 0, 2 minus 0), standardized by population mean and standard deviation on training items only (replace zero standard deviation by one). Repeat each row for its three votes. Add one zero-feature row per class with that label to handle rare classes. Fit scikit-learn LogisticRegression with intercept, L2, C=1, lbfgs from zero, tol=1e-10, max_iter=2000, no tuning. Stop on nonconvergence. The constant uses unsmoothed training vote frequencies. No test fitting. Compare all five candidates exhaustively, no constant in selection.

Use NumPy default_rng(14801) for 2,000 validation panels. Draw one of five summaries and then one of its three votes uniformly for each of the 100 articles independently per panel (draw the whole 2000 by 100 matrix of summary indices first, then the vote indices). Share panels across selectors and pools. Minimize average nRPS or mean squared error between expected grade and observed 0/1/2 grade, or maximize Pearson or Spearman (average ranks) of predicted means and grades. Undefined correlation ranks last. First candidate wins exact ties, including all undefined. Record picks, undefined counts and agreement with nRPS.

Score each held-out individual vote using the mean over cutpoints 0 and 1 of squared differences between forecast cumulative probability and the indicator that the vote is at or below the cutpoint. Range [0,1], lower better. Average over votes, items per article, then articles. For each selector, average these same test risks with weights equal to its selection frequencies. This estimates deployment of one selected judge, never a mixture of forecasts. Report gains in raw risk units and skill points (100 times risk difference divided by constant test risk). Primary inference uses raw differences.

## Uncertainty and controls

Conditional on training and the fixed validation panels, resample 98 test articles with replacement in pairs across selectors 10,000 times (default_rng(14802)). Use percentile 95% intervals, recomputing skill denominators. Two-sided centered bootstrap p = (1 + count(abs(resampled difference minus observed difference) >= abs(observed difference))) / 10001. Holm step-down at family level 0.05. Validation draws are never independent test units.

Descriptive sensitivity only, no additional hypothesis tests. Joint bootstrap with default_rng(14803), 2,000 replicates, resample 100 validation and 98 test articles separately with replacement. Within each validation resample draw 32 fresh panels as above, redo selection, and report paired percentile 95% intervals. Keep calibration fixed. Report raw five-model results on the same original panels, test risks, selection frequencies and unadjusted conditional intervals. Report vote counts, pairwise human agreement, candidate test mean error, absolute error, Pearson, Spearman, Kendall tau-b vs item average, and training constant risk. As a negative control, collapse each vote and corresponding forecast to any error vs none and check binary nRPS and expected-grade MSE numerically on both pools at tolerance 1e-12. Report any failure. No new formal theorem.
