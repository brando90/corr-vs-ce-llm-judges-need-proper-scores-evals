"""Experiment 91 Part B: refit L(N) = c + a N^-b on saved Exp 87 per-cell curves (20 cells = 4 sets x 5 judges; N = 8..512).
No model call. Fit rule as in analyze91.py (c in [0, 0.999 min L], a >= 0, b in [0, 3], relative-residual least squares, multi-start).
Cell-level bootstrap (resample the 20 cells, 2000x) for the median b and for the share of cells with a power-law fit (rel. RMSE <= 0.10, 0 < b < 3).
Usage: python3 partB91.py ../../87_*/results/scores_absolute.csv ../results
Harness: Claude Code (claude-sonnet-5-5), CPU; data: Exp 87 saved tables (their harness/judges are named per judge column)."""
import sys, json, numpy as np, pandas as pd
from scipy.optimize import least_squares

def fit(N, L):
    N = np.asarray(N, float); L = np.asarray(L, float); best = None
    for b0 in (0.2, 0.5, 1.0, 2.0):
        for cf in (0.0, 0.5, 0.9):
            c0 = cf * L.min(); a0 = max((L[0] - c0) * N[0] ** b0, 1e-9)
            r = least_squares(lambda p: (L - p[0] - p[1] * N ** (-p[2])) / L, [c0, a0, b0],
                              bounds=([0, 0, 0], [0.999 * L.min(), np.inf, 3.0]))
            if best is None or r.cost < best.cost: best = r
    c, a, b = best.x
    rmse = float(np.sqrt(np.mean(((L - c - a * N ** (-b)) / L) ** 2)))
    return c, a, b, rmse

d = pd.read_csv(sys.argv[1]); out = sys.argv[2]
rows = []
for (ds, ju, me), g in d[d.method.isin(["ce", "pearson", "pcal"])].groupby(["dataset", "judge", "method"]):
    g = g.sort_values("N")
    for mt in ("rps", "ce", "tvd"):
        c, a, b, r = fit(g.N, g[mt]); rows.append(dict(dataset=ds, judge=ju, method=me, metric=mt, c=c, a=a, b=b, rel_rmse=r,
                                                    L_N8=g[mt].iloc[0], L_N512=g[mt].iloc[-1], ok=bool(r <= 0.10 and 0 < b < 3)))
f = pd.DataFrame(rows); f.to_csv(f"{out}/partB_exp87_refits.csv", index=False)
rng = np.random.default_rng(20261207); summ = []
cells = f.groupby(["dataset", "judge"]).ngroups
for (me, mt), g in f.groupby(["method", "metric"]):
    v = g.b.values; ok = g.ok.values; fl = g.c.values / g.L_N512.values
    bs = [np.median(v[i]) for i in (rng.integers(0, len(v), len(v)) for _ in range(2000))]
    bo = [ok[i].mean() for i in (rng.integers(0, len(v), len(v)) for _ in range(2000))]
    bf = [np.median(fl[i]) for i in (rng.integers(0, len(v), len(v)) for _ in range(2000))]
    summ.append(dict(method=me, metric=mt, n_cells=len(v), median_b=float(np.median(v)), b_lo=float(np.percentile(bs, 2.5)), b_hi=float(np.percentile(bs, 97.5)),
                     share_power_law=float(ok.mean()), share_lo=float(np.percentile(bo, 2.5)), share_hi=float(np.percentile(bo, 97.5)),
                     median_floor_over_L512=float(np.median(fl)), floor_lo=float(np.percentile(bf, 2.5)), floor_hi=float(np.percentile(bf, 97.5)),
                     share_b_at_bound=float(np.mean((v < 0.01) | (v > 2.99)))))
s = pd.DataFrame(summ); s.to_csv(f"{out}/partB_exp87_summary.csv", index=False)
print(s.round(3).to_string())
