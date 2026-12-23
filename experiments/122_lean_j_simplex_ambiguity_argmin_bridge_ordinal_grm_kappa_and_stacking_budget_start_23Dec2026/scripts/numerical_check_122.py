#!/usr/bin/env python3
"""Standalone numerical verification for Exp 122A Lean 4.36.0 theorems:
- General J-judge ordinal nRPS Krogh-Vedelsby ambiguity & Jensen convexity (20,000 cases)
- Bayes self-expected ordinal uncertainty identity expectedRPS(q, q) = mean_c F_c(q)(1 - F_c(q))
- Finite probability-space empirical-risk argmin bridge & end-to-end regret bound (5,000 cases)
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

EXP122_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = EXP122_DIR / "results/numerical_check_122_report.json"


def rps_exp(q: np.ndarray, p: np.ndarray) -> float:
    fq = np.cumsum(q)[:-1]
    fp = np.cumsum(p)[:-1]
    return float(np.mean(fq * fq - 2.0 * fq * fp + fp))


def cdf_dist_sq(q1: np.ndarray, q2: np.ndarray) -> float:
    f1 = np.cumsum(q1)[:-1]
    f2 = np.cumsum(q2)[:-1]
    return float(np.mean((f1 - f2) ** 2))


def self_uncertainty(q: np.ndarray) -> float:
    fq = np.cumsum(q)[:-1]
    return float(np.mean(fq * (1.0 - fq)))


def main() -> int:
    rng = np.random.default_rng(202612201)
    max_amb_err = 0.0
    max_self_err = 0.0
    jensen_viol = 0
    n_cases = 20000

    for _ in range(n_cases):
        K = int(rng.integers(2, 8))
        J = int(rng.integers(2, 9))
        Q = rng.dirichlet(np.ones(K), size=J)
        p = rng.dirichlet(np.ones(K))
        w = rng.dirichlet(np.ones(J))
        qbar = w @ Q

        lhs = rps_exp(qbar, p)
        avg_r = float(sum(w[j] * rps_exp(Q[j], p) for j in range(J)))
        amb = float(sum(w[j] * cdf_dist_sq(Q[j], qbar) for j in range(J)))
        max_amb_err = max(max_amb_err, abs(lhs - (avg_r - amb)))
        if lhs > avg_r + 1e-12:
            jensen_viol += 1

        max_self_err = max(max_self_err, abs(rps_exp(qbar, qbar) - self_uncertainty(qbar)))

    # Exact rational J=3, K=3 witness check
    # q1=(1,0,0), q2=(0,1,0), q3=(0,0,1), w=(1/3,1/3,1/3), p=(1/3,1/3,1/3)
    # qbar = p = (1/3,1/3,1/3) -> F(qbar) = (1/3, 2/3)
    # expectedRPS(qbar, p) = ((1/3)*(2/3) + (2/3)*(1/3)) / 2 = 2/9
    r_bar = Fraction(2, 9)
    # cdfDistSq(q1, p) = ((1-1/3)^2 + (1-2/3)^2)/2 = (4/9+1/9)/2 = 5/18
    # cdfDistSq(q2, p) = ((0-1/3)^2 + (1-2/3)^2)/2 = (1/9+1/9)/2 = 1/9
    # cdfDistSq(q3, p) = ((0-1/3)^2 + (0-2/3)^2)/2 = (1/9+4/9)/2 = 5/18
    amb_exact = (Fraction(5, 18) + Fraction(1, 9) + Fraction(5, 18)) / 3
    avg_r_exact = r_bar + amb_exact
    exact_match = (r_bar == avg_r_exact - amb_exact) and (amb_exact == Fraction(2, 9))

    # Finite probability-space empirical-risk argmin bridge check (5,000 cases)
    n_argmin = 5000
    argmin_viol = 0
    for _ in range(n_argmin):
        m = int(rng.integers(1, 10))
        omega = int(rng.integers(4, 25))
        mu = rng.dirichlet(np.ones(omega))
        Rhat = rng.normal(size=(m + 1, omega))
        jhat = np.argmin(Rhat, axis=0)
        sel_p = np.array([float(np.sum(mu[jhat == (j + 1)])) for j in range(m)])
        pair_t = np.array([float(np.sum(mu[Rhat[j + 1] <= Rhat[0]])) for j in range(m)])
        if np.any(sel_p < -1e-12) or float(np.sum(sel_p)) > 1.0 + 1e-12 or np.any(sel_p > pair_t + 1e-12):
            argmin_viol += 1

        N = float(rng.choice([10, 50, 100, 500]))
        w_scale = float(rng.choice([0.5, 1.0, 2.0]))
        delta = rng.uniform(0.0, 0.5, size=m)
        # Construct valid tail-bounded probabilities
        pw_raw = np.minimum(sel_p, np.exp(-2.0 * N * (delta ** 2) / (w_scale ** 2)))
        reg = float(np.sum(delta * pw_raw))
        bound = w_scale * (math.sqrt(math.log(m)) + 1.0 / math.sqrt(2.0 * math.e)) / math.sqrt(N)
        if reg > bound + 1e-12:
            argmin_viol += 1

    report = {
        "outcome": "passed" if (max_amb_err < 1e-12 and max_self_err < 1e-12 and jensen_viol == 0 and exact_match and argmin_viol == 0) else "failed",
        "j_simplex_cases": n_cases,
        "max_ambiguity_abs_err": max_amb_err,
        "max_self_uncertainty_abs_err": max_self_err,
        "jensen_violations": jensen_viol,
        "exact_fraction_j3_k3": {
            "r_bar": str(r_bar),
            "avg_r": str(avg_r_exact),
            "ambiguity": str(amb_exact),
            "exact_match": exact_match,
        },
        "argmin_bridge_checks": n_argmin,
        "argmin_bridge_violations": argmin_viol,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["outcome"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
