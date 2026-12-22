## Experiment 109 — Independent pre-freeze review

**1 model, 1 stage.** All four existing tests passed. Additional failure-path checks exposed three blockers.

### Blockers

1. **Primary execution bypasses the pilot gates.** `pilot/launch109.sh:27–31,77–101` accepts `STAGE=primary` without verifying a passing pilot, the registered freeze, or the required throughput projection. `run_exp109.py:405–429` likewise permits ungated primary analysis. Restore Experiment 100’s safeguards.
2. **Readiness failure incorrectly passes.** `run_exp109.py:384–389` treats a dominance-gate `readiness_failure` as a successful pilot. I reproduced this with constant synthetic forecasts. Require an explicit `NON-DOMINANT` result.
3. **GPU safeguards fail open.** `launch109.sh:57–74` selected a device when the compute-process query failed. An interrupted ledger entry with `START` but no `END` counted as zero seconds. Both defects undermine the empty-device requirement and cumulative 5,400-second cap.

### Major

- **Vote provenance remains unresolved.** Confirm that annotator identifiers persist across sentences within each summary. The manifest reports only 1,171/1,250 exact matches for its separate factuality reconstruction. This does not establish the claimed equivalence to the published definition.
- **Pre-freeze evidence is incomplete.** The reviewed checkout lacks `pilot/token_stats.json` and exact prior GPU-ledger reconciliation. `preflight_tokens109.py:23` also reads human counts through `build_items`, despite claiming otherwise. No labels enter the rendered judge prompt.
- **Secondary multiplicity differs from the draft.** `run_exp109.py:261–265` adjusts two tests each for cross-entropy and total variation distance, whereas draft §5 specifies four each.

### Minor

- The inherited prompt describes a one-sentence summary despite FRANK containing multi-sentence summaries. Document this limitation while preserving the registered prompt.

### Verified checks

| Check | Finding |
|---|---|
| Original draft | **PASS** — byte-identical to original commit `a3616a7` |
| SummEval exclusion | **PASS** — all three excluded IDs belong to Experiment 98, zero retained overlaps |
| Manifest | **PASS** — 247 articles, 1,235 unique tasks, five per article |
| Split | **PASS** — 49 pilot / 198 analysis articles, 245 / 990 summaries, zero shared article or document hashes |
| Feasibility | **PASS** — 316.8 ≥ 150, minimum 275 distinct pool tasks across the 1,000 registered bootstrap draws |
| Primary decision logic | **PASS** — four-test Holm family, REFUTED-first, REFUTED-but-dominated and as-is-only rules match draft §5 |
| Selection leakage | **PASS** — article-disjoint pool/test splits, recalibration fitted exclusively on the 100 sampled pool votes |
| Model pins | **PASS** — byte-identical to Experiments 98–100 |

The review used the local checkout and public manifest. Private raw-data reconstruction and live GPU execution were outside the verified scope. No files were modified.

**TLDR-end:** [Experiment 109: pre-freeze review] The statistical decision logic and split checks pass. The execution safeguards require correction before freezing.

**RECOMMENDATION: FREEZE-AFTER-FIXES**