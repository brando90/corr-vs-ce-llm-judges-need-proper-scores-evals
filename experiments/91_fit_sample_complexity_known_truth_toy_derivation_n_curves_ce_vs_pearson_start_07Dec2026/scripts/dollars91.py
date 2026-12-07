"""Experiment 91 dollars line: ratings and dollars to reach a target excess nRPS, from the toy fits (fits_exp91.csv) and the closed form.
Prices = Exp 41 assumptions (not measured here): crowd $0.05/rating (derived), expert $5/rating (assumed), researcher-month $30,000 (assumed).
N(eps) = (a / (eps - c))^(1/b) for eps > c; "never" if eps <= c (floor above target). The fitted floors are extrapolations; fits with rel_rmse > 0.10 are flagged.
Usage: python3 dollars91.py ../results/fits_exp91.csv ../results/dollars_exp91.csv   (Claude Code, claude-sonnet-5-5, CPU)"""
import sys, pandas as pd, numpy as np
f = pd.read_csv(sys.argv[1]); f = f[(f.metric == "nrps_excess") & f.method.isin(["ce_fit", "pearson_cal_logit", "pearson_cal_4bin"])]
rows = []
for eps in (0.01, 0.003, 0.001):
    for _, r in f.iterrows():
        if eps <= r.c: N = np.inf
        else: N = (r.a / (eps - r.c)) ** (1 / r.b)
        rows.append(dict(scenario=r.scenario, method=r.method, target_nrps_excess=eps, N_needed=N, crowd_usd=0.05 * N, expert_usd=5 * N,
                         crowd_in_researcher_months=0.05 * N / 30000, expert_in_researcher_months=5 * N / 30000, fit_ok=bool(r.rel_rmse <= 0.10)))
o = pd.DataFrame(rows); o.to_csv(sys.argv[2], index=False); print(o.round(4).to_string())
