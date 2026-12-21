#!/usr/bin/env python3
"""Exp 108 numerical pre-check for averaged finite-N regret bound:
  integral_0^inf f(x) * x * pw(x) dx <= f_max * w^2 / (4 * N)
when 0 <= f(x) <= f_max and pw(x) <= exp(-2 N x^2 / w^2).
"""
import json, math
import numpy as np
from pathlib import Path
from scipy import integrate

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

cases = []
for N in [10, 25, 100, 400]:
    for w in [0.5, 1.0, 2.0]:
        for name, f, f_max in [
            ("uniform_[0,1]", lambda x: 1.0 if x <= 1.0 else 0.0, 1.0),
            ("exp_rate2", lambda x: 2.0 * math.exp(-2.0 * x), 2.0),
            ("half_normal_s0.5", lambda x: math.sqrt(2.0 / math.pi) / 0.5 * math.exp(-x * x / (2 * 0.25)), math.sqrt(2.0 / math.pi) / 0.5),
        ]:
            val, err = integrate.quad(lambda x: f(x) * x * math.exp(-2.0 * N * x * x / (w * w)), 0.0, np.inf)
            bound = f_max * (w ** 2) / (4.0 * N)
            assert val <= bound + 1e-12, f"Bound violated: {val} > {bound}"
            cases.append({"N": N, "w": w, "density": name, "integral": val, "bound": bound, "ratio": val / bound})

(OUT / "numerical_check.json").write_text(json.dumps({"passed": True, "n_cases": len(cases), "max_ratio": max(c["ratio"] for c in cases), "cases": cases[:12]}, indent=2))
print(f"Numerical pre-check PASSED on {len(cases)}/36 cases. Max integral/bound ratio = {max(c['ratio'] for c in cases):.6f} <= 1.0")
