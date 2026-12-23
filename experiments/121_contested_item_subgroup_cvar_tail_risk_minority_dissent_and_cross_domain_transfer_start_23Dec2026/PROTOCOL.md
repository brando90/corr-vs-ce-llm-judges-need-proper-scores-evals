# Experiment 121: Contested-Item Subgroup Selection Regret, Worst-Quintile $\mathrm{CVaR}_{0.20}$ Tail Risk, Minority-Dissent Detection, and Zero-Target-Label OOD Domain/System/Swap Transfer

- **Date started:** `2026-12-23`
- **Status:** Exploratory stress test (`$0.00` cash spend; Mac CPU).
- **Goal:** Directly addresses three high-priority Reviewer 2 and safety/deployment critiques:
  1. **Part A — Closing the H2 Selection Gap, $\mathrm{CVaR}_{0.20}$ Tail Safety, and Coarsened Binary Event Brier:**
     Across all `7` primary non-duplicated multi-rater benchmarks (`Exp 94` Humicroedit, SBIC, DynaSent R1, DynaSent R2; `Exp 112b` HelpSteer2 F6; `Exp 113A` FRANK CNN/DM F6; `Exp 117` HelpSteer3-Preference F6; $n=100$ unstratified single-vote validation labels, `80 × 5 = 400` cluster-disjoint splits):
     - Partition held-out test items into **Unanimous** ($\max_k h_{ik} = 1$) vs. **Contested / Split-Vote** ($\max_k h_{ik} < 1$) and evaluate held-out $\nRPS$ regret reduction on each subgroup (scaled by overall test base-rate $\nRPS$).
     - Evaluate **Worst-Quintile Tail Risk ($\mathrm{CVaR}_{0.20}$)**: mean item-level $\nRPS$ over the worst 20% of held-out test items (scaled by overall test base-rate $\nRPS$).
     - Evaluate **Coarsened Binary Event Brier Gain**: held-out binary Brier reduction on task-level binary class subsets (`SBIC` offensive/maybe, `FRANK` non-factual, `HelpSteer2` low-helpfulness, `HelpSteer3` side-A preferred, `Humicroedit` funny, `DynaSent` non-neutral).
  2. **Part B — Zero-Target-Label Out-of-Distribution (OOD) Selection Transfer:**
     Select a judge from $n = \min(100, |S_{\mathrm{source}}|)$ single human votes ONLY from source domain/round/position (`80` outer cluster-bootstrap replicates $\times$ `5` inner validation draws) and deploy as-is on 100% disjoint target (`6` transfers):
     - `DynaSent` (`Exp 94` OW-7): `R1 -> R2` and `R2 -> R1`.
     - `HelpSteer3-Preference` (`Exp 117` Frontier-6): leave-one-domain-out (`general`, `stem`; domains with $\ge 30$ target and $\ge 100$ source items) and position-swap transfer (`swap=False <-> swap=True`).
