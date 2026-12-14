#!/usr/bin/env python3
"""Exp 95 numerical checks (run before Lean): L1 x exp(-a x^2) <= 1/sqrt(2 e a); L2 Delta * exp(-2 N Delta^2 / w^2) <= w / (2 sqrt(e N));
L3 integral_0^inf x exp(-a x^2) dx = 1/(2a), so E_f[Delta P(wrong)] <= f_max w^2 / (4N); L4 simulation against the bounds."""
import json, math
import numpy as np
from scipy.integrate import quad
rng = np.random.default_rng(95); out = {}
worst = -1
for _ in range(200000):
    a = 10 ** rng.uniform(-4, 4); x = 10 ** rng.uniform(-4, 4) * rng.random()
    worst = max(worst, x * math.exp(-a * x * x) * math.sqrt(2 * math.e * a))
for a in (0.01, 1.0, 7.3, 1e3):
    xs = 1 / math.sqrt(2 * a); worst = max(worst, xs * math.exp(-a * xs * xs) * math.sqrt(2 * math.e * a))
out["L1_max_ratio_lhs_over_rhs"] = worst
worst2 = -1
for _ in range(200000):
    N = int(rng.integers(1, 10000)); w = 10 ** rng.uniform(-2, 1); D = w * rng.random()
    worst2 = max(worst2, D * math.exp(-2 * N * D * D / w / w) / (w / (2 * math.sqrt(math.e * N))))
out["L2_max_ratio"] = worst2
errs = []
for a in (0.05, 0.5, 2.0, 40.0, 900.0):
    v, e = quad(lambda x: x * math.exp(-a * x * x), 0, np.inf); errs.append(abs(v - 1 / (2 * a)) * 2 * a)
out["L3_max_rel_err"] = max(errs)
sim = {}
for N in (16, 64, 256, 1024):
    regs = []
    for _ in range(4000):
        D = rng.uniform(0, 0.5); p = (1 + D) / 2
        s = (2 * rng.binomial(N, p) - N)
        wrong = s < 0 or (s == 0 and rng.random() < 0.5)
        regs.append(D * wrong)
    sim[N] = dict(mean_regret=float(np.mean(regs)), bound_fmax_w2_over_4N=2 * 4 / (4 * N), pointwise_bound=2 / (2 * math.sqrt(math.e * N)))
out["L4_simulation_w2_fmax2"] = sim
out["all_ok"] = bool(worst <= 1 + 1e-9 and worst2 <= 1 + 1e-9 and max(errs) < 1e-6 and all(v["mean_regret"] <= v["bound_fmax_w2_over_4N"] for v in sim.values()))
print(json.dumps(out, indent=1))
