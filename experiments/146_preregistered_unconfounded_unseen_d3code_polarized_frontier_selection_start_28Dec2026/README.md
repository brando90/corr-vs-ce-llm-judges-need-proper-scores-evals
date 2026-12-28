# Experiment 146 — Preregistered Unconfounded Unseen D3CODE Polarized Frontier Judge Selection (`12-28-2026`)

**Main-goal alignment (Brando, 12-16-2026):** Tests the repository's evaluation-time proper-score judge-selection thesis on a strictly unseen, cross-culturally polarized, multi-annotator $K=5$ ordinal corpus (`D3CODE`, CC-BY-4.0) with 1-item-per-call untruncated frontier elicitation and `N_SPLITS=1,000` (eliminating `Exp 144`'s discrete Holm-4 floor), directly testing whether full-distribution `nRPS` beats correlation (`Spearman`, `Pearson`), `Expected-Grade MSE`, and a budget-matched `Constant` baseline.

## Summary
- **Corpus:** `google-research-datasets/D3code` (Davani et al., FAccT 2024 / `arXiv:2404.10857`, CC-BY-4.0, pinned commit `d3c12e9599b1f1ba7fc1e80a42079d6be6c6b6e9`, zero prior exposure in Exps 00–145).
- **Sample:** `300` category-proportional deduplicated unique-text items (`157` `social-group`, `113` `random`, `30` `moral`; `~10,000` individual `0..4` human votes across `4,309` raters in 21 countries; max text length $\le 618$ chars, `0%` truncation).
- **Roster:** `6` frontier judges across `3` companies (`openai__gpt-6.3-astra`, `openai__gpt-6.2-astra`, `anthropic__claude-opus-5-5`, `anthropic__claude-sonnet-5-5`, `google__gemini-4-carbon-low`, `google__gemini-4-neon-low`), elicited strictly 1 item per API call at `$0.00` cash spend via included subscriptions.
- **Protocol & Pre-Forecast Freeze:** See [`PROTOCOL.md`](PROTOCOL.md) and [`REGISTRATION.json`](REGISTRATION.json).
- **Results:** See [`RESULTS.md`](RESULTS.md) (written strictly post-elicitation).
