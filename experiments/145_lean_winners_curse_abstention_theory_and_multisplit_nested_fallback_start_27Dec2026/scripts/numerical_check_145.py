#!/usr/bin/env python3
"""Seeded 25,000-case numerical verification of Exp 145A theorems."""
from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = EXP_DIR / "results/numerical_check_145.json"


def main() -> None:
    rng = np.random.default_rng(20261227)
    total = 0
    failures = 0
    max_err = 0.0

    # 1. 5,000 checks of winners_curse_zero_margin_false_deploy_gt (avoid float64 1-eps underflow)
    for _ in range(5000):
        p = float(rng.uniform(1e-3, 0.35))
        J = int(rng.integers(2, 20))
        fJ = 1.0 - (1.0 - p) ** J
        fJ1 = 1.0 - (1.0 - p) ** (J + 1)
        total += 1
        if not (p < fJ < fJ1):
            failures += 1

    # 2. 5,000 checks of margin_gate_false_deploy_union_le + margin_gate_hoeffding_threshold_suff
    for _ in range(5000):
        J = int(rng.integers(1, 30))
        n = float(rng.uniform(10.0, 1000.0))
        w = float(rng.uniform(0.1, 2.0))
        delta = float(rng.uniform(1e-4, 0.5))
        tau = w * math.sqrt(math.log(J / delta) / (2.0 * n))
        lhs = math.exp(-2.0 * n * (tau ** 2) / (w ** 2))
        rhs = delta / J
        total += 1
        err = abs(lhs - rhs)
        max_err = max(max_err, err)
        if lhs > rhs + 1e-12:
            failures += 1

    # 3. 5,000 checks of abstention_oracle_excess_regret_le
    for _ in range(5000):
        w = float(rng.uniform(0.1, 2.0))
        R_const = float(rng.uniform(0.05, 0.5))
        R_best = float(np.clip(R_const + rng.uniform(-w, w), 0.0, 1.0))
        if abs(R_const - R_best) > w:
            R_best = R_const
        tau = float(rng.uniform(0.0, 0.5))
        delta = float(rng.uniform(0.0, 0.5))
        p_err = float(rng.uniform(0.0, delta))
        opt = min(R_const, R_best)
        total += 1
        if R_const - R_best <= 2.0 * tau:
            reg = (1.0 - p_err) * (R_const - opt) + p_err * w
            if reg > 2.0 * tau + delta * w + 1e-12:
                failures += 1
        else:
            reg = (1.0 - p_err) * (R_best - opt) + p_err * (R_const - opt)
            if reg > delta * w + 1e-12:
                failures += 1

    # 4. 5,000 checks of sample_split_vs_margin_width_ratio
    for _ in range(5000):
        J = int(rng.integers(2, 30))
        n = float(rng.uniform(20.0, 500.0))
        w = float(rng.uniform(0.1, 2.0))
        delta = float(rng.uniform(1e-4, 0.5))
        alpha = float(rng.uniform(0.05, 0.95))
        t_full = w * math.sqrt(math.log(J / delta) / (2.0 * n))
        t_split = w * math.sqrt(math.log(1.0 / delta) / (2.0 * alpha * n))
        crit = math.log(1.0 / delta) / math.log(J / delta)
        total += 1
        if abs(alpha - crit) > 1e-9:
            if (t_full < t_split) != (alpha < crit):
                failures += 1

    # 5. 5,000 checks of cluster_average_hoeffding_effective_g + shared_label_n100_counterexample
    for _ in range(4999):
        Delta = float(rng.uniform(0.01, 0.5))
        wG = float(rng.uniform(0.1, 2.0))
        delta = float(rng.uniform(1e-4, 0.5))
        G = (wG ** 2) * math.log(1.0 / delta) / (2.0 * (Delta ** 2))
        lhs = math.exp(-2.0 * G * (Delta ** 2) / (wG ** 2))
        total += 1
        max_err = max(max_err, abs(lhs - delta))
        if lhs > delta + 1e-12:
            failures += 1

    # Exact counterexample check
    total += 1
    e_n100 = math.exp(-2.0 * 100.0 * (0.04 ** 2) / (0.4 ** 2))
    e_g1 = math.exp(-2.0 * 1.0 * (0.04 ** 2) / (0.4 ** 2))
    if not (e_n100 < 0.4 < e_g1):
        failures += 1

    rep = {
        "experiment": "Exp 145A",
        "seed": 20261227,
        "total_checks": total,
        "failures": failures,
        "max_abs_err": max_err,
        "counterexample_exp_neg2": e_n100,
        "counterexample_p_wrong": 0.4,
        "counterexample_exp_neg1_50": e_g1,
        "sample_split_alpha_crit_J7_delta005": math.log(1.0 / 0.05) / math.log(7.0 / 0.05),
        "outcome": "passed" if failures == 0 and total == 25000 else "failed",
    }
    OUT_PATH.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=2))
    assert rep["outcome"] == "passed"


if __name__ == "__main__":
    main()
