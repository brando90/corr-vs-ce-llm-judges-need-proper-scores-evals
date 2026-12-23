# Experiment 118: Validation-Budget Scaling, Leak-Free Top-2 Proper Simplex Ensembling, and Paired Tier-Transition Synthesis

- **Date started:** `2026-12-23`
- **Status:** Exploratory / methodological synthesis on frozen local item-level forecast pools (`$0.00` cash spend; Mac CPU).
- **Pools evaluated in Parts A & B (`12` self-contained Git-tracked item-level pools across `6` dataset families):**
  1. `Exp 94` (4 open-weight 7-judge pools): `Humicroedit`, `SBIC`, `DynaSent R1`, `DynaSent R2`
  2. `Exp 96` (4 Codex-dominated mixed pools on `subset96`): `Humicroedit`, `SBIC`, `DynaSent R1`, `DynaSent R2`
  3. `Exp 112` & `Exp 112b`: `HelpSteer2` (`Frontier-5` and `Frontier-6`)
  4. `Exp 113A`: `FRANK CNN/DM` (`Frontier-6`)
  5. `Exp 117`: `HelpSteer3-Preference` ($K=7$, `Frontier-6`)
  *(Note: `Arena 140k` `Exp 114/114c` raw human labels are kept outside Git for privacy and are included in Part C via `meta_analysis_24sets_sensitivity.json`. If Experiment 109 `FRANK CNN/DM` Open-Weight-7 primary forecasts complete locally, Part C automatically incorporates the 3rd paired tier-transition row.)*

## Three Analyses

1. **Part A — Validation-Budget Scaling ($n \in \{25, 50, 100, 150, 200\}$):**
   Across strictly cluster-disjoint outer splits (`60` replicates × `5` splits = `300` splits per pool per budget, single-vote validation labels), evaluate:
   - Strictly validation-only 5-fold OOF diagnostic (`Exp 116` protocol, zero test access) accuracy vs. true held-out Spearman/Pearson selection gain ($r_{\mathrm{Pe}}, r_{\mathrm{Sp}}$, MAE in skill points, and single-split OOF standard deviation).
   - Minimax safety of `Always-Proper` selection across all `12` pools as $n$ varies from `25` to `200` (count of pools with 95% CI `< 0`, worst-case pool mean gain).
2. **Part B — Leak-Free Top-2 Proper Simplex Ensemble ($n = 100$):**
   On `80` replicates × `5` splits = `400` strictly cluster-disjoint splits per pool, form the parameter-free equal-weight simplex average of the top-2 validation judges selected purely by single-vote validation nRPS:
   $$\bar{q}_{\mathrm{Top2,Pr}}(x) = \tfrac{1}{2}\bigl(q_{\hat{j}_1}(x) + q_{\hat{j}_2}(x)\bigr).$$
   Compare held-out normalized RPS (skill points relative to validation base rate) against `Top-1 Proper`, `Top-1 Spearman`, `Top-1 Pearson`, `Top-2 Spearman Simplex Ensemble`, and `Top-2 Pearson Simplex Ensemble`.
3. **Part C — Paired Open-Weight-7 vs. Frontier-6 Tier-Transition Synthesis:**
   Compares exact verified selection gains on identical benchmarks evaluated under both Open-Weight-7 and Frontier-6 pools (`HelpSteer2`: Exp 98 vs. Exp 112b; `Arena 140k`: Exp 99 vs. Exp 114c; and `FRANK CNN/DM`: Exp 109 vs. Exp 113A when Exp 109 completes).

## Leakage & Integrity Guards (`tests/test_exp118_guards.py`)
- Strictly cluster-disjoint outer validation/test splits (`assert not (set(val_cl) & set(test_cl))`).
- Single-vote validation labels only; test evaluations use held-out cluster-disjoint test splits only.
- `Top-2 Proper` simplex ensemble uses strictly validation-selected indices $(\hat{j}_1, \hat{j}_2)$ with valid probability simplexes summing to `1.0` and zero test leakage.
