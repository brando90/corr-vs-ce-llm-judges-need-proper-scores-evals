# Exp 109 REGISTRATION (12-21-2026)

- **Experiment:** `109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026`
- **Authorization:** Explicit owner go from Brando Miranda on `12-21-2026 23:03 CST` (`"do them!"` quoting Exp 109 freeze & SNAP GPU run).
- **Dataset:** `artidoro/frank` @ `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4` (MIT), CNN/DM half excluding `3` SummEval-overlapping articles -> `247` articles / `1,235` summaries (`49` pilot / `245` summaries; `198` analysis / `990` summaries; `0.32 × 990 = 316.8 >= 150`).
- **Judges:** `pilot/model_pins.json` (7 pinned open-weight judges, byte-identical to Exp 98/99/100; Hub `last_modified` `2024-09-25` to `2025-12-10` vs FRANK `2021`).
- **Primary Holm Family (4 tests):** `{Spearman, Pearson} × {as-is, recalibrated}` (`H4-FRANK` + `H4-FRANK-recal`), `n = 100`, `B = 1,000 × 50` article-disjoint splits, `GATE_SEED = 20261490`, `PRIMARY_SEED = 20261491`.
- **Compute Cap:** `1.5` GPU-hours (`5,400` s) on empty SNAP GPUs (`pilot/launch109.sh`).
- **Pre-Freeze Review:** `REVIEW_REGISTRATION.md` (opposite-family review).

Freeze commit: `PENDING`
