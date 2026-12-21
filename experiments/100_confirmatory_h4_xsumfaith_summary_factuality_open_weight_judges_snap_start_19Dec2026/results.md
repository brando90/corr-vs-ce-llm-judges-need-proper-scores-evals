# Exp 100 results log (corr vs ce, XSumFaith summary factuality)

Freeze commit 26ab07b1ec57e612648ab6e6f79d2f9027eac5e9 (registered after independent review by Claude Opus 5.5; REVIEW_REGISTRATION.md). Exp 98 stays INCONCLUSIVE and is not pooled; Exp 99 (Arena) is a separate result.

## Stages 4-5 (12-21-2026): pilot, primary forecasts, registered analysis
- What it tests: on XSumFaith (a human says whether a model-written summary of a BBC article is factual: 1 = not factual, 2 = factual; hallucination-flagged subset, about 10% "factual"), does choosing an LLM judge by RPS (ranked probability score, a proper score) give lower held-out regret than choosing by Spearman or Pearson correlation?
- Run: pilot 364 summaries x 7 judges (PILOT_PASSED_non_dominant_pooled), primary 1,494 summaries (396 articles) x 7 judges; about 0.44 GPU-hours on one SNAP GPU (Exp 100 cap 2; Exp 99 used about 2.9). n = 100 labeled tasks, 1,000 article-group bootstrap replicates x 50 splits, seed 20261411, one Holm family of two.
- **Verdict: CONFIRMED.** RPS selection beat Spearman selection by 53.0 RPS skill points (95% interval 25.7 to 93.2) and Pearson selection by 30.8 (14.5 to 54.4); Holm-adjusted p = 0.004 for both. Tables: `primary_analysis/`.
- Concrete case: RPS selector picked Qwen2.5-1.5B-Instruct in 62% of splits; correlation selectors picked spread-out judges (gemma-3-27b 24%, gemma-3-12b 21 to 22%, Llama 15%, Phi-3.5 3 to 13%).
- **Qualifier:** only Qwen2.5-1.5B is anywhere near the base rate; the in-sample base rate RPS is 0.094 and the best judge is 0.105 (Qwen-1.5B), so every judge is at or below the base rate; all are better than uniform (0.250) except Phi-3.5 (0.356). RPS mostly picks the judge whose forecasts lean to "not factual" (the 89% majority), which helps RPS and CE, not discrimination.
- Descriptive secondaries (cannot change the verdict): after per-judge intercept recalibration RPS still favors RPS selection (18.8 vs Spearman, 16.0 vs Pearson, p 0.002) but held-out AUC and Spearman regret favor correlation selection (RPS minus correlation: AUC -2.7 and -2.9 points, Spearman -3.7 and -3.8). CE regret favors RPS (0.64, 0.42 nats); TVD regret too (4.0, 1.9).
- Unanimous-raters-only secondary (1,399 summaries kept): same direction, 68.7 (28.6 to 119.7) vs Spearman and 36.5 (16.7 to 68.3) vs Pearson.
- Power was stated as unknown in advance (0 to 1); the intervals are wide.
