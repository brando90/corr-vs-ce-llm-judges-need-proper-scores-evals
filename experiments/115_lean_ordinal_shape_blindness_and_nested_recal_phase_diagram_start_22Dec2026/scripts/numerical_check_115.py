#!/usr/bin/env python3
"""Exact rational + randomized numerical verification for Exp 115A (OrdinalShape115.lean)."""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
import numpy as np

EXP115_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = EXP115_DIR / "results"


def cdf_frac(p: list[Fraction]) -> list[Fraction]:
    out = []
    s = Fraction(0)
    for x in p[:-1]:
        s += x
        out.append(s)
    return out


def expected_rps_frac(q: list[Fraction], p: list[Fraction]) -> Fraction:
    k = len(p) - 1
    cq = cdf_frac(q)
    tot = Fraction(0)
    for y, py in enumerate(p):
        ind = [Fraction(1) if y <= c else Fraction(0) for c in range(k)]
        rps_y = sum((cq[c] - ind[c]) ** 2 for c in range(k)) / k
        tot += py * rps_y
    return tot


def cdf_dist_sq_frac(q: list[Fraction], p: list[Fraction]) -> Fraction:
    k = len(p) - 1
    cq, cp = cdf_frac(q), cdf_frac(p)
    return sum((cq[c] - cp[c]) ** 2 for c in range(k)) / k


def main() -> int:
    # 1. Exact witness check (ordinal_k3_mean_matched_neg_skill_witness)
    Pwit = [
        [Fraction(1, 2), Fraction(0), Fraction(1, 2)],
        [Fraction(2, 5), Fraction(0), Fraction(3, 5)],
    ]
    Qpt = [
        [Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(4, 5), Fraction(1, 5)],
    ]
    Bbase = [
        [Fraction(9, 20), Fraction(0), Fraction(11, 20)],
        [Fraction(9, 20), Fraction(0), Fraction(11, 20)],
    ]
    muP = [sum(k * p[k] for k in range(3)) for p in Pwit]
    muQ = [sum(k * q[k] for k in range(3)) for q in Qpt]
    assert muP == muQ == [Fraction(1), Fraction(6, 5)]

    rps_P = sum(expected_rps_frac(Pwit[i], Pwit[i]) for i in range(2)) / 2
    rps_B = sum(expected_rps_frac(Bbase[i], Pwit[i]) for i in range(2)) / 2
    rps_Q = sum(expected_rps_frac(Qpt[i], Pwit[i]) for i in range(2)) / 2
    assert rps_P == Fraction(49, 200)
    assert rps_B == Fraction(99, 400)
    assert rps_Q == Fraction(9, 20)
    skill_P = Fraction(1) - rps_P / rps_B
    skill_Q = Fraction(1) - rps_Q / rps_B
    assert skill_P > 0 and skill_Q < 0
    # Exact value quoted in the paper (Lean: ordinal_k3_witness_skill_value, added 12-23-2026)
    assert skill_Q == Fraction(-9, 11)
    assert skill_P == Fraction(1, 99)
    pooled = [(Pwit[0][k] + Pwit[1][k]) / 2 for k in range(3)]
    assert Bbase[0] == pooled and Bbase[1] == pooled

    # 2. Exact lower bound check (ordinal_k3_any_mean_recal_lower_bound)
    Pcons = [Fraction(0), Fraction(1), Fraction(0)]
    Ppol = [Fraction(1, 2), Fraction(0), Fraction(1, 2)]
    q_opt = [Fraction(1, 4), Fraction(1, 2), Fraction(1, 4)]
    lb_achieved = (cdf_dist_sq_frac(q_opt, Pcons) + cdf_dist_sq_frac(q_opt, Ppol)) / 2
    assert lb_achieved == Fraction(1, 16)

    # 3. Randomized property checks across K in {3, 4, 5, 6} (10,000 cases)
    rng = np.random.default_rng(202612115)
    max_decomp_err = 0.0
    min_mean_recal_excess = 1.0
    for _ in range(10000):
        K = int(rng.choice([3, 4, 5, 6]))
        p = rng.dirichlet(np.ones(K))
        q = rng.dirichlet(np.ones(K))
        # Exact expected RPS vs decomposition
        cq = np.cumsum(q)[:-1]
        cp = np.cumsum(p)[:-1]
        ind = (np.arange(K)[:, None] <= np.arange(K - 1)[None, :]).astype(np.float64)
        erps_q = float(np.sum(p * np.mean((cq[None, :] - ind) ** 2, axis=1)))
        erps_p = float(np.sum(p * np.mean((cp[None, :] - ind) ** 2, axis=1)))
        d_sq = float(np.mean((cq - cp) ** 2))
        max_decomp_err = max(max_decomp_err, abs(erps_q - (erps_p + d_sq)))

        # Random 3-simplex F(1) against Pcons / Ppol
        q3 = rng.dirichlet(np.ones(3))
        c3 = np.cumsum(q3)[:-1]
        ex = 0.5 * (np.mean((c3 - np.array([0.0, 1.0])) ** 2) + np.mean((c3 - np.array([0.5, 0.5])) ** 2))
        min_mean_recal_excess = min(min_mean_recal_excess, float(ex))

    assert max_decomp_err < 1e-14
    assert min_mean_recal_excess >= 1.0 / 16.0 - 1e-12

    report = {
        "outcome": "passed",
        "exact_witnesses": {
            "rps_P": str(rps_P),
            "rps_B": str(rps_B),
            "rps_Qpt": str(rps_Q),
            "skill_P_pct": round(100.0 * float(skill_P), 4),
            "skill_Qpt_pct": round(100.0 * float(skill_Q), 4),
            "skill_Qpt_exact": str(skill_Q),
            "skill_P_exact": str(skill_P),
            "base_rate_is_pooled_mean": True,
            "mean_recal_lb_exact": str(lb_achieved),
            "all_exact_match": True,
        },
        "random_checks": {
            "n_cases": 10000,
            "max_decomp_err": max_decomp_err,
            "min_mean_recal_excess": min_mean_recal_excess,
            "lb_gap_nonneg": min_mean_recal_excess >= 1.0 / 16.0 - 1e-12,
        },
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "numerical_check_115_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
