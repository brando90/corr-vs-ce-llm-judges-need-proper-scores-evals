# Exp 109 REGISTRATION (12-21-2026)

- **Experiment:** `109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026`
- **Authorization:** Explicit owner go from Brando Miranda on `12-21-2026 23:03 CST` (`"do them!"` quoting Exp 109 freeze & SNAP GPU run).
- **Dataset:** `artidoro/frank` @ `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4` (MIT), CNN/DM half excluding `3` SummEval-overlapping articles -> `247` articles / `1,235` summaries (`49` pilot / `245` summaries; `198` analysis / `990` summaries; `0.32 × 990 = 316.8 >= 150`).
- **Judges:** `pilot/model_pins.json` (7 pinned open-weight judges, byte-identical to Exp 98/99/100; Hub `last_modified` `2024-09-25` to `2025-12-10` vs FRANK `2021`).
- **Primary Holm Family (4 tests):** `{Spearman, Pearson} × {as-is, recalibrated}` (`H4-FRANK` + `H4-FRANK-recal`), `n = 100`, `B = 1,000 × 50` article-disjoint splits, `GATE_SEED = 20261490`, `PRIMARY_SEED = 20261491`.
- **Compute Cap:** `1.5` GPU-hours (`5,400` s) on empty SNAP GPUs (`pilot/launch109.sh`).
- **Pre-Freeze Review:** `REVIEW_REGISTRATION.md` (`vals-codex gpt-6.3-astra high`, `FREEZE-AFTER-FIXES`) + Round 6 Light QA (`qa/round6_vals_codex_exp109_112b.md`). Readiness-failure decision, 4-test secondary Holm families, tokenizer input isolation, required `--pilot-results` gate, fail-closed GPU ledger accounting, prompt caveat, and the 79/1,250 FRANK sentence-vs-summary `Factuality` edge-case audit (`results/frank_factuality_79_edge_cases_audit.json`: `61/79` `Counter.most_common(1)` tie-breaking + `18/79` upstream file disagreements; Exp 109 unaffected) are all resolved; **remaining SNAP-only pre-freeze items before locking `Freeze commit`:** (1) run `preflight_tokens109.py` on SNAP to generate `pilot/token_stats.json`, and (2) reconcile exact prior Exp 99/100 `gpu_ledger.tsv` totals on `skampere2`.
- **Live SNAP Launch Status (12-21-2026 23:28 CST):** `PENDING_FREEZE (BLOCKED ON SNAP CISCO VPN / whale.stanford.edu BANNER TIMEOUT; ZERO FORECASTS RUN)`. Direct Mac SSH through `whale.stanford.edu` timed out during banner exchange (`snap_reconnect.py` 60-minute backoff). Once Cisco VPN is connected (or directly on `skampere2`), complete tokenizer preflight + freeze commit, then launch:
  ```bash
  ssh brando9@skampere2.stanford.edu 'cd /lfs/skampere2/0/brando9/exp109 && STAGE=pilot REG_COMMIT=<40-char-freeze-sha> bash pilot/launch109.sh'
  ```

Freeze commit: `PENDING_SNAP_TOKENIZER_PREFLIGHT_AND_FREEZE`
