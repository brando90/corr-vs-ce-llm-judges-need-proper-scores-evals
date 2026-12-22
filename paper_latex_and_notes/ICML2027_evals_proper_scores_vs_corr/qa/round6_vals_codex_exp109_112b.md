## Round 6 Light QA — 1 model, 1 stage

### Critical

- **Exp 109 primary execution remains bypassable.** `run_exp109.py:435–439,497` makes `--pilot-results` optional. I reproduced entry into analysis without it. `launch109.sh:40–43,88–100` also lacks registered-freeze verification and accepts a pilot status without validating its provenance.
- **GPU accounting still fails open.** `launch109.sh:70–85,114–124` charges an interrupted run without output only 60 seconds. A simulated ledger parsing failure restored the entire 5,400-second allowance. The failed GPU-process-query check now passes.

### Major

- **Vote provenance remains unresolved.** `PROTOCOL.md:13` acknowledges cross-sentence annotator linkage as an assumption. The 79/1,250 factuality reconstruction discrepancies remain unexplained.
- **Pre-freeze evidence remains incomplete.** Tokenizer input isolation is fixed, but `pilot/token_stats.json` and exact prior GPU-ledger reconciliation remain absent. `REGISTRATION.md:9–15` and `109_frank_preflight.tex:11` prematurely claim all seven findings resolved.

### Minor

- The Exp 112 appendix caption should distinguish Frontier-5’s 13.92% fallback from Frontier-6’s 11.11%.
- The supplement omits the completed Opus forecasts and Exp 112b sensitivity runner, limiting independent reproduction.

### Verified passes

| Check | Result |
|---|---|
| Exp 112b JSON, CSV, Markdown and both LaTeX sources | All four CSV rows and reported sensitivity estimates agree |
| Frozen Exp 112 files | Both SHA-256 hashes match commit `8f3d591` |
| Exp 109 tests | 5/5 passed |
| Exp 109 original findings | 3/7 fully resolved, 4 remain open |
| ICML PDF | 15 pages total, body ≤8, Impact 8, AI Disclosure 9, zero detected leaks |
| Paper numerical verifier | 219/219 passed |
| Anonymous supplement | 64 unique files, zero detected leaks, archive integrity passed in memory |

The Exp 109 readiness-failure decision, four-test secondary Holm corrections and inherited prompt caveat are resolved. No files were modified or GPU jobs launched.

**TLDR-end:** [corr-vs-ce: Round 6 Light QA] Exp 112b and submission checks pass. Exp 109 remains blocked from freezing and launching.

**VERDICT: NO-GO**