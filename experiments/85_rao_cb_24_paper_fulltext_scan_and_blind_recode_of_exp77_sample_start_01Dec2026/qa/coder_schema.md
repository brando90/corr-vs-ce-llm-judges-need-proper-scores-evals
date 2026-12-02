# Blind coding task (independent coder)

You code how papers validate an LLM-based judge against humans. Work only from the paper's own full text (the PDF at the given url, saved with curl -L then pdftotext -layout, or an HTML version). Do NOT open any file under /var/lib/agent/scratch/AT-3796/repo or any other audit of these papers. Do not guess from the abstract; if the full text cannot be opened say UNREADABLE.

For each paper return one JSON object with these fields:
- slot, key, title
- eligible: "yes" or "no", plus eligible_reason (one line). Eligible = the paper reports an empirical comparison of an LLM-based judge/evaluator/autorater (a model scoring or choosing between outputs) against human judgments on the same items. System-level-only comparisons (a leaderboard of models ranked by the judge vs a human leaderboard) are eligible with level="system". Papers that only use an LLM judge as a tool inside a pipeline, report no human comparison, or cite agreement from other work are "no".
- level: "item" | "system" | "both" | "n/a"
- judge_output_scale: "binary" | "nominal" | "ordinal" | "continuous" | "pairwise" | "mixed" | "n/a"
- human_target: "single_label" | "majority_or_consensus" | "mean_score" | "empirical_distribution" | "unclear" | "n/a"
- metrics_reported (judge vs human ONLY; ignore human-human agreement, downstream task accuracy of the model being judged, and training losses): a list drawn from
  ["correlation" (Pearson/Spearman/Kendall), "agreement_or_accuracy" (percent agreement, judge accuracy vs human label, win-rate match), "f1_precision_recall", "kappa_alpha_icc" (Cohen/Fleiss/weighted kappa, Krippendorff alpha, ICC, Gwet), "error_vs_human_scalar" (MAE/MSE/RMSE of a score vs a human score), "proper_score_item_level" (Brier, log loss / cross-entropy / NLL, RPS, CRPS of the judge's probability or distribution against human labels per item; a squared error between a judge probability and a 0/1 human label counts as Brier), "distribution_divergence" (KL/JSD/TVD/Wasserstein between judge and human distributions), "none"]
- proper_score_other_role: if a proper score or log-likelihood appears only as a training or selection loss, or on non-human targets, say so in one line, else "none". Never put it in metrics_reported.
- evidence: an object mapping each item of metrics_reported (and proper_score_other_role if any) to {"quote": a verbatim string of at most 250 characters copied from the text, "where": "table/section/page"}.
- notes: anything a careful reviewer needs (max 2 lines).

Be strict: a code needs a verbatim quote that shows the judge-vs-human metric. Search the full text, including appendices and tables, for the terms Brier, cross-entropy, log-likelihood, NLL, log loss, RPS, scoring rule, proper, KL, JSD, total variation before you say there is no proper score.

Write your result as a JSON list to the output path you are given (one object per paper) and reply with a 3-line summary only.
