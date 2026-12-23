# Experiment 109 Status (2026-12-23)

- **Stage:** Pre-forecast freeze **COMPLETE**; GPU execution **QUEUED / POLLING** in detached `tmux` session `exp109_frank` on `skampere2.stanford.edu`.
- **Preflight Verified:**
  - `artidoro/frank` pinned commit `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4` downloaded on `skampere2`, `task_manifest_sha256` exact match (`4a8923c268c130fe92755e8693066e321ca273dfc312f62670a39bce72e02376`).
  - `pilot/token_stats.json`: `7/7` open-weight judges pass (`max_tokens <= 1,994 < 16,384`, `n_over_cap = 0`, `every_label_has_a_candidate = true`).
  - Reconciled prior SNAP series GPU ledger (`PREFLIGHT_LEDGER_12-23-2026.md`): `Exp 99` (`10,738 s`) + `Exp 100` (`1,574 s`) = `12,312 s` (`3.420` GPU-h), leaving `2.580` GPU-h under the `6.000` GPU-h series cap (`>= 1.500` GPU-h Exp 109 cap; **PASS**).
- **Two-Step Pre-Forecast Git Freeze (`0` forecasts on disk or `/lfs` at freeze time):**
  - Commit 1 (`REG_COMMIT`): `c1f0f88cae8f9af0cd78fec073333c84f87c6a08`
  - Commit 2 (`POINTER_COMMIT`): `730a2a9a434bdd6a13d0f751838eecac9efbf006`
  - All `14/14` `REQUIRED_FROZEN_FILES` verified via `exp109_lib.verify_freeze`.
- **Execution Queue:** `driver_109.sh` passed `verify_freeze` inside `pilot/launch109.sh` and is polling every `120 s` (up to `6 h`) for the first empty H200 GPU (`<= 1,000 MiB` memory used and `0` compute apps; all 8/8 H200 GPUs on `skampere2` were occupied by other users' jobs at `24–122 GiB`). Once an empty GPU is acquired, `driver_109.sh` automatically runs `pilot` (`245` summaries × `7` judges) -> `analyze-pilot` -> if `PILOT_PASSED_non_dominant_pooled`, `primary` (`990` summaries × `7` judges) -> `analyze` (primary + `ignore_grame` + `unanimous`).
- **Paper Integrity:** Zero unexecuted `Exp 109` outcome claims are included in the ICML 2027 manuscript.
