#!/usr/bin/env python3
"""Deterministic exact-fraction checks for Experiment 73:
R^2 vs. unnormalized MSE vs. squared Pearson correlation (r^2).

Seed: 2026113071
"""
from __future__ import annotations

import math
import random
import sys
from fractions import Fraction

SD_PENALTY_ABS_TOL = 1e-11


def compute_stats(rows: list[tuple[int, int | Fraction, int]]) -> dict[str, Fraction]:
    w_tot = Fraction(sum(w for w, _, _ in rows))
    ex = sum(Fraction(w * x) for w, x, _ in rows) / w_tot
    ey = sum(Fraction(w * y) for w, _, y in rows) / w_tot
    ex2 = sum(Fraction(w * x * x) for w, x, _ in rows) / w_tot
    ey2 = sum(Fraction(w * y * y) for w, _, y in rows) / w_tot
    exy = sum(Fraction(w * x * y) for w, x, y in rows) / w_tot
    mse = sum(Fraction(w * (x - y) * (x - y)) for w, x, y in rows) / w_tot

    var_x = ex2 - ex * ex
    var_y = ey2 - ey * ey
    cov = exy - ex * ey
    r2_score = Fraction(1) - mse / var_y
    pearson_sq = (cov * cov) / (var_x * var_y)
    offset_pen = (ex - ey) * (ex - ey) / var_y
    scale_pen = (var_x - cov) * (var_x - cov) / (var_x * var_y)
    return {
        "w_tot": w_tot,
        "ex": ex,
        "ey": ey,
        "var_x": var_x,
        "var_y": var_y,
        "cov": cov,
        "mse": mse,
        "r2_score": r2_score,
        "pearson_sq": pearson_sq,
        "offset_pen": offset_pen,
        "scale_pen": scale_pen,
    }


def check_witness(label: str, stats: dict[str, Fraction], **expected: int | Fraction) -> None:
    for metric, target in expected.items():
        if stats[metric] != target:
            raise ValueError(f"{label}: expected {metric}={target}, got {stats[metric]}")


def check_score_identities(st: dict[str, Fraction], trial: int) -> None:
    mse_rhs = (st["ex"] - st["ey"]) ** 2 + st["var_x"] + st["var_y"] - 2 * st["cov"]
    if st["mse"] != mse_rhs:
        raise ValueError(f"MSE expansion mismatch on trial {trial}")
    if st["r2_score"] != st["pearson_sq"] - st["offset_pen"] - st["scale_pen"]:
        raise ValueError(f"R2 decomposition mismatch on trial {trial}")
    if st["r2_score"] > st["pearson_sq"]:
        raise ValueError(f"R2 > r^2 on trial {trial}")

    calibrated = st["ex"] == st["ey"] and st["var_x"] == st["cov"]
    if (st["r2_score"] == st["pearson_sq"]) != calibrated:
        raise ValueError(f"Calibration equality mismatch on trial {trial}")

    # Check both parts of sd_penalty_identity against the exact moments.
    sd_x = math.sqrt(float(st["var_x"]))
    sd_y = math.sqrt(float(st["var_y"]))
    r_float = float(st["cov"]) / (sd_x * sd_y)
    if abs(r_float**2 - float(st["pearson_sq"])) > SD_PENALTY_ABS_TOL:
        raise ValueError(f"Float squared correlation mismatch on trial {trial}")
    sd_pen_float = (sd_x / sd_y - r_float) ** 2
    if abs(sd_pen_float - float(st["scale_pen"])) > SD_PENALTY_ABS_TOL:
        raise ValueError(f"Float sqrt scale penalty mismatch on trial {trial}")


def check_perturbed_forecast_order(
    rows: list[tuple[int, int, int]], st: dict[str, Fraction], rng: random.Random, trial: int
) -> None:
    # Double every row weight so the target law is unchanged but W differs.
    rows2 = [(2 * w, x + rng.randint(-2, 2), y) for w, x, y in rows]
    mse2 = sum(Fraction(w * (x - y) * (x - y)) for w, x, y in rows2) / sum(w for w, _, _ in rows2)
    r2_2 = Fraction(1) - mse2 / st["var_y"]
    if (r2_2 >= st["r2_score"]) != (mse2 <= st["mse"]):
        raise ValueError(f"R2/MSE weak order mismatch on trial {trial}")
    if (r2_2 > st["r2_score"]) != (mse2 < st["mse"]):
        raise ValueError(f"R2/MSE strict order mismatch on trial {trial}")


def check_random_laws() -> None:
    rng = random.Random(2026113071)

    checked = 0
    while checked < 500:
        n_rows = rng.randint(2, 8)
        rows = [
            (rng.randint(1, 7), rng.randint(-6, 6), rng.randint(-6, 6))
            for _ in range(n_rows)
        ]
        # Skip if Var(X) == 0 or Var(Y) == 0
        w_tot = sum(w for w, _, _ in rows)
        sx = sum(w * x for w, x, _ in rows)
        sy = sum(w * y for w, _, y in rows)
        vx_num = w_tot * sum(w * x * x for w, x, _ in rows) - sx * sx
        vy_num = w_tot * sum(w * y * y for w, _, y in rows) - sy * sy
        if vx_num <= 0 or vy_num <= 0:
            continue
        checked += 1

        st = compute_stats(rows)
        check_score_identities(st, checked)

        # Recover the normalized identity directly from Lean's raw integer numerators.
        cov_num = w_tot * sum(w * x * y for w, x, y in rows) - sx * sy
        mse_num = w_tot * sum(w * (x - y) ** 2 for w, x, y in rows)
        lhs = vx_num * (vy_num - mse_num)
        rhs = cov_num**2 - vx_num * (sx - sy)**2 - (vx_num - cov_num)**2
        if lhs != rhs or Fraction(lhs, vx_num * vy_num) != st["r2_score"]:
            raise ValueError(f"Cleared-denominator mismatch on trial {checked}")

        check_perturbed_forecast_order(rows, st, rng, checked)

    print(f"PASS random_laws_exact_identities_and_monotonicity: checked={checked}")


