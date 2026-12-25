# Experiment 128: Full Cost-Aware Fast$\to$Flagship Pareto Routing Curve & Within-Cluster Multi-Response Pairwise Preference Audit

**Date:** 25 Dec 2026 (`$0.00` cash spend, strict offline local readers)

## Components
- **Part 128A (`scripts/run_exp128.py`, `results/exp128a_pareto_per_pool.csv`):**
  Extends Exp 126B across the full flagship compute-budget Pareto frontier $\alpha \in \{0.0, 0.05, 0.10, 0.20, 0.30, 0.50, 1.0\}$ across all 8 multi-tier pools (`n=100`, `80x5` splits), comparing `Proper + U_RPS`, `Proper + Shannon Entropy`, `Proper + Least-Confidence`, `Proper + Exact Random`, `Spearman + U_RPS`, and `Pearson + U_RPS` by trapezoidal Area Under the Cost-Skill Curve (`AUCSC`).
- **Part 128B (`scripts/run_exp128.py`, `results/exp128b_within_cluster_per_pool.csv`):**
  Evaluates within-cluster (same prompt/article/task) pairwise human-preference accuracy, Best-of-$k$ human-score regret, conditional calibration RMSE, and held-out $\mathrm{nRPS}$ skill across all 3 strictly distinct Git-tracked multi-response benchmarks (`exp113a_frank_f6`, `exp112b_helpsteer2_f6`, `exp111_codespec_all11`).
