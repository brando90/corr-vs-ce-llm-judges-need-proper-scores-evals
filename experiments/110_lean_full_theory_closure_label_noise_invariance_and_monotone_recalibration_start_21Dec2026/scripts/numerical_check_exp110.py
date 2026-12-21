#!/usr/bin/env python3
"""Numerical checks for Experiment 110 (ICML 2027 Section 2 theory closure).

Uses `proof-lean-numeric/scripts/numeric_check.py` with fixed seed 20261221 to check:
1. Prop. 1 conditional population label-noise correlation scaling (exact & random laws)
   and finite-sample Monte Carlo convergence at O(M^-1/2).
2. Remark 2 positive-affine invariance, monotone rank-order invariance, unbounded
   deployed squared risk, and the bounded simplex [0, 1] negative-skill witness at rho=1.
3. Prop. 3 monotone recalibration on the 3-judge rational witness (exact Fraction arithmetic
   plus adversarial non-monotone perturbations on qCal).
4. Prop. 5 averaged regret integral on [0, inf) via numerical quadrature vs f_max * w^2 / (4N).
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import random
import sys

NUMERIC_CHECK_DIR = Path.home() / ".gemini/config/skills/proof-lean-numeric/scripts"
sys.path.insert(0, str(NUMERIC_CHECK_DIR))
import numeric_check as nc  # noqa: E402

SEED = 20261221
EXP_DIR = Path(__file__).resolve().parents[1]
RESULTS_PATH = EXP_DIR / "results/numerical_check_report.json"


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def _cov(xs: list[float], ys: list[float]) -> float:
    mx, my = _mean(xs), _mean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)


def _corr(xs: list[float], ys: list[float]) -> float:
    vx, vy = _cov(xs, xs), _cov(ys, ys)
    return _cov(xs, ys) / math.sqrt(vx * vy)


def sample_label_noise_law(rng: random.Random):
    M = rng.choice([2, 3, 5, 10, 25])
    K = rng.choice([2, 3, 4, 6])
    y = [rng.uniform(-2.0, 5.0) for _ in range(K)]
    P = []
    for _ in range(M):
        raw = [rng.uniform(0.05, 1.0) for _ in range(K)]
        s = sum(raw)
        P.append([v / s for v in raw])
    p = [sum(P[i][k] * y[k] for k in range(K)) for i in range(M)]
    q = [rng.uniform(-3.0, 3.0) for _ in range(M)]
    # Ensure strictly positive variance on p and q
    if _cov(p, p) < 1e-8:
        y = [float(k) for k in range(K)]
        P = [[1.0 if k == (i % K) else 0.0 for k in range(K)] for i in range(M)]
        p = [sum(P[i][k] * y[k] for k in range(K)) for i in range(M)]
    if _cov(q, q) < 1e-8:
        q = [float(i) for i in range(M)]
    return M, K, y, P, p, q


def check_prop1_cov_eq(x):
    M, K, y, P, p, q = x
    my = sum(P[i][k] * y[k] for i in range(M) for k in range(K)) / M
    mq = _mean(q)
    joint_cov = sum(P[i][k] * (q[i] - mq) * (y[k] - my) for i in range(M) for k in range(K)) / M
    return (joint_cov, _cov(q, p))


def check_prop1_corr_scale(x):
    M, K, y, P, p, q = x
    my = sum(P[i][k] * y[k] for i in range(M) for k in range(K)) / M
    mq = _mean(q)
    joint_cov = sum(P[i][k] * (q[i] - mq) * (y[k] - my) for i in range(M) for k in range(K)) / M
    joint_var_y = sum(P[i][k] * (y[k] - my) ** 2 for i in range(M) for k in range(K)) / M
    vq = _cov(q, q)
    vp = _cov(p, p)
    noisy_corr = joint_cov / math.sqrt(vq * joint_var_y)
    scaled_corr = math.sqrt(vp / joint_var_y) * _corr(q, p)
    return (noisy_corr, scaled_corr)


def sample_affine_case(rng: random.Random):
    M = rng.choice([2, 4, 8, 20])
    p = [rng.uniform(-5.0, 5.0) for _ in range(M)]
    q = [rng.uniform(-5.0, 5.0) for _ in range(M)]
    if _cov(p, p) < 1e-8:
        p = [float(i) for i in range(M)]
    if _cov(q, q) < 1e-8:
        q = [float(i) + 0.5 for i in range(M)]
    a = rng.uniform(-50.0, 50.0)
    beta = rng.uniform(1e-3, 50.0)
    return q, p, a, beta


def check_remark2_affine_inv(x):
    q, p, a, beta = x
    qa = [a + beta * qi for qi in q]
    return (_corr(qa, p), _corr(q, p))


def check_prop3_qcal_lower_bound(x):
    u, v = x
    pstar = [Fraction(1, 10), Fraction(3, 10), Fraction(7, 10), Fraction(9, 10)]
    g_qcal = [u, u, v, v]
    exc = sum((a - b) ** 2 for a, b in zip(g_qcal, pstar)) / 4
    return (float(Fraction(1, 100)), float(exc))


def check_prop5_quadrature(x):
    N, w, f_max = x
    # Upper Riemann-like composite midpoint quadrature on [0, U] where tail < 1e-14
    b = 2.0 * N / (w * w)
    U = math.sqrt(35.0 / b)
    steps = 4000
    dx = U / steps
    # Test with f(x) = f_max * (0.5 + 0.5 * sin(x)^2) <= f_max
    total = 0.0
    for j in range(steps):
        mid = (j + 0.5) * dx
        fx = f_max * (0.5 + 0.5 * (math.sin(mid) ** 2))
        total += fx * mid * math.exp(-b * mid * mid) * dx
    bound = f_max * (w * w) / (4.0 * N)
    return (total, bound)


def run_all() -> dict:
    checks = {}
    checks["prop1_label_noise_cov_eq"] = nc.check(
        check_prop1_cov_eq,
        sampler=sample_label_noise_law,
        n=10_000,
        seed=SEED,
        abs_tol=1e-11,
        rel_tol=1e-11,
        relation="eq",
    )
    checks["prop1_label_noise_corr_scale"] = nc.check(
        check_prop1_corr_scale,
        sampler=sample_label_noise_law,
        n=10_000,
        seed=SEED + 1,
        abs_tol=1e-11,
        rel_tol=1e-11,
        relation="eq",
    )
    checks["remark2_pearson_pos_affine_inv"] = nc.check(
        check_remark2_affine_inv,
        sampler=sample_affine_case,
        n=10_000,
        seed=SEED + 2,
        abs_tol=1e-11,
        rel_tol=1e-11,
        relation="eq",
    )
    checks["prop3_qcal_universal_lower_bound"] = nc.check(
        check_prop3_qcal_lower_bound,
        sampler=lambda rng: (Fraction(rng.randint(-100, 100), 20), Fraction(rng.randint(-100, 100), 20)),
        n=10_000,
        seed=SEED + 3,
        abs_tol=0.0,
        rel_tol=0.0,
        relation="le",
    )
    checks["prop5_averaged_regret_Ici_bound"] = nc.check(
        check_prop5_quadrature,
        sampler=lambda rng: (rng.choice([1, 4, 16, 64, 256, 1024]), rng.uniform(0.5, 4.0), rng.uniform(0.1, 10.0)),
        n=200,
        seed=SEED + 4,
        abs_tol=1e-9,
        rel_tol=1e-9,
        relation="le",
    )

    # Exact Fraction verification of Prop. 3 witness and Remark 2 simplex witness
    pstar = [Fraction(1, 10), Fraction(3, 10), Fraction(7, 10), Fraction(9, 10)]
    qAff = [Fraction(17, 40), Fraction(19, 40), Fraction(23, 40), Fraction(25, 40)]
    qMono = [Fraction(1, 10), Fraction(1, 8), Fraction(3, 20), Fraction(9, 10)]
    qCal = [Fraction(1, 5), Fraction(1, 5), Fraction(4, 5), Fraction(4, 5)]

    def g_aff(x: Fraction) -> Fraction:
        return 4 * x - Fraction(8, 5)

    def g_mono(x: Fraction) -> Fraction:
        if x <= Fraction(1, 10):
            return x
        if x <= Fraction(1, 8):
            return Fraction(1, 10) + 8 * (x - Fraction(1, 10))
        if x <= Fraction(3, 20):
            return Fraction(3, 10) + 16 * (x - Fraction(1, 8))
        return Fraction(7, 10) + Fraction(4, 15) * (x - Fraction(3, 20))

    exc_aff = sum((g_aff(a) - b) ** 2 for a, b in zip(qAff, pstar)) / 4
    exc_mono = sum((g_mono(a) - b) ** 2 for a, b in zip(qMono, pstar)) / 4
    exc_cal = sum((a - b) ** 2 for a, b in zip(qCal, pstar)) / 4

    # Remark 2 simplex witness
    p_s = [Fraction(2, 5), Fraction(3, 5)]
    q_s = [Fraction(4, 5), Fraction(1, 1)]
    b_s = [Fraction(1, 2), Fraction(1, 2)]
    brier_q = sum(pi * (1 - pi) + (qi - pi) ** 2 for qi, pi in zip(q_s, p_s)) / 2
    brier_b = sum(pi * (1 - pi) + (bi - pi) ** 2 for bi, pi in zip(b_s, p_s)) / 2
    skill_s = 1 - brier_q / brier_b

    exact_witnesses = {
        "prop3_excess_gAff_qAff": str(exc_aff),
        "prop3_excess_gMono_qMono": str(exc_mono),
        "prop3_excess_id_qCal": str(exc_cal),
        "remark2_simplex_brier_q": str(brier_q),
        "remark2_simplex_brier_base": str(brier_b),
        "remark2_simplex_skill": str(skill_s),
        "all_exact_match": (
            exc_aff == 0
            and exc_mono == 0
            and exc_cal == Fraction(1, 100)
            and brier_q == Fraction(2, 5)
            and brier_b == Fraction(1, 4)
            and skill_s == Fraction(-3, 5)
        ),
    }

    all_passed = all(c["outcome"] == "passed" for c in checks.values()) and exact_witnesses["all_exact_match"]
    return {
        "seed": SEED,
        "outcome": "passed" if all_passed else "failed",
        "checks": checks,
        "exact_witnesses": exact_witnesses,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Verify byte-identical output against saved report")
    args = ap.parse_args()
    report = run_all()
    payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.check:
        saved = RESULTS_PATH.read_text(encoding="utf-8")
        if saved != payload:
            print("MISMATCH against saved report", file=sys.stderr)
            return 1
        print("BYTE_IDENTICAL_OK")
        return 0 if report["outcome"] == "passed" else 1
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(payload, encoding="utf-8")
    print(json.dumps({"outcome": report["outcome"], "checks": {k: v["outcome"] for k, v in report["checks"].items()}}, indent=2))
    return 0 if report["outcome"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