def check_concrete_witnesses() -> None:
    # Witness A: affine shift + scale: Y in {0, 2} uniform, f = 2Y + 5
    w_affine = compute_stats([(1, 5, 0), (1, 9, 2)])
    check_witness("w_affine", w_affine,
                  r2_score=-36, pearson_sq=1, cov=2, offset_pen=36, scale_pen=1, mse=37)
    print(
        f"PASS witness_affine_shift_scale: r^2={w_affine['pearson_sq']} "
        f"R^2={w_affine['r2_score']} MSE={w_affine['mse']} "
        f"offset_pen={w_affine['offset_pen']} scale_pen={w_affine['scale_pen']}"
    )

    # Witness B: pure scale: Y in {-1, 1} uniform, f = 3Y
    w_scale = compute_stats([(1, -3, -1), (1, 3, 1)])
    check_witness("w_scale", w_scale,
                  r2_score=-3, pearson_sq=1, cov=3, offset_pen=0, scale_pen=4, mse=4)
    print(
        f"PASS witness_pure_scale: r^2={w_scale['pearson_sq']} "
        f"R^2={w_scale['r2_score']} MSE={w_scale['mse']} "
        f"offset_pen={w_scale['offset_pen']} scale_pen={w_scale['scale_pen']}"
    )

    # Witness C: pure shift: Y in {-1, 1} uniform, f = Y + 2
    w_shift = compute_stats([(1, 1, -1), (1, 3, 1)])
    check_witness("w_shift", w_shift,
                  r2_score=-3, pearson_sq=1, cov=1, offset_pen=4, scale_pen=0, mse=4)
    print(
        f"PASS witness_pure_shift: r^2={w_shift['pearson_sq']} "
        f"R^2={w_shift['r2_score']} MSE={w_shift['mse']} "
        f"offset_pen={w_shift['offset_pen']} scale_pen={w_shift['scale_pen']}"
    )

    # Witness D: noisy OLS-calibrated equality witness with 0 < R^2 = r^2 < 1
    # Y = X + eps, X in {-1, 1} uniform, eps in {-1, 1} independent uniform
    # Joint (X, Y): (-1,-2), (-1,0), (1,0), (1,2)
    w_noisy_cal = compute_stats([(1, -1, -2), (1, -1, 0), (1, 1, 0), (1, 1, 2)])
    check_witness("w_noisy_cal", w_noisy_cal,
                  r2_score=Fraction(1, 2), pearson_sq=Fraction(1, 2), offset_pen=0, scale_pen=0, mse=1)
    print(
        f"PASS witness_noisy_calibrated_equality: r^2={w_noisy_cal['pearson_sq']} "
        f"R^2={w_noisy_cal['r2_score']} MSE={w_noisy_cal['mse']} "
        f"varY={w_noisy_cal['var_y']}"
    )

    # These exact witnesses falsify the three statements, including the sign premise.
    if (w_affine["r2_score"] == w_affine["pearson_sq"] or
            w_scale["r2_score"] == 1 or w_shift["mse"] == 0):
        raise ValueError("A claimed-false implication held for its counterexample")


def check_counterexamples_and_curve() -> None:
    # A negative unit correlation has r² = 1 but gives a scale penalty of 4.
    reversed_sign = compute_stats([(1, 1, -1), (1, -1, 1)])
    check_witness("reversed_sign", reversed_sign,
                  cov=-1, pearson_sq=1, r2_score=-3, scale_pen=4)
    # Translating the noisy equality witness breaks calibration while r² stays 1/2.
    shifted_noisy = compute_stats([(1, 0, -2), (1, 0, 0), (1, 2, 0), (1, 2, 2)])
    check_witness("shifted_noisy", shifted_noisy,
                  r2_score=0, pearson_sq=Fraction(1, 2))

    # Panel A's boundary includes both positive and negative scores away from truth.
    for a, b in [(Fraction(3, 2), 0), (2, 0), (3, 0), (1, 1)]:
        curve = compute_stats([(1, -a + b, -1), (1, a + b, 1)])
        check_witness(f"curve a={a}, b={b}", curve,
                      r2_score=1 - b**2 - (a - 1)**2, cov=a, pearson_sq=1)

    print("PASS counterexamples: r=-1, nonunit r² after a shift, and r=+1 with nonzero error")


def main() -> int:
    check_random_laws()
    check_concrete_witnesses()
    check_counterexamples_and_curve()
    print("ALL 6 CHECK GROUPS PASSED")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        sys.exit(f"FAIL {exc}")
