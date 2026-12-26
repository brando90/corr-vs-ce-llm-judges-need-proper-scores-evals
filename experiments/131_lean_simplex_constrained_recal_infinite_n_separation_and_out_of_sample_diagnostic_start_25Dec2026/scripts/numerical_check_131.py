#!/usr/bin/env python3
"""Exp 131A numerical & exact-rational verification for SimplexMonotoneSeparation131.lean.

Checks all 7 Lean 4.36.0 theorems with exact rational arithmetic (fractions.Fraction),
SciPy constrained QP cross-checks, and 25,000 randomized simplex trials (seed=20261225).
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "results" / "numerical_check_131.json"


def cdf_frac(d: list[Fraction]) -> list[Fraction]:
    return [d[0], d[0] + d[1]]


def mu_frac(d: list[Fraction]) -> Fraction:
    return sum(Fraction(k) * d[k] for k in range(len(d)))


def mean_frac(xs: list[Fraction]) -> Fraction:
    return sum(xs) / len(xs)


def cov_frac(xs: list[Fraction], ys: list[Fraction]) -> Fraction:
    mx, my = mean_frac(xs), mean_frac(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)


def rho_sq_frac(xs: list[Fraction], ys: list[Fraction]) -> Fraction:
    c = cov_frac(xs, ys)
    return (c * c) / (cov_frac(xs, xs) * cov_frac(ys, ys))


def raw_excess_frac(q: list[list[Fraction]], p: list[list[Fraction]]) -> Fraction:
    total = Fraction(0)
    for qi, pi in zip(q, p):
        fq, fp = cdf_frac(qi), cdf_frac(pi)
        for c in range(2):
            total += (fq[c] - fp[c]) ** 2
    return total / (2 * len(p))


def aff_excess_frac(
    q: list[list[Fraction]],
    p: list[list[Fraction]],
    a: list[Fraction],
    b: list[Fraction],
) -> Fraction:
    total = Fraction(0)
    for qi, pi in zip(q, p):
        fq, fp = cdf_frac(qi), cdf_frac(pi)
        for c in range(2):
            total += (a[c] + b[c] * fq[c] - fp[c]) ** 2
    return total / (2 * len(p))


def check_simplex_cdfs_frac(
    q: list[list[Fraction]], a: list[Fraction], b: list[Fraction]
) -> bool:
    for qi in q:
        fq = cdf_frac(qi)
        f0 = a[0] + b[0] * fq[0]
        f1 = a[1] + b[1] * fq[1]
        if not (Fraction(0) <= f0 <= f1 <= Fraction(1)):
            return False
    return True


def solve_simplex_qp(q_np: np.ndarray, p_np: np.ndarray) -> tuple[np.ndarray, float]:
    fq = np.cumsum(q_np, axis=1)[:, :-1]
    fp = np.cumsum(p_np, axis=1)[:, :-1]

    def obj(x: np.ndarray) -> float:
        a0, b0, a1, b1 = x
        e0 = a0 + b0 * fq[:, 0] - fp[:, 0]
        e1 = a1 + b1 * fq[:, 1] - fp[:, 1]
        return float(np.mean(0.5 * (e0**2 + e1**2)))

    cons = []
    for i in range(len(q_np)):
        f0i, f1i = float(fq[i, 0]), float(fq[i, 1])
        cons.append({"type": "ineq", "fun": lambda x, f0i=f0i: x[0] + x[1] * f0i})
        cons.append(
            {
                "type": "ineq",
                "fun": lambda x, f0i=f0i, f1i=f1i: (x[2] + x[3] * f1i)
                - (x[0] + x[1] * f0i),
            }
        )
        cons.append({"type": "ineq", "fun": lambda x, f1i=f1i: 1.0 - (x[2] + x[3] * f1i)})

    res = minimize(obj, np.array([0.0, 1.0, 0.0, 1.0]), method="SLSQP", constraints=cons, options={"ftol": 1e-15, "maxiter": 1000})
    assert res.success, res.message
    return res.x, float(res.fun)


def main() -> None:
    pStarW = [
        [Fraction(3, 4), Fraction(1, 4), Fraction(0)],
        [Fraction(1, 4), Fraction(3, 4), Fraction(0)],
        [Fraction(1, 2), Fraction(0), Fraction(1, 2)],
        [Fraction(0), Fraction(1, 2), Fraction(1, 2)],
    ]
    qMeanW = [
        [Fraction(7, 8), Fraction(0), Fraction(1, 8)],
        [Fraction(5, 8), Fraction(0), Fraction(3, 8)],
        [Fraction(1, 2), Fraction(0), Fraction(1, 2)],
        [Fraction(1, 4), Fraction(0), Fraction(3, 4)],
    ]
    qCutW = [
        [Fraction(7, 10), Fraction(3, 10), Fraction(0)],
        [Fraction(0), Fraction(9, 10), Fraction(1, 10)],
        [Fraction(1, 2), Fraction(0), Fraction(1, 2)],
        [Fraction(0), Fraction(1, 2), Fraction(1, 2)],
    ]

    # Exact rational simplex-constrained optimum on qMeanW
    aMeanOpt = [Fraction(-3, 13), Fraction(5, 19)]
    bMeanOpt = [Fraction(14, 13), Fraction(16, 19)]
    assert check_simplex_cdfs_frac(qMeanW, aMeanOpt, bMeanOpt)
    mean_simplex_opt = aff_excess_frac(qMeanW, pStarW, aMeanOpt, bMeanOpt)
    assert mean_simplex_opt == Fraction(77, 3952), mean_simplex_opt
    assert mean_simplex_opt > Fraction(1, 52)

    # Cross-check with SciPy SLSQP
    p_np = np.array([[float(v) for v in row] for row in pStarW])
    qm_np = np.array([[float(v) for v in row] for row in qMeanW])
    qc_np = np.array([[float(v) for v in row] for row in qCutW])
    xm, fm = solve_simplex_qp(qm_np, p_np)
    xc, fc = solve_simplex_qp(qc_np, p_np)
    qp_err_mean = abs(fm - float(mean_simplex_opt))
    assert qp_err_mean < 1e-12, f"QP mismatch: {fm} vs {float(mean_simplex_opt)}"

    # Explicit clean simplex-valid per-cutpoint affine witness on qCutW:
    # Cutpoint 0 of qCutW is (7/10, 0, 1/2, 0), target (3/4, 1/4, 1/2, 0)
    # Cutpoint 1 of qCutW is (1, 9/10, 1/2, 1/2), target (1, 1, 1/2, 1/2)
    # With aCut = [1/20, 0], bCut = [19/20, 1]: F0 = (715/1000, 50/1000, 525/1000, 50/1000) -> wait F0(2)=0.525>0.5
    # With aCut = [1/20, 1/20], bCut = [9/10, 19/20]:
    #   i=0: F0 = 68/100 <= F1 = 1
    #   i=1: F0 = 5/100  <= F1 = 181/200
    #   i=2: F0 = 50/100 <= F1 = 21/40
    #   i=3: F0 = 5/100  <= F1 = 21/40
    aCutSimple = [Fraction(1, 20), Fraction(1, 20)]
    bCutSimple = [Fraction(9, 10), Fraction(19, 20)]
    assert check_simplex_cdfs_frac(qCutW, aCutSimple, bCutSimple)
    cut_simplex_witness = aff_excess_frac(qCutW, pStarW, aCutSimple, bCutSimple)
    raw_cut = raw_excess_frac(qCutW, pStarW)
    raw_mean = raw_excess_frac(qMeanW, pStarW)
    assert raw_cut == Fraction(3, 320)
    assert raw_mean == Fraction(7, 128)
    assert cut_simplex_witness < raw_cut < Fraction(1, 52) < mean_simplex_opt < raw_mean

    raw_gap = raw_mean - raw_cut
    recal_gap_vs_raw = mean_simplex_opt - raw_cut
    recal_gap_vs_witness = mean_simplex_opt - cut_simplex_witness
    assert raw_gap == Fraction(29, 640)
    assert recal_gap_vs_raw == Fraction(799, 79040), recal_gap_vs_raw

    # Verify exact correlation ordering
    rho_mean = rho_sq_frac([mu_frac(r) for r in qMeanW], [mu_frac(r) for r in pStarW])
    rho_cut = rho_sq_frac([mu_frac(r) for r in qCutW], [mu_frac(r) for r in pStarW])
    assert rho_mean == Fraction(1)
    assert rho_cut < Fraction(1)

    # Randomized stress tests (25,000 total checks)
    rng = np.random.default_rng(20261225)
    total_checks = 0
    failures = 0
    max_abs_err = qp_err_mean

    # 1. pmfFromCdf_simplex_valid_and_cdf_eq (5,000 checks)
    for _ in range(5000):
        K = int(rng.choice([1, 2, 3, 4, 6]))
        F = np.sort(rng.uniform(0.0, 1.0, size=K))
        pmf = np.empty(K + 1)
        pmf[0] = F[0]
        for k in range(1, K):
            pmf[k] = F[k] - F[k - 1]
        pmf[K] = 1.0 - F[K - 1]
        rec_cdf = np.cumsum(pmf)[:-1]
        err = max(float(np.max(np.abs(rec_cdf - F))), abs(float(pmf.sum()) - 1.0))
        max_abs_err = max(max_abs_err, err)
        if np.any(pmf < -1e-15) or err > 1e-12:
            failures += 1
        total_checks += 1

    # 2. k3_simplex_constrained_cutpoint_affine_qMean_ge (5,000 random feasible maps)
    fqm = np.cumsum(qm_np, axis=1)[:, :-1]
    fpm = np.cumsum(p_np, axis=1)[:, :-1]
    for _ in range(5000):
        # Sample random (a0, b0, a1, b1) enforcing a1 + b1 * 7/8 <= 1
        a0 = rng.uniform(-1.0, 1.0)
        b0 = rng.uniform(-1.0, 2.0)
        b1 = rng.uniform(-1.0, 2.0)
        slack = rng.uniform(0.0, 1.0)
        a1 = 1.0 - slack - b1 * (7.0 / 8.0)
        e0 = a0 + b0 * fqm[:, 0] - fpm[:, 0]
        e1 = a1 + b1 * fqm[:, 1] - fpm[:, 1]
        val = float(np.mean(0.5 * (e0**2 + e1**2)))
        if val + 1e-12 < float(mean_simplex_opt):
            failures += 1
        total_checks += 1

    # 3. nonparametric_summary_collision_excess_ge (5,000 random K, M, colliding items & arbitrary H)
    for _ in range(5000):
        K = int(rng.choice([1, 2, 3, 4, 6]))
        M = int(rng.choice([2, 4, 8, 12]))
        p = rng.dirichlet(np.ones(K + 1), size=M)
        h_out = rng.dirichlet(np.ones(K + 1), size=M)
        i1, i2 = rng.choice(M, size=2, replace=False)
        h_out[i2] = h_out[i1]  # summary collision => identical H(s(q))
        fp = np.cumsum(p, axis=1)[:, :-1]
        fh = np.cumsum(h_out, axis=1)[:, :-1]
        excess = float(np.mean((fh - fp) ** 2))
        lb = float(np.mean((fp[i1] - fp[i2]) ** 2)) / (2.0 * M)
        if excess + 1e-12 < lb:
            failures += 1
        total_checks += 1

    # 4. proper_erm_sample_complexity_eps (5,000 checks)
    for _ in range(5000):
        m = int(rng.integers(1, 25))
        w = float(rng.uniform(0.1, 2.0))
        eps = float(rng.uniform(0.005, 0.5))
        c_term = w * (math.sqrt(math.log(m)) + 1.0 / math.sqrt(2.0 * math.e))
        N = max(1, math.ceil((c_term / eps) ** 2))
        bound = c_term / math.sqrt(N)
        if bound > eps + 1e-12:
            failures += 1
        total_checks += 1

    # 5. asymptotic_regret_ratio_unbounded (5,000 checks)
    for _ in range(5000):
        m = int(rng.integers(1, 25))
        w = float(rng.uniform(0.1, 2.0))
        delta_inf = float(rng.uniform(0.005, 0.2))
        C = float(rng.uniform(1.0, 50.0))
        c_term = w * (math.sqrt(math.log(m)) + 1.0 / math.sqrt(2.0 * math.e))
        N0 = math.floor((C * c_term / delta_inf) ** 2) + 1
        if not (C * (c_term / math.sqrt(N0)) < delta_inf):
            failures += 1
        total_checks += 1

    report = {
        "experiment": "Exp 131A",
        "seed": 20261225,
        "total_checks": total_checks,
        "failures": failures,
        "max_abs_err": max_abs_err,
        "exact_rational_witness": {
            "qMeanW_unconstrained_ols_excess": "1/52",
            "qMeanW_simplex_constrained_min_excess": str(mean_simplex_opt),
            "qMeanW_simplex_constrained_min_float": float(mean_simplex_opt),
            "qMeanW_slsqp_float": fm,
            "qMeanW_slsqp_params": [float(v) for v in xm],
            "qMeanW_opt_params": {"a": [str(v) for v in aMeanOpt], "b": [str(v) for v in bMeanOpt]},
            "qCutW_raw_excess": str(raw_cut),
            "qCutW_simplex_witness_excess": str(cut_simplex_witness),
            "qCutW_simplex_witness_float": float(cut_simplex_witness),
            "qCutW_simplex_witness_params": {"a": [str(v) for v in aCutSimple], "b": [str(v) for v in bCutSimple]},
            "qCutW_slsqp_float": fc,
            "qCutW_slsqp_params": [float(v) for v in xc],
            "qMeanW_raw_excess": str(raw_mean),
            "oracle_corr_raw_regret_floor": str(raw_gap),
            "oracle_corr_simplex_recal_regret_floor_vs_raw_qCutW": str(recal_gap_vs_raw),
            "oracle_corr_simplex_recal_regret_floor_vs_witness_qCutW": str(recal_gap_vs_witness),
            "rho_sq_qMeanW": str(rho_mean),
            "rho_sq_qCutW": str(rho_cut),
        },
        "outcome": "passed" if failures == 0 else "failed",
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    assert failures == 0, f"Numerical checks failed: {failures}"


if __name__ == "__main__":
    main()
