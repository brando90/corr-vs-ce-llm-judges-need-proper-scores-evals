#!/usr/bin/env python3
"""Standalone 25,000-trial numerical verification of Exp 127A identities."""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results" / "numerical_check_127.json"


def u_rps(p: np.ndarray) -> float:
    cdf = np.cumsum(p)[:-1]
    return float(np.mean(cdf * (1.0 - cdf)))


def rps_single(q: np.ndarray, y: int) -> float:
    k = len(q)
    cdf = np.cumsum(q)[:-1]
    ind = (np.arange(k - 1) >= y).astype(np.float64)
    return float(np.mean((cdf - ind) ** 2))


def main() -> int:
    rng = np.random.default_rng(20261225)
    ks = [2, 3, 4, 5, 7, 10]
    n_pair_trials = 15000
    n_emp_trials = 5000
    n_pointwise_trials = 5000
    max_err_pair = 0.0
    max_err_emp = 0.0
    max_err_pointwise = 0.0
    violations = 0

    for _ in range(n_pair_trials):
        k = int(rng.choice(ks))
        p = rng.dirichlet(np.ones(k))
        # Exact expectation over (y1, y2) ~ p x p of |y1 - y2| / (2*(k-1))
        idx = np.arange(k, dtype=np.float64)
        l1 = np.abs(idx[:, None] - idx[None, :]) / (2.0 * (k - 1))
        exp_pair = float(np.sum(np.outer(p, p) * l1))
        err = abs(exp_pair - u_rps(p))
        max_err_pair = max(max_err_pair, err)
        if err > 1e-12:
            violations += 1

    for _ in range(n_pointwise_trials):
        k = int(rng.choice(ks))
        y1 = int(rng.integers(0, k))
        y2 = int(rng.integers(0, k))
        h2 = np.zeros(k, dtype=np.float64)
        h2[y1] += 0.5
        h2[y2] += 0.5
        lhs = abs(y1 - y2) / (2.0 * (k - 1))
        rhs = 2.0 * u_rps(h2)
        err = abs(lhs - rhs)
        max_err_pointwise = max(max_err_pointwise, err)
        if err > 1e-12:
            violations += 1

    for _ in range(n_emp_trials):
        k = int(rng.choice([2, 3, 4]))
        m = int(rng.choice([1, 2, 3]))
        p = rng.dirichlet(np.ones(k), size=m)
        q = rng.dirichlet(np.ones(k), size=m)
        # Exact sum over all K^M single-rating profiles Y
        true_risk = float(np.mean([sum(p[i, y] * rps_single(q[i], y) for y in range(k)) for i in range(m)]))
        emp_exp = 0.0
        for flat in range(k ** m):
            ys = []
            rem = flat
            for _i in range(m):
                ys.append(rem % k)
                rem //= k
            prob = float(np.prod([p[i, ys[i]] for i in range(m)]))
            emp_risk = float(np.mean([rps_single(q[i], ys[i]) for i in range(m)]))
            emp_exp += prob * emp_risk
        err = abs(emp_exp - true_risk)
        max_err_emp = max(max_err_emp, err)
        if err > 1e-12:
            violations += 1

    report = {
        "total_checks": n_pair_trials + n_pointwise_trials + n_emp_trials,
        "pair_l1_checks": n_pair_trials,
        "pointwise_bessel_checks": n_pointwise_trials,
        "emp_risk_unbiased_checks": n_emp_trials,
        "max_err_pair_l1": max_err_pair,
        "max_err_pointwise_bessel": max_err_pointwise,
        "max_err_emp_risk": max_err_emp,
        "violations": violations,
        "all_passed": violations == 0,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if violations == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
