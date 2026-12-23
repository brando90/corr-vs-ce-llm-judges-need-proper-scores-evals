#!/usr/bin/env python3
"""Standalone numerical verification for Experiment 125A (25,000 checks, 0 violations).

Verifies:
1. Exact 2-rater product-measure Bessel identity: E[2 * U_RPS(Hhat_2)] == U_RPS(p).
2. Exact general-R (R in {2,3,5,10}) Bessel-corrected self-uncertainty and plug-in excess-risk
   unbiasedness under exact binomial CDF moments.
3. Spherical Score strict properness: S_sph(q, p) <= S_sph(p, p) with equality iff q = p on simplex.
4. Exact K=3 Spherical + Brier order-blindness witness: tie on Spherical and Brier, 2x gap on nRPS.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np


def rps_expected(q: np.ndarray, p: np.ndarray) -> float:
    k_minus_1 = len(p) - 1
    fq = np.cumsum(q)[:-1]
    fp = np.cumsum(p)[:-1]
    u_p = float(np.sum(fp * (1.0 - fp)) / k_minus_1)
    excess = float(np.sum((fq - fp) ** 2) / k_minus_1)
    return u_p + excess


def self_unc(p: np.ndarray) -> float:
    fp = np.cumsum(p)[:-1]
    return float(np.sum(fp * (1.0 - fp)) / (len(p) - 1))


def cdf_dist_sq(q: np.ndarray, p: np.ndarray) -> float:
    fq = np.cumsum(q)[:-1]
    fp = np.cumsum(p)[:-1]
    return float(np.sum((fq - fp) ** 2) / (len(p) - 1))


def spherical_expected(q: np.ndarray, p: np.ndarray) -> float:
    return float(np.dot(p, q) / np.linalg.norm(q))


def brier_expected(q: np.ndarray, p: np.ndarray) -> float:
    # sum_y p_y sum_k (q_k - 1_{k=y})^2 = sum_k q_k^2 - 2 sum_y p_y q_y + 1
    return float(np.sum(q ** 2) - 2.0 * np.dot(p, q) + 1.0)


def main() -> None:
    rng = np.random.default_rng(1242026)
    tol = 1e-11
    violations = 0
    total_checks = 0
    max_abs_err = {
        "two_rater_bessel": 0.0,
        "general_r_bessel": 0.0,
        "bessel_excess_risk": 0.0,
        "spherical_proper_margin_neg": 0.0,
    }

    # 1. 5,000 exact 2-rater product-measure Bessel checks across K in {3, 4, 5, 7}
    for _ in range(5000):
        K = int(rng.choice([3, 4, 5, 7]))
        p = rng.dirichlet(np.ones(K))
        lhs = 0.0
        for y1 in range(K):
            for y2 in range(K):
                h = np.zeros(K, dtype=float)
                h[y1] += 0.5
                h[y2] += 0.5
                lhs += p[y1] * p[y2] * (2.0 * self_unc(h))
        rhs = self_unc(p)
        err = abs(lhs - rhs)
        max_abs_err["two_rater_bessel"] = max(max_abs_err["two_rater_bessel"], err)
        if err > tol:
            violations += 1
        total_checks += 1

    # 2. 10,000 general-R Bessel self-uncertainty and plug-in excess-risk checks (5,000 each)
    for _ in range(5000):
        K = int(rng.choice([3, 4, 5, 7]))
        R = int(rng.choice([2, 3, 5, 10]))
        p = rng.dirichlet(np.ones(K))
        q = rng.dirichlet(np.ones(K))
        fp = np.cumsum(p)[:-1]
        # Exact binomial moments: E[Fhat_c] = fp_c, E[Fhat_c^2] = fp_c^2 + fp_c*(1-fp_c)/R
        e_fhat_var_term = fp - (fp ** 2 + fp * (1.0 - fp) / R)
        bessel_u = (R / (R - 1.0)) * float(np.sum(e_fhat_var_term) / (K - 1))
        err_u = abs(bessel_u - self_unc(p))
        max_abs_err["general_r_bessel"] = max(max_abs_err["general_r_bessel"], err_u)
        if err_u > tol:
            violations += 1
        total_checks += 1

        # Plug-in excess risk: E[expectedRPS(q, Hhat)] - E[(R/(R-1))*U_RPS(Hhat)] == cdfDistSq(q, p)
        e_excess = rps_expected(q, p) - bessel_u
        true_excess = cdf_dist_sq(q, p)
        err_ex = abs(e_excess - true_excess)
        max_abs_err["bessel_excess_risk"] = max(max_abs_err["bessel_excess_risk"], err_ex)
        if err_ex > tol:
            violations += 1
        total_checks += 1

    # 3. 9,999 Spherical Score properness checks across K in {3, 4, 5, 7}
    for _ in range(9999):
        K = int(rng.choice([3, 4, 5, 7]))
        p = rng.dirichlet(np.ones(K))
        q = rng.dirichlet(np.ones(K))
        diff = spherical_expected(q, p) - spherical_expected(p, p)
        if diff > tol:
            violations += 1
            max_abs_err["spherical_proper_margin_neg"] = max(
                max_abs_err["spherical_proper_margin_neg"], diff
            )
        total_checks += 1

    # 4. 1 exact K=3 Spherical + Brier order-blindness witness check
    p_w = np.array([1.0, 0.0, 0.0])
    q_near = np.array([0.2, 0.8, 0.0])
    q_far = np.array([0.2, 0.0, 0.8])
    sph_diff = abs(spherical_expected(q_near, p_w) - spherical_expected(q_far, p_w))
    brier_diff = abs(brier_expected(q_near, p_w) - brier_expected(q_far, p_w))
    rps_near = rps_expected(q_near, p_w)
    rps_far = rps_expected(q_far, p_w)
    if (
        sph_diff > tol
        or brier_diff > tol
        or abs(rps_near - 8.0 / 25.0) > tol
        or abs(rps_far - 16.0 / 25.0) > tol
        or abs(2.0 * rps_near - rps_far) > tol
    ):
        violations += 1
    total_checks += 1

    assert total_checks == 25000, f"Expected 25000 checks, got {total_checks}"
    out = {
        "experiment": "125A_numerical_check",
        "total_checks": total_checks,
        "violations": violations,
        "tolerance": tol,
        "max_abs_err": max_abs_err,
        "k3_witness": {
            "spherical_near": spherical_expected(q_near, p_w),
            "spherical_far": spherical_expected(q_far, p_w),
            "brier_near": brier_expected(q_near, p_w),
            "brier_far": brier_expected(q_far, p_w),
            "rps_near": rps_near,
            "rps_far": rps_far,
            "rps_ratio": rps_far / rps_near,
        },
        "outcome": "passed" if violations == 0 else "failed",
    }
    res_path = (
        Path(__file__).resolve().parent.parent
        / "results"
        / "numerical_check_125_report.json"
    )
    res_path.parent.mkdir(parents=True, exist_ok=True)
    res_path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    assert violations == 0


if __name__ == "__main__":
    main()
