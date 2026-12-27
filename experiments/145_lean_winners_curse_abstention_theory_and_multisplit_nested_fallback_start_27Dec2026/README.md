# Experiment 145: Lean 4.36.0 Winner's-Curse Constant-Abstention & Cluster-Concentration Theory (`145A`) + Multi-Split Unconditional Margin-Gate Evaluation (`145B`)

**Start date:** `12-27-2026`  
**Status:** Complete (`$0.00` cash spend; local Lean 4.36.0 + CPU)

## Purpose
Closes four structural gaps flagged across the four Round 20 independent reviews (`qa/round20/`):
1. **Winner's-curse mechanism (`B1`):** Formalizes in Lean 4.36.0 why zero-margin same-vote constant fallback (`Exp 137/139`) suffers pool-size-amplified false deployments ($1 - (1 - p)^J > p$).
2. **Margin-corrected abstention & sample-split tradeoff (`B1`, `Exp 141`):** Proves union-bounded false-deployment control ($\le \delta$), closed-form Hoeffding margin $\tau_n(J, \delta) = w\sqrt{\log(J/\delta)/(2n)}$, oracle excess-regret control relative to $\min(R_{\text{const}}, R_{\text{best}})$, and the exact algebraic condition $\alpha < \log(1/\delta)/\log(J/\delta)$ under which a full-$n$ union-bounded margin is strictly tighter than split-sample holdout acceptance.
3. **Cluster-effective sample size (`M2`/`M5`):** Formalizes Hoeffding concentration on $G$ independent clusters and proves the exact $n=100$ shared-label counterexample ($0.4 > e^{-2}$ while $G=1$ bound $e^{-1/50} > 0.4$ holds).
4. **Multi-split unconditional evaluation (`M1`/`M2`):** Evaluates `Always Deploy`, `Zero-Margin Same-Vote CV Gate`, `Cluster-SE Bonferroni Margin-Corrected Gate`, and `Sample-Split 60/40 Gate` over 100 independent outer cluster-disjoint splits × 5 draws = 500 unconditional draws/panel on a non-saturating 63-map 2-parameter cumulative-logit grid.

## Reproduce
```bash
python3 experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/scripts/numerical_check_145.py
python3 experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/scripts/run_exp145.py
```
