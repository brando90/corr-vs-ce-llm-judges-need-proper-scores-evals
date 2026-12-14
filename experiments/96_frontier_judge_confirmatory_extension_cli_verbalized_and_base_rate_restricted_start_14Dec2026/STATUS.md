# Exp 96 STATUS (updated 14 Dec 2026, 2:40 AM PST)

DONE
- PROTOCOL a34e7fd; subset 4 x 300 (seed 96) + scripts c5f68a8; plan QA (Cursor grok-4.5-high, GO-AFTER-FIXES), fixes in AMENDMENT_01 (38c9b76); AMENDMENT_02 (ed6b91f) fixed the primary pool as 7 open-weight + Codex before any output was opened.
- Codex gpt-6.3-astra (low effort) verbalized forecasts: 1200/1200 valid, 0 retries, 384,580 tokens (f372a75; raw outputs 1707be6).
- Part D (descriptive, base-rate-restricted, full DynaSent sets): results_partD_* (9b0a144).
- H4f primary (results_h4f_ow7_codex): INCONCLUSIVE vs Spearman and vs Pearson. Only Humicroedit is significant (+31.37 [9.50, 60.24] vs Spearman, p_Holm 0.008). Codex is the oracle-raw judge and both selectors pick it almost always (SBIC difference 0.00).
- Open-weight-only arm on the same subset (results_ow7_only_subset_p): INCONCLUSIVE; 2/4 sets significant (Humicroedit +82.96, SBIC +18.65); DynaSent R1 +4.29 [-1.69, 12.52] not significant at 300 items.

RUNNING: nothing for Exp 96. (Duplicate open-weight run started by run_h4f.sh was stopped and deleted; results_ow7_only_subset_p is the arm.)

NEXT: README write-up; results QA (Cursor); optional Gemini elicitation only if agy quota remains after the Exp 94 review (secondary only, AMENDMENT_02).
