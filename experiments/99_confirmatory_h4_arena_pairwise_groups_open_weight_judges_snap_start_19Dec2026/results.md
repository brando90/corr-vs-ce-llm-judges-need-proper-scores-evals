# Exp 99 results log (corr vs ce, Arena pairwise groups)

Repo: https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals. Exp 98 stays INCONCLUSIVE and is not pooled with anything here.

## Stage 1 (12-19-2026): CPU sample-size plan
- What it tests: how many Arena battles (groups) Exp 99 needs so that a true RPS-selection advantage like the weak Exp 98 MT-Bench cells could pass the Holm test.
- Result: weak MT-Bench cells need about 6x to 10x the Exp 98 groups at the observed effect, 10x to 18x at 75% of it, 23x to 40x at 50%. Set **2,000 groups per stratum, 3 strata**. A true effect at or below half the observed size stays INCONCLUSIVE.
- Method caveat: normal approximation from published Exp 98 intervals, a planning figure within about 1.5x. Commit af0aef1: https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/af0aef1

## Stage 2 (12-19-2026): lookups, manifest, registration candidate
- Gated release `lmsys/chatbot_arena_conversations` not downloadable with the machine's tokens (GatedRepoError); no terms accepted. Used ungated `lmarena-ai/arena-human-preference-140k` @ 6322995 (prompts CC-BY-4.0, outputs per provider terms).
- One human vote per battle; winners model_a / model_b / tie / both_bad (both_bad and tie both labelled "tie"). 135,634 rows, 43,949 after filters, 41,041 distinct prompts; 6,000 sampled = 3 strata x 2,000 (400 pilot + 1,600 analysis each).
- `MTB_INSTR` contains no MT-Bench-specific wording: reused byte for byte. Tokenizer-only preflight: all 7 judges pass, longest prompt 8,884 tokens (cap 16,384).
- 11 CPU tests pass. Commit aaba759 (candidate, nothing frozen, no model output): https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/aaba759

## Stage 3 (12-19-2026): independent review of the registration, fixes (before any model output)
- What it tests: whether the Exp 99 design and code would let a result be trusted. A second model (Claude Opus 5.5) reviewed the pre-QA registration (aaba759) and found 10 major issues. No forecast, GPU run or human-vote analysis exists yet.
- Biggest changes: one pooled confirmatory set (4,800 groups) with a Holm family of two instead of three thirds with six tests; power stated as unknown and plausibly low (an INCONCLUSIVE result is likely enough to be normal); real runs locked to the registered settings and hashes; cap ledger and throughput stop rule; vote-hash leak removed. Details: `REVIEW_REGISTRATION.md`, `PROTOCOL.md`.

## Stage 4-5 (12-20/21-2026): pilot, primary forecasts, registered analysis (freeze c4b901a040d4c38fc5fbe281ff4d085d71adb3d7)
- What it tests: on Chatbot Arena battles (prompt, two model replies, one human vote left / tie / right), does choosing an LLM judge by RPS (ranked probability score, a proper score) give lower held-out regret than choosing by Spearman or Pearson correlation with the human vote? Exp 98 (MT-Bench) was INCONCLUSIVE.
- Run: pilot 1,200 items x 7 judges (PILOT_PASSED_non_dominant_pooled), primary 4,800 items x 7 judges on one SNAP GPU, about 2.9 GPU-hours inside the 6-hour cap; the 7 pinned judges, no judge dropped. Analysis: n = 100 labeled tasks, 1,000 group-bootstrap replicates x 50 splits, seed 20261399, one Holm family of two.
- **Verdict: CONFIRMED.** RPS selection beat Spearman selection by 34.7 RPS skill points (95% interval 29.0 to 40.8) and Pearson selection by 32.8 (26.8 to 39.2); Holm-adjusted p = 0.004 for both. All three thirds agree (descriptive). Tables: `primary_analysis/PRIMARY_TABLE.md`, `primary_results.json`.
- Concrete case: the RPS selector picked Qwen2.5-1.5B-Instruct in 61% of splits and Llama-3.1-8B in 28%; correlation selectors picked gemma-3-12b-it (46% / 36%) or gemma-3-27b-it (about 30%). Raw full-split RPS: Qwen-1.5B 0.280, Llama 0.289, gemma-3-12b 0.378 (uniform reference 0.234).
- **Qualifier (must travel with the verdict):** every judge is at or below the base rate (lower RPS is better; uniform guess 0.234 is better than all seven judges). The RPS-selected judges are the ones whose forecasts stay nearest uniform (Qwen-1.5B Spearman -0.018), so "RPS picks a better judge" here means "picks the least harmful forecaster", not a judge that tracks human votes. Correlation picks the judge most correlated with the vote (gemma-3-12b, Spearman 0.253) but with poorly calibrated probabilities (CE 3.45). TVD regret goes the other way (correlation-selected judges have lower TVD; difference -9.2 / -8.1, descriptive). CE regret favors RPS selection (2.47 / 2.39 nats, descriptive).
- Named prediction check: Exp 98's MT-Bench disagreement between RPS-chosen and correlation-chosen judges reappears on Arena (Qwen-1.5B / Llama vs gemma-12b / 27b).
- Registered secondary, both_bad battles dropped (672 dropped, 4,260 items kept): same direction, RPS 28.1 (22.2 to 34.0) vs Spearman, 27.1 (21.1 to 33.0) vs Pearson, Holm p 0.004; `secondary_no_both_bad/`.
- Deviation note: launcher import bug worked around by a symlink in the venv (no frozen file changed; commit 0001817).
