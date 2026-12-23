# Experiment 109 Frozen Pre-Forecast Registration Pointer

- **Status:** `FROZEN` (0 Experiment 109 forecasts on disk or `/lfs` at freeze time)
- **Frozen UTC:** `2026-12-23T06:34:55Z`
- **Registration Commit (`REG_COMMIT`):** `c1f0f88cae8f9af0cd78fec073333c84f87c6a08`
- **GPU Budget Reconciliation:** Exps 99 (`10,738 s`) + 100 (`1,574 s`) = `12,312 s` (`3.420` GPU-h); `2.580` GPU-h remaining under `6.0` GPU-h series cap (`>= 1.500` GPU-h Exp 109 cap; PASS).
- **Token Preflight:** `pilot/token_stats.json` — `7/7` open-weight judges pass (`max_tokens <= 1,994 < 16,384`, `n_over_cap = 0`).
- **Verification:** `exp109_lib.verify_freeze(exp_dir, expected_commit="c1f0f88cae8f9af0cd78fec073333c84f87c6a08")` verified all `14` required frozen files.
