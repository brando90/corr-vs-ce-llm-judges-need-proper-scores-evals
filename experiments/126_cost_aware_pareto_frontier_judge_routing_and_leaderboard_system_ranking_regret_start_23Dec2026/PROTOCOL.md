# Experiment 126 Protocol: Multi-System Leaderboard & Exogenous Cohort Calibration Audit (126A) and Compute-Matched 20%-Budget Fast-to-Flagship LLM Judge Cascade (126B)

- **Date:** 12-23-2026
- **Folder:** `experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/`
- **Budget:** Mac CPU (`$0.00` cash spend). Non-text exogenous cohort IDs stored in `data/exp126_cohort_ids.json`.

## Part A: Multi-System Leaderboard & Exogenous Cohort Calibration Audit
- **Benchmarks (`4` real LLM-output benchmarks, `n=100`, `80x5` cluster-disjoint outer bootstrap splits):**
  1. `FRANK CNN/DM F6` (`N=594`, `K=2`, `J=6`): 5 real summarization systems (`bart`, `bert_sum`, `bus`, `pgn`, `s2s`).
  2. `HelpSteer3-Preference F6` (`N=480`, `K=7`, `J=6`): 4 exogenous `domain x total_chars` cohorts (`general/stem x short/long`).
  3. `CodeSpec All-11` (`N=175`, `K=6`, `J=11`): 2 specification benchmark cohorts (`CodeSpec-A`, `CodeSpec-B`).
  4. `HelpSteer2 F6` (`N=480`, `K=5`, `J=6`): 4 strictly exogenous `response_slot x prompt_length` cohorts (`slot0/slot1 x short/long`, exact `240/240` prompt SHA-256 match).
- **Metrics:** Cohort mean-score RMSE reduction (`%` of scale `K-1`), cohort pass-rate RMSE reduction (pp, threshold `y >= ceil((K-1)/2)`), and pairwise cohort ordering accuracy difference (pp) for `Top-1 Proper` and `Simplex-J-Shrink` vs `Spearman`/`Pearson`.

## Part B: Compute-Matched 20%-Budget Two-Stage Fast-to-Flagship LLM Judge Cascade
- **Pools (`8` multi-tier pools, `n=100`, `80x5` cluster-disjoint splits):** `Exp 96` (`x4`, 7 OW -> 1 Flagship), `CodeSpec All-11` (7 OW/API -> 4 Frontier CLI), `HelpSteer2 F6`, `FRANK F6`, `HelpSteer3 F6` (3 lighter frontier -> 3 heavyweight frontier).
- **Routing:** On each split, select Stage-1 fast and Stage-2 flagship judges strictly on validation; route the top `floor(0.20 * M)` test items ranked by Stage-1 self-uncertainty $U_{\mathrm{RPS}}(q_{\text{fast},i})$ to the Stage-2 flagship judge.
- **Metrics:** Proper 20%-Cascade vs Spearman/Pearson 20%-Cascade (sp), within-Proper $U_{\mathrm{RPS}}$ vs exact `floor(0.20 * M) / M` random 20% routing (sp), and fraction of 100%-flagship gain recovered at 20% flagship budget.
