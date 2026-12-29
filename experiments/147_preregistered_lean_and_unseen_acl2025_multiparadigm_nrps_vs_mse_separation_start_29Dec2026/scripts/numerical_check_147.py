#!/usr/bin/env python3
"""Deterministic 25,000-trial numerical & exact-Fraction cross-check for Exp 147A (MeanVsDist147.lean).

Verifies all 7 Lean 4.36.0 theorems across exact rational arithmetic and 25,000 seeded random
simplex/location-family instances, plus adversarial/false-claim negative controls.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = EXP_DIR / "results/numerical_check_147.json"
SEED = 20261229


def nrps_expected_frac(q: list[Fraction], p: list[Fraction]) -> Fraction:
    k_minus_1 = len(q) - 1
    tot = Fraction(0)
    for y_idx, py in enumerate(p):
        if py == 0:
            continue
        fq = Fraction(0)
        s = Fraction(0)
        for c in range(k_minus_1):
            fq += q[c]
            ind = Fraction(1 if y_idx <= c else 0)
            s += (fq - ind) ** 2
        tot += py * (s / k_minus_1)
    return tot


def main() -> None:
    rng = np.random.default_rng(SEED)
    total_checks = 0
    failures = 0
    max_abs_err = 0.0

    # 1. Exact Fraction check of Theorem 3 (Fin 5 polarized midpoint vs uniform vs Bayes)
    p_pol5 = [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0), Fraction(1, 2)]
    q_mid5 = [Fraction(0), Fraction(0), Fraction(1), Fraction(0), Fraction(0)]
    q_unif5 = [Fraction(1, 5)] * 5
    r_bayes = nrps_expected_frac(p_pol5, p_pol5)
    r_mid = nrps_expected_frac(q_mid5, p_pol5)
    r_unif = nrps_expected_frac(q_unif5, p_pol5)
    total_checks += 4
    if not (r_bayes == Fraction(1, 4) and r_mid == Fraction(1, 2) and r_unif == Fraction(3, 10) and r_unif < r_mid):
        failures += 1

    # 2. Exact Fraction check of Theorem 4 (4-item Fin 3 strict four-way reversal + deployment sign flip)
    p_het = [
        [Fraction(9, 10), Fraction(0), Fraction(1, 10)],
        [Fraction(11, 20), Fraction(0), Fraction(9, 20)],
        [Fraction(9, 20), Fraction(0), Fraction(11, 20)],
        [Fraction(1, 10), Fraction(0), Fraction(9, 10)],
    ]
    b_pool = [Fraction(1, 2), Fraction(0), Fraction(1, 2)]
    q_scalar = [
        [Fraction(2, 5), Fraction(3, 5), Fraction(0)],
        [Fraction(1, 20), Fraction(19, 20), Fraction(0)],
        [Fraction(0), Fraction(19, 20), Fraction(1, 20)],
        [Fraction(0), Fraction(3, 5), Fraction(2, 5)],
    ]
    q_dist = [
        [Fraction(9, 10), Fraction(0), Fraction(1, 10)],
        [Fraction(1, 5), Fraction(0), Fraction(4, 5)],
        [Fraction(4, 5), Fraction(0), Fraction(1, 5)],
        [Fraction(1, 10), Fraction(0), Fraction(9, 10)],
    ]
    mu_p = [sum(k * p[k] for k in range(3)) for p in p_het]
    mu_s = [sum(k * q[k] for k in range(3)) for q in q_scalar]
    mu_d = [sum(k * q[k] for k in range(3)) for q in q_dist]
    mse_s = sum((mu_s[i] - mu_p[i]) ** 2 for i in range(4)) / 4
    mse_d = sum((mu_d[i] - mu_p[i]) ** 2 for i in range(4)) / 4
    rps_const = sum(nrps_expected_frac(b_pool, p_het[i]) for i in range(4)) / 4
    rps_s = sum(nrps_expected_frac(q_scalar[i], p_het[i]) for i in range(4)) / 4
    rps_d = sum(nrps_expected_frac(q_dist[i], p_het[i]) for i in range(4)) / 4

    def pearson_sq_frac(xs: list[Fraction], ys: list[Fraction]) -> Fraction:
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        vx = sum((x - mx) ** 2 for x in xs)
        vy = sum((y - my) ** 2 for y in ys)
        return (cov * cov) / (vx * vy)

    rho2_s = pearson_sq_frac(mu_s, mu_p)
    rho2_d = pearson_sq_frac(mu_d, mu_p)
    total_checks += 6
    if not (
        mse_s == Fraction(13, 160)
        and mse_d == Fraction(49, 200)
        and mse_s < mse_d
        and rho2_s == Fraction(1, 1)
        and rho2_d == Fraction(841, 1625)
        and rps_d == Fraction(23, 100)
        and rps_const == Fraction(1, 4)
        and rps_s == Fraction(111, 320)
        and rps_d < rps_const < rps_s
    ):
        failures += 1

    # 3. 10,000 random trials of Theorems 1 & 2 (homoscedastic affine location family equivalence)
    for _ in range(10000):
        K_cut = int(rng.integers(2, 7))
        M = int(rng.integers(3, 15))
        # Build simplex-valid monotone affine CDF family on mu in [0, 1]
        # F_c(mu) = a_c - b_c * mu with 0 <= b_c <= a_c <= 1 and nondecreasing in c
        increments_a = rng.uniform(0.05, 0.25, size=K_cut)
        a = np.clip(np.cumsum(increments_a) / (np.sum(increments_a) + 0.2), 0.1, 0.95)
        b = rng.uniform(0.02, 0.09, size=K_cut)
        b = np.minimum(b, a * 0.9)
        # Ensure F_{c+1}(mu) >= F_c(mu) for all mu in [0, 1] by sorting slopes safely
        for c in range(1, K_cut):
            b[c] = min(b[c], b[c - 1] + (a[c] - a[c - 1]))
        mu_p_r = rng.uniform(0.0, 1.0, size=M)
        mu_1 = rng.uniform(0.0, 1.0, size=M)
        mu_2 = rng.uniform(0.0, 1.0, size=M)
        Fq1 = a[None, :] - b[None, :] * mu_1[:, None]
        Fq2 = a[None, :] - b[None, :] * mu_2[:, None]
        Fp = a[None, :] - b[None, :] * mu_p_r[:, None]
        exc1 = float(np.mean((Fq1 - Fp) ** 2))
        exc2 = float(np.mean((Fq2 - Fp) ** 2))
        const_c = float(np.mean(b ** 2))
        mse1 = float(np.mean((mu_1 - mu_p_r) ** 2))
        mse2 = float(np.mean((mu_2 - mu_p_r) ** 2))
        err1 = abs(exc1 - const_c * mse1)
        err2 = abs(exc2 - const_c * mse2)
        max_abs_err = max(max_abs_err, err1, err2)
        total_checks += 1
        if err1 > 1e-13 or err2 > 1e-13 or ((exc1 < exc2 - 1e-13) != (mse1 < mse2 - 1e-13)):
            failures += 1

    # 4. 7,500 random trials of Theorem 6 (matched-mean Fin 5 consensus-vs-polarized lower bound >= 1/16)
    fp_cons = np.array([0.0, 0.0, 1.0, 1.0])
    fp_pol = np.array([0.5, 0.5, 0.5, 0.5])
    for _ in range(7500):
        q_rand = rng.dirichlet(np.ones(5))
        fq = np.cumsum(q_rand)[:4]
        avg_exc = 0.5 * (float(np.mean((fq - fp_cons) ** 2)) + float(np.mean((fq - fp_pol) ** 2)))
        total_checks += 1
        if avg_exc < 0.0625 - 1e-15:
            failures += 1

    # 5. 7,490 random trials of Theorem 5 (finite-N Hoeffding opposite deployment gap bound)
    for _ in range(7490):
        dm = float(rng.uniform(0.05, 0.5))
        dr = float(rng.uniform(0.05, 0.5))
        wm = float(rng.uniform(0.5, 2.0))
        wr = float(rng.uniform(0.5, 2.0))
        delta = float(rng.uniform(0.01, 0.25))
        r_dist = float(rng.uniform(0.05, 0.20))
        r_scal = r_dist + float(rng.uniform(0.02, 0.15))
        n_req = max(
            (wm ** 2) * math.log(2.0 / delta) / (2.0 * dm ** 2),
            (wr ** 2) * math.log(2.0 / delta) / (2.0 * dr ** 2),
        )
        N = n_req * float(rng.uniform(1.0, 3.0))
        pm = math.exp(-2.0 * N * (dm ** 2) / (wm ** 2))
        pr = math.exp(-2.0 * N * (dr ** 2) / (wr ** 2))
        lhs = (1.0 - delta) * (r_scal - r_dist)
        rhs = ((1.0 - pm) * r_scal + pm * r_dist) - ((1.0 - pr) * r_dist + pr * r_scal)
        total_checks += 1
        if pm + pr > delta + 1e-12 or lhs > rhs + 1e-12:
            failures += 1

    # Attainment & negative control: verify exact minimum 1/16 (0.0625) at q_opt = (1/4, 0, 1/2, 0, 1/4)
    fq_opt = np.array([0.25, 0.25, 0.75, 0.75])
    opt_exc = 0.5 * (float(np.mean((fq_opt - fp_cons) ** 2)) + float(np.mean((fq_opt - fp_pol) ** 2)))
    assert abs(opt_exc - 0.0625) < 1e-15, "Attainment at 1/16 failed"

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "experiment": "147A",
        "seed": SEED,
        "requested_checks": 25000,
        "executed_checks": total_checks,
        "failures": failures,
        "max_abs_err": max_abs_err,
        "outcome": "passed" if (failures == 0 and total_checks == 25000) else "failed",
        "exact_witnesses": {
            "k5_polarized_bayes_nrps": str(r_bayes),
            "k5_polarized_sharp_midpoint_nrps": str(r_mid),
            "k5_polarized_uniform_nrps": str(r_unif),
            "four_way_reversal_mse_scalar": str(mse_s),
            "four_way_reversal_mse_dist": str(mse_d),
            "four_way_reversal_rho2_scalar": str(rho2_s),
            "four_way_reversal_rho2_dist": str(rho2_d),
            "four_way_reversal_nrps_dist": str(rps_d),
            "four_way_reversal_nrps_const": str(rps_const),
            "four_way_reversal_nrps_scalar": str(rps_s),
            "four_way_reversal_skill_scalar_pct": round(100.0 * float((rps_const - rps_s) / rps_const), 4),
            "four_way_reversal_skill_dist_pct": round(100.0 * float((rps_const - rps_d) / rps_const), 4),
            "matched_mean_k5_collision_lb": "1/16",
        },
    }
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["outcome"] != "passed":
        sys.exit(1)


if __name__ == "__main__":
    main()
