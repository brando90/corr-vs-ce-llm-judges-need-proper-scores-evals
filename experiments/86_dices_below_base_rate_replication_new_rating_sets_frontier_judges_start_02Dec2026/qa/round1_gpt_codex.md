**Hold the full run.** Experiment 46’s results confirm that 4/5 judges on DICES-350 and 3/5 on DICES-990 had raw skill intervals entirely below zero. All seven also had top-1 agreement above 0.80. Experiment 86 currently allows a replication verdict with arbitrarily low agreement or incomplete forecasts.

| Decision | Vote | Reason or replacement |
|---|---|---|
| D1 | **KEEP** | The four datasets test transfer across related safety judgments and different scales. Limit the MHS conclusion to its 281 eligible comments and report a nominal Brier sensitivity because “Unclear” may express uncertainty. |
| D2 | **CHANGE** | Keep 3/5 judges and 3/4 datasets, but require the **same judge** to have both a raw skill interval wholly below zero and tie-aware top-1 agreement ≥0.80. Report the original skill-only count alongside it. |
| D3 | **KEEP** | The frozen requests contain 200 distinct texts per set and match the manifest hash. Treat intervals crossing zero as inconclusive about direction. |
| D4 | **KEEP** | Individual-rating normalized ranked probability score (nRPS), the cross-fitted marginal, and the secondary calibrator preserve Experiment 46 comparability. Binary nRPS gives the same skill ratio as Brier. |
| D5 | **KEEP** | Uniform fallback preserves the elicitation rule. Report valid-only results and implement the promised high-invalidity sensitivity. |

**Required fixes, most severe first** (paths within Experiment 86):

1. `scripts/analyze.py:64–72,96–107` silently overwrites duplicate IDs, accepts cells with only 20 items, and issues verdicts with missing judges. Require exactly one forecast per frozen request per judge, verify label IDs match, and return **incomplete** until all 4,000 forecasts reconcile.
2. `PROTOCOL.md:45–51` omits agreement from H1 and waives the repository’s multiplicity requirement. Freeze the joint rule above, retain Experiment 46’s unadjusted intervals for comparison, and add Holm-adjusted paired tests across the 20 primary judge–dataset comparisons for confirmatory claims.
3. `scripts/run_judges.py:80–92` checks spend before concurrent calls but charges afterward, and missing usage costs zero. Reserve a conservative maximum atomically before each attempt, including retries, and retain the reservation when billing is unknown.
4. `scripts/analyze.py:71,83,96–107` never flags cells above 10% invalidity or recomputes H1 without them. Use primary invalid rates, report omitted cells, and retain the three-qualifying-judge threshold.
5. `scripts/analyze.py:77,90` pools human ratings while judge risk and harm mass weight items equally. For H4 compare against mean per-item human harm mass. Keep the historical pooled marginal for D4 and add an equal-item marginal sensitivity where rating counts vary.

VERDICT: FIX-REQUIRED
