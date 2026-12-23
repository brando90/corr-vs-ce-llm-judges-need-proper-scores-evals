#!/usr/bin/env python3
"""Numerical verification of Exp 119A theorems (ordinal nRPS ambiguity decomposition,
dominance non-dilution, equal-risk diversity gain, and J-judge finite-N selection regret bound).
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

EXP119_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = EXP119_DIR / "results/numerical_check_119_report.json"


def rps_exp(q: np.ndarray, p: np.ndarray) -> float:
    fq = np.cumsum(q)[:-1]
    fp = np.cumsum(p)[:-1]
    return float(np.mean(fq * fq - 2.0 * fq * fp + fp))


def cdf_dist_sq(q1: np.ndarray, q2: np.ndarray) -> float:
    f1 = np.cumsum(q1)[:-1]
    f2 = np.cumsum(q2)[:-1]
    return float(np.mean((f1 - f2) ** 2))


def main() -> int:
    rng = np.random.default_rng(202612119)
    n_cases = 20000
    max_ambig_err = 0.0
    dom_violations = 0
    eq_max_err = 0.0
    jensen_violations = 0

    for _ in range(n_cases):
        K = int(rng.choice([2, 3, 4, 5, 7, 10]))
        p = rng.dirichlet(np.ones(K))
        q1 = rng.dirichlet(np.ones(K) * rng.uniform(0.3, 3.0))
        q2 = rng.dirichlet(np.ones(K) * rng.uniform(0.3, 3.0))
        w = float(rng.uniform(0.0, 1.0))
        qmix = w * q1 + (1.0 - w) * q2

        r1, r2, rmix = rps_exp(q1, p), rps_exp(q2, p), rps_exp(qmix, p)
        d12 = cdf_dist_sq(q1, q2)
        rhs = w * r1 + (1.0 - w) * r2 - w * (1.0 - w) * d12
        max_ambig_err = max(max_ambig_err, abs(rmix - rhs))
        if rmix > w * r1 + (1.0 - w) * r2 + 1e-12:
            jensen_violations += 1
        if r2 - r1 >= d12 and rmix < r1 - 1e-12:
            dom_violations += 1

    # Equal-risk exact Fraction check on K=3
    p_f = [Fraction(1, 2), Fraction(0, 1), Fraction(1, 2)]
    q1_f = [Fraction(1, 1), Fraction(0, 1), Fraction(0, 1)]
    q2_f = [Fraction(0, 1), Fraction(0, 1), Fraction(1, 1)]
    qmix_f = [Fraction(1, 2) * a + Fraction(1, 2) * b for a, b in zip(q1_f, q2_f)]
    def rps_frac(q, p):
        fq = [q[0], q[0] + q[1]]
        fp = [p[0], p[0] + p[1]]
        return sum(a * a - 2 * a * b + b for a, b in zip(fq, fp)) / 2
    r1_f, r2_f, rmix_f = rps_frac(q1_f, p_f), rps_frac(q2_f, p_f), rps_frac(qmix_f, p_f)
    d12_f = sum((a - b) ** 2 for a, b in zip([q1_f[0], q1_f[0] + q1_f[1]], [q2_f[0], q2_f[0] + q2_f[1]])) / 2
    assert r1_f == r2_f == Fraction(1, 2)
    assert rmix_f == r1_f - Fraction(1, 4) * d12_f == Fraction(1, 4)

    # Multi-judge regret bound check across m in {1, 3, 7, 15}, N in {25, 100, 400}
    regret_checks = 0
    regret_violations = 0
    for m in (1, 3, 7, 15):
        for N in (25, 100, 400):
            bound = (math.sqrt(math.log(m)) + 1.0 / math.sqrt(2.0 * math.e)) / math.sqrt(N)
            for _ in range(500):
                deltas = rng.uniform(0.0, 1.0, size=m)
                raw_pw = np.exp(-2.0 * N * deltas ** 2)
                if raw_pw.sum() > 1.0:
                    pw = raw_pw / raw_pw.sum()
                else:
                    pw = raw_pw
                reg = float(np.sum(deltas * pw))
                regret_checks += 1
                if reg > bound + 1e-12:
                    regret_violations += 1

    ok = (
        max_ambig_err < 1e-12
        and jensen_violations == 0
        and dom_violations == 0
        and regret_violations == 0
    )
    report = {
        "outcome": "passed" if ok else "failed",
        "ambiguity_cases": n_cases,
        "max_ambiguity_abs_err": max_ambig_err,
        "jensen_violations": jensen_violations,
        "dominant_no_dilution_violations": dom_violations,
        "exact_fraction_k3_equal_risk_gain": {
            "r1": str(r1_f),
            "r2": str(r2_f),
            "rmix_half": str(rmix_f),
            "d12": str(d12_f),
            "exact_match": True,
        },
        "multi_judge_regret_checks": regret_checks,
        "multi_judge_regret_violations": regret_violations,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
