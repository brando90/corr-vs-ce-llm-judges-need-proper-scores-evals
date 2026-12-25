#!/usr/bin/env python3
"""Exp 130A paired Python numerical check: 25,000 random simplex cases + exact Fraction K=3 witness."""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import numpy as np

EXP130_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = EXP130_DIR / "results"


def _exact_k3_witness() -> dict:
    F = Fraction
    p_star = [
        [F(3, 4), F(1, 4), F(0)],
        [F(1, 4), F(3, 4), F(0)],
        [F(1, 2), F(0), F(1, 2)],
        [F(0), F(1, 2), F(1, 2)],
    ]
    q_mean = [
        [F(7, 8), F(0), F(1, 8)],
        [F(5, 8), F(0), F(3, 8)],
        [F(1, 2), F(0), F(1, 2)],
        [F(1, 4), F(0), F(3, 4)],
    ]
    q_cut = [
        [F(7, 10), F(3, 10), F(0)],
        [F(0), F(9, 10), F(1, 10)],
        [F(1, 2), F(0), F(1, 2)],
        [F(0), F(1, 2), F(1, 2)],
    ]

    def cdf(row, c):
        return sum(row[: c + 1])

    def mu(mat):
        return [sum(F(k) * row[k] for k in range(3)) for row in mat]

    def mean4(x):
        return sum(x) / 4

    def cov4(x, y):
        mx, my = mean4(x), mean4(y)
        return sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / 4

    def rhosq4(x, y):
        return cov4(x, y) ** 2 / (cov4(x, x) * cov4(y, y))

    def raw_excess(q, p):
        return sum((cdf(qi, c) - cdf(pi, c)) ** 2 for qi, pi in zip(q, p) for c in range(2)) / 8

    def cut_aff_excess(q, p):
        tot = F(0)
        for c in range(2):
            fc = [cdf(qi, c) for qi in q]
            gc = [cdf(pi, c) for pi in p]
            tot += cov4(gc, gc) * (1 - rhosq4(fc, gc))
        return tot / 2

    mu_p, mu_m, mu_c = mu(p_star), mu(q_mean), mu(q_cut)
    rho2_m = rhosq4(mu_m, mu_p)
    rho2_c = rhosq4(mu_c, mu_p)
    raw_c = raw_excess(q_cut, p_star)
    aff_m = cut_aff_excess(q_mean, p_star)
    raw_m = raw_excess(q_mean, p_star)
    aff_c = cut_aff_excess(q_cut, p_star)
    ok = (
        rho2_m == F(1)
        and rho2_c < F(1)
        and mu_c[2] < mu_c[1]
        and mu_p[1] < mu_p[2]
        and raw_c == F(3, 320)
        and aff_m == F(1, 52)
        and raw_m == F(7, 128)
        and aff_c < raw_c < aff_m < raw_m
    )
    return {
        "all_exact_match": bool(ok),
        "rho2_qMean": str(rho2_m),
        "rho2_qCut": str(rho2_c),
        "raw_excess_qCut": str(raw_c),
        "cut_aff_excess_qMean": str(aff_m),
        "raw_excess_qMean": str(raw_m),
        "cut_aff_excess_qCut": str(aff_c),
    }


def main() -> int:
    rng = np.random.default_rng(20261225130)
    total_checks = 0
    violations = 0
    max_err = 0.0

    for _ in range(5000):
        K_paper = int(rng.choice([2, 3, 4, 5, 7]))
        K_cut = K_paper - 1
        M = int(rng.choice([5, 12, 30]))
        Q = rng.dirichlet(np.ones(K_paper), size=M)
        P = rng.dirichlet(np.ones(K_paper), size=M)

        F = np.cumsum(Q, axis=-1)[:, :-1]
        G = np.cumsum(P, axis=-1)[:, :-1]

        # 1. Excess nRPS == cutpoint-averaged squared CDF distance
        # expectedRPS(q, p) = sum_y p_y * mean_c (F_c(q) - 1[y<=c])^2
        cuts = np.arange(K_cut)[None, :]
        ys = np.arange(K_paper)[:, None]
        ind = (ys <= cuts).astype(np.float64)  # (K_paper, K_cut)
        erps_qp = np.mean([
            np.sum(P[i] * np.mean((F[i][None, :] - ind) ** 2, axis=-1)) for i in range(M)
        ])
        erps_pp = np.mean([
            np.sum(P[i] * np.mean((G[i][None, :] - ind) ** 2, axis=-1)) for i in range(M)
        ])
        cut_mse = float(np.mean((F - G) ** 2))
        err1 = abs((erps_qp - erps_pp) - cut_mse)
        max_err = max(max_err, err1)
        if err1 > 1e-12:
            violations += 1
        total_checks += 1

        # 2 & 3. Cutpoint-affine OLS lower bound and exact attainment
        a_rand = rng.normal(0.0, 1.0, size=K_cut)
        b_rand = rng.normal(1.0, 1.0, size=K_cut)
        aff_rand_mse = float(np.mean((a_rand[None, :] + b_rand[None, :] * F - G) ** 2))

        vp = np.var(G, axis=0)
        vq = np.var(F, axis=0)
        cov = np.mean((F - F.mean(axis=0)) * (G - G.mean(axis=0)), axis=0)
        rho2 = (cov ** 2) / (vq * vp)
        ols_bound = float(np.mean(vp * (1.0 - rho2)))

        b_opt = cov / vq
        a_opt = G.mean(axis=0) - b_opt * F.mean(axis=0)
        aff_ols_mse = float(np.mean((a_opt[None, :] + b_opt[None, :] * F - G) ** 2))

        if aff_rand_mse + 1e-12 < ols_bound:
            violations += 1
        total_checks += 1

        err3 = abs(aff_ols_mse - ols_bound)
        max_err = max(max_err, err3)
        if err3 > 1e-12:
            violations += 1
        total_checks += 1

        # 4. E_q[Y] == K_cut - sum_c F_c(q)
        mu_q = Q @ np.arange(K_paper, dtype=np.float64)
        mu_from_cdf = K_cut - F.sum(axis=-1)
        err4 = float(np.max(np.abs(mu_q - mu_from_cdf)))
        max_err = max(max_err, err4)
        if err4 > 1e-12:
            violations += 1
        total_checks += 1

        # 5. Binary K=2: rho_mu^2 == rho_0^2 (or for K>=3 check binary slice)
        Q2 = rng.dirichlet(np.ones(2), size=M)
        P2 = rng.dirichlet(np.ones(2), size=M)
        mu_q2 = Q2[:, 1]
        mu_p2 = P2[:, 1]
        f0_q2 = Q2[:, 0]
        f0_p2 = P2[:, 0]
        r2_mu = float(np.corrcoef(mu_q2, mu_p2)[0, 1] ** 2)
        r2_f0 = float(np.corrcoef(f0_q2, f0_p2)[0, 1] ** 2)
        err5 = abs(r2_mu - r2_f0)
        max_err = max(max_err, err5)
        if err5 > 1e-12:
            violations += 1
        total_checks += 1

    witness = _exact_k3_witness()
    all_passed = (violations == 0) and witness["all_exact_match"] and (total_checks == 25000)
    report = {
        "experiment": EXP130_DIR.name,
        "all_passed": all_passed,
        "total_checks": total_checks,
        "violations": violations,
        "max_abs_err": max_err,
        "exact_k3_witness": witness,
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "numerical_check_130.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
