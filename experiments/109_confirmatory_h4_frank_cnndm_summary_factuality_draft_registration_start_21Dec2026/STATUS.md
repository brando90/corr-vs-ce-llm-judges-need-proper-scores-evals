# Experiment 109 Status (2026-12-23)

- **Stage:** **`DONE — CONFIRMED` (`4/4` primary Holm tests pass at $p_{\mathrm{Holm}} = 0.0080$)**
- **Pre-Forecast Freeze:** `REG_COMMIT = c1f0f88cae8f9af0cd78fec073333c84f87c6a08`, `POINTER_COMMIT = 730a2a9a434bdd6a13d0f751838eecac9efbf006` (`14/14` hashes verified via `exp109_lib.verify_freeze`).
- **GPU Execution:** Completed `PRIMARY_ALL_DONE` on `skampere2.stanford.edu` (`07:12 PST`, `1,256 s = 0.349` GPU-h total under `1.500` GPU-h cap; `0` lingering GPU processes).
- **Headline Results (`results/primary_results.json`):** `as_is|spearman` `+21.24 [+12.64,+31.67]` sp, `as_is|pearson` `+12.15 [+4.96,+20.05]` sp, `recal|spearman` `+15.30 [+9.38,+22.30]` sp, `recal|pearson` `+7.84 [+3.85,+12.43]` sp (all $p_{\mathrm{Holm}} = 0.0080$). See `RESULTS.md`.
