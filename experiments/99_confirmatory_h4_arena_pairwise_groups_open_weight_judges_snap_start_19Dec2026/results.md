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
