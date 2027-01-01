# Experiment 151 · Wikipedia aggression switch accounting · 01-01-2027

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/151_wikipedia_aggression_switch_decomposition_start_01Jan2027/results.md>

**TLDR:** The two selectors agreed on 16,358 of 20,000 validation panels. Gains on disagreements added 0.337939 skill points and losses removed 0.184738, leaving +0.153201. Reaching +1 with fixed test skills and mean squared error choices would require changing at least 4,375 normalized ranked probability score choices.

## What was measured

The input is the [published aggregate record](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/b84b1dbd6ed85987dbaf253bc6b695b32f5d3bf3/experiments/149_wikipedia_aggression_ordinal_selection_start_30Dec2026/results.json). Each panel contained the same 100 sampled validation comments and one vote per comment for both rules. Each selector searched all four frozen, individually calibrated judges, using normalized ranked probability score (nRPS) or squared error of the expected grade (MSE). Test risk was nRPS for both selectors, averaging the squared errors of cumulative probabilities at six thresholds against individual rating indicators, then averaging votes within comments and comments equally. Risk ranges from 0 to 1 and lower is better.

The estimand is nRPS-selected skill minus MSE-selected skill, averaged equally over the 20,000 overlapping panels. Skill is the percentage reduction in test nRPS from the constant fitted on the calibration comments. The constant has zero skill and the maximum is 100 points. The test set has 1,536 held-out Wikipedia Talk aggression comments and 19,617 votes. The test nRPS was 0.035412686 for the nRPS selector and 0.035472403 for the MSE selector, versus 0.038979456 for the constant. The original study removed exact revision and normalized text matches to the previously used toxicity release. The original test and validation comments were disjoint but their annotator pools overlapped. [Original study and scope](../149_wikipedia_aggression_ordinal_selection_start_30Dec2026/results.md)

## Verified paired counts

Rows show the nRPS choice and columns the MSE choice on the same panel. Both reconstructed marginals match the saved selector counts. The aggregate file permits a consistency check of the joint table, while replaying individual panel choices would require panel records. Of 3,642 disagreements, the nRPS choice had higher fixed test skill on 2,308 and lower skill on 1,334. The four skills were Qwen 10.509482, Llama 6.928289, Phi 8.683351 and SmolLM 1.521656.

| nRPS choice / MSE choice | Qwen | Llama | Phi | SmolLM | Row total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | 8,205 | 574 | 1,127 | 109 | 10,015 |
| Llama | 363 | 2,509 | 251 | 82 | 3,205 |
| Phi | 595 | 325 | 5,305 | 91 | 6,316 |
| SmolLM | 33 | 50 | 42 | 339 | 464 |
| Column total | 9,196 | 3,458 | 6,725 | 621 | 20,000 |

For each pair A and B, a switch B → A means MSE chose B and nRPS chose A. Its contribution is the panel count times (A skill − B skill), divided by 20,000. The reverse direction uses the opposite skill difference. Gross loss is shown as a positive magnitude. The signed net panel count is B → A minus A → B.

| A / B | B → A panels | A → B panels | A skill − B skill | B → A points | A → B points | Gross gain | Gross loss | Net B → A panels | Net points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen / Llama | 574 | 363 | +3.581193 | +0.102780 | −0.064999 | 0.102780 | 0.064999 | +211 | +0.037782 |
| Qwen / Phi | 1,127 | 595 | +1.826131 | +0.102902 | −0.054327 | 0.102902 | 0.054327 | +532 | +0.048575 |
| Qwen / SmolLM | 109 | 33 | +8.987826 | +0.048984 | −0.014830 | 0.048984 | 0.014830 | +76 | +0.034154 |
| Llama / Phi | 251 | 325 | −1.755062 | −0.022026 | +0.028520 | 0.028520 | 0.022026 | −74 | +0.006494 |
| Llama / SmolLM | 82 | 50 | +5.406633 | +0.022167 | −0.013517 | 0.022167 | 0.013517 | +32 | +0.008651 |
| Phi / SmolLM | 91 | 42 | +7.161695 | +0.032586 | −0.015040 | 0.032586 | 0.015040 | +49 | +0.017546 |
| Total | | | | | | **0.337939** | **0.184738** | | **+0.153201** |

With Q, L, P and S denoting the four fixed skills, the exact sum is

```text
[211(Q−L) + 532(Q−P) + 76(Q−S) − 74(L−P) + 32(L−S) + 49(P−S)] / 20,000
= 238867503120453351 / 1559178253222241200 skill points.
```

The fraction uses the serialized test risks and constant. It differs from the separately saved floating-point gain by 2.57 × 10⁻¹⁴ points. The independently saved judge skills recover the same gain within 4.0 × 10⁻¹⁶ points of that fraction. Agreement on 81.79% of panels gave no gain. The most frequent disagreement was Qwen versus Phi, with a fixed gap of 1.826 points and 595 switches in the unfavorable direction. Across all pairs, unfavorable switches erased about 55% of the favorable contributions.

## Minimum redistribution at fixed skills

Keep every MSE choice fixed. Count an edit when the nRPS winner on a panel is reassigned to another roster judge. The greatest improvement per panel comes from Qwen, the highest-skill judge on this test. Start with the nRPS choices with the largest available improvement. The [exact witness table](diagnostic.json) preserves all four MSE marginals and uses the following reallocations.

| Original nRPS choice | Replacement | Edits | Improvement per edited panel (skill points) |
| --- | --- | ---: | ---: |
| SmolLM | Qwen | 464 | 8.987826 |
| Llama | Qwen | 3,205 | 3.581193 |
| Phi | Qwen | 706 | 1.826131 |
| **Total** | | **4,375 (21.875%)** | |

At **4,374** edits the maximum gain is **+0.999975714**, and at **4,375** the witness gives **+1.000067020**. Reassigning every non-Qwen choice gives a ceiling of **+1.512296691**. If only the 3,642 originally discordant panels can be edited, the ceiling is **+0.426311225**, attained by editing all 1,832 improvable choices among them. The one-point target requires edits on panels where the selectors originally agreed.

The general pair identity and edit-budget bound are Lean-checked over integers. The scaled integers represent the exact serialized rational skills for this four-judge study. [Certificate.lean](Certificate.lean) checks `net_pair`, `best_replacement`, `budget_bound`, `wikipedia_fewer_fails`, `wikipedia_witness`, and `wikipedia_disagreements_ceiling`. The Python witness also checks cell availability and unchanged column counts. The unit suite's exhaustive synthetic assignments include never changing a winner, tied skills, and unreachable targets.

## Interpretation and uncertainty

Experiment 149's simultaneous 95% confidence interval stays **[−0.066, +0.388]**. It came from 3,999 paired bootstrap replicates with independent validation and test resampling at the comment level, all votes for a comment kept together, 256 selection panels redrawn per replicate, and Bonferroni adjustment across the two primary comparisons. Calibration stayed fixed. The 20,000 original panels overlap and use a shared test set. Treating them as independent experiments would give invalid uncertainty.

The allocations use test skills to describe an aggregate counterfactual. The record does not identify what validation rule could realize them, whether those changes are jointly attainable on overlapping panels, or how the skills transfer to new judges, annotators, or model-answer tasks. Page, author, near-duplicate and pretraining overlap remain unmeasured. There is no new test scoring or confirmatory inference. The prospective [Experiment 150 gate](../150_ordinal_model_answer_disjoint_pilot_start_31Dec2026/README.md) still requires an eligible label-free source with a locked roster and a passing independent pilot receipt.
