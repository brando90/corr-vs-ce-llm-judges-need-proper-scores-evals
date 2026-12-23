# Experiment 123: Crowd Validation Rater-Corruption Breakdown (123A) and Uncertainty-Gated Selective Human Escalation AURC (123B)

- **Date started:** `2026-12-23`
- **Status:** Exploratory deployment-robustness stress test (`$0.00` cash spend; Mac CPU).
- **Corpora:** All `7` strictly distinct primary multi-rater corpora (`Exp 94` Humicroedit, SBIC, DynaSent R1, DynaSent R2; `Exp 112b` HelpSteer2 F6; `Exp 113A` FRANK CNN/DM F6; `Exp 117` HelpSteer3-Preference F6; $n=100$, `80 × 5` cluster-disjoint splits).
- **Parts:**
  1. **123A (Crowd Validation Rater-Corruption Breakdown $\eta \in \{0.0, 0.10, 0.20, 0.30\}$):** Corrupt fraction $\eta$ of single validation votes under (i) `uniform_spammer`, (ii) `midpoint_clicker`, and (iii) `contrarian_flip` ($K-1-y$), while evaluating selected judges (`Top-1 Proper`, `Simplex-J-Shrink`, `Top-1 Spearman`, `Top-1 Pearson`) on 100% clean uncorrupted held-out test $p^*_i$ (scaled by clean test base-rate $\mathrm{nRPS}$ for denominator invariance across $\eta$).
  2. **123B (Uncertainty-Gated Selective Human Escalation AURC):** Rank test items by Lean-proved Bayes self-expected ordinal uncertainty $U_{\mathrm{RPS}}(q_i) = \frac{1}{K-1}\sum_{c<K-1} F_c(q_i)(1 - F_c(q_i))$ (`Exp 122A`) and escalate the top $\alpha \in \{0.0, 0.10, 0.20, 0.30, 0.40, 0.50\}$ most uncertain items to oracle human consensus $p^*_i$; report Selective Portfolio AURC Gain (sp), 20%-Escalation Portfolio Gain (sp), and Within-Judge Uncertainty-Ranking Gain vs random 20% escalation.
