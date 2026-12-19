# Exp 98: confirmatory H4 on model-output grading sets (open-weight judges, SNAP)

**Goal check (12-16-2026).** Exp 98 tests the project goal (an argument, theory and evidence for choosing LLM judges with a proper score at evaluation time, not correlation) as evidence: it asks whether picking an as-is judge by normalized RPS gives lower held-out RPS regret than picking by Spearman or Pearson on three model-output grading sets; it selects among judges that are already trained and trains nothing, and RPS is only the ordinal proper score (cross-entropy and TVD accompany it).

Protocol: [PROTOCOL.md](PROTOCOL.md). Registration: [REGISTRATION.md](REGISTRATION.md). Status: primary run complete 12-17-2026, registered verdict INCONCLUSIVE (3 of 6 comparisons pass Holm 0.05); independent review 12-18-2026: PASS-WITH-FIXES ([REVIEW_PRIMARY.md](REVIEW_PRIMARY.md)). See the [pilot recovery log](CKPT_recovery.md) and [live ledger](results.md).

**Reference labels.** In the result tables, `pilot_pool_base_rate_in_sample` is the pooled human label distribution of the same tasks being scored (the analysis split in the primary), used as a constant forecast. It is in-sample, so it is an optimistic reference. The name was inherited from the pilot code and does not mean the pilot split. `uniform` is the equal-probability forecast.

**Reading the result.** Point estimates favored RPS in all six comparisons, but three of the six 95% intervals include zero. On HelpSteer2 and MT-Bench every judge is at or below the base rate, so the RPS gain there is "least-bad judge". See [results.md](results.md) for the secondary outcomes (the MT-Bench TVD reversal is significant) and the selector shares.
