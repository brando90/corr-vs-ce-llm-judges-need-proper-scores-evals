# Experiment 148 and the ICML review edition · 12-30-2026

As of 12-30-2026, Light QA used **1 model, 1 stage**. Stanford Claude reached its five-hour limit before review. The approved Grok 4.7 High fallback performed one read-only review through the agent CLI. It found zero critical issues and three minor issues. All three were fixed and retested.

## Changes after review

1. The ranked README row now shows the joint interval alongside the conditional interval. The difference is test normalized ranked probability score (nRPS) for the mean squared error (MSE) choice minus test nRPS for the nRPS choice. A negative value favors MSE. The test risks in the [results](../../../experiments/148_frank_cnndm_ordinal_error_types_open_weight_start_30Dec2026/results.md) confirm the order.
2. The main text reports both correlation comparisons, including the conditional loss to Pearson. The paper checker now requires all four signed contrasts in that paragraph. Reconstructing the test risks independently from individual votes and archived choices also reproduced the conditional comparisons.
3. Preparation now validates every sentence and all three rater slots in each retained summary. A regression test rejects malformed annotations outside the selected sentence. The prompt and grade files were byte-identical to the original extraction. The pre-data plan, candidate pool, forecasts, labels and statistical decisions are unchanged.

## Deterministic checks

- All 20 experiment tests and 111 paper tests passed. The numerical verifier passed 819 of 819 checks. The individual-context verifier passed 145 checks. Deployment verification covered 13 rows, 53 signed gains and four Holm families.
- The full and review editions have 45 and 42 pages, respectively. Both have eight main-text pages including Impact and AI Disclosure. The builds had zero undefined references or overfull boxes. Both passed the body font audit. The 38-part technical report regenerated identically twice and has 51 pages.
- The [supplement receipt](../build_receipts/round24.json) and [independent scan](../build_receipts/round24_independent_scan.json) agree on all 472 members and the archive digest. Neither found an anonymity leak. In a fresh extraction, 16 synthetic tests passed. Reconstructing labels from the pinned public download and replaying the analysis against the archived forecasts reproduced results.json byte for byte, SHA-256 `0212e306c1c0159f64aa8e299b089e9772cc69e2211a30471bc2ed43c67784f9`.
- The paper keeps this study separate from the previous 14 correlation tests. The outcome derives from the number of error categories on reused articles. Only 38 of 1,470 test ratings had two or more categories. This limits what this pool can say about selection on a naturally ordinal task.
