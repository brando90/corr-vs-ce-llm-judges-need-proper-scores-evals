# Budget-matched baseline sensitivity (12-25-2026)

**Doc link** [Experiment 132C](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/BASELINE_PROTOCOL.md)

**TLDR** Does the Humicroedit judge selected by proper score improve on predicting the same distribution for every headline when both policies get just 100 votes?

As of 12-25-2026, after seeing A and B and before computing C, we add this post hoc sensitivity because A's constant reference uses every vote in the validation half. Reuse both A arms with the exact same source resamples, splits and sampled validation votes. Freeze all choices. Score the constant distribution of those 100 votes with Experiment 94 smoothing on the same test edits. Report its normalized ranked probability score and the proper-selected judge's loss minus this constant's loss, with 95% percentile intervals over the same 1,000 source bootstrap means of 50 splits. Positive means higher error for the selected judge. Report how often the constant has lower test loss as a descriptive fraction of dependent splits. Reproduce A's existing output exactly. No new hypothesis tests or changes to the four primary comparisons.
