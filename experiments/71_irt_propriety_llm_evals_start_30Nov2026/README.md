# Experiment 71: is IRT, as used in LLM evaluation, improper like correlation?

**TLDR:** Pre-registered 11-30-2026. Item response theory (IRT) fit by maximum likelihood minimizes log loss, a strictly proper score. This experiment tests whether IRT's problems in LLM evaluation lie instead in (a) an affinely identified scale, (b) misspecification (the fit converges to the KL projection onto the IRT family, not the truth) and (c) validation by rank correlation, a ruler that can hide (b). Simulations with known truth, one public LLM response matrix (WILD, 65 models, 27 benchmarks) and Lean 4. Spend \$0.

Status: pre-registered, not yet run. Protocol and predictions: [`PROTOCOL.md`](PROTOCOL.md).
