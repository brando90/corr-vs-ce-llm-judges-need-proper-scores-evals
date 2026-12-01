"""Deterministic unit and integration tests for Experiment 82 (Pavlick 2019 CRPS)."""
from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from sklearn.model_selection import GroupKFold

EXP_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = EXP_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import run_exp82  # noqa: E402


def frac_cdf(p: list[Fraction], k: int) -> Fraction:
    return sum(p[: k + 1], Fraction(0))


def frac_grid_crps(z: list[Fraction], q: list[Fraction], r: int) -> Fraction:
    n = len(z) - 1
    total = Fraction(0)
    for k in range(n):
        ind = Fraction(1) if r <= k else Fraction(0)
        diff = frac_cdf(q, k) - ind
        total += (z[k + 1] - z[k]) * diff * diff
    return total


def frac_kernel_crps(z: list[Fraction], q: list[Fraction], r: int) -> Fraction:
    m = len(z)
    t1 = sum((q[j] * abs(z[j] - z[r]) for j in range(m)), Fraction(0))
    t2 = Fraction(0)
    for i in range(m):
        for j in range(m):
            t2 += q[i] * q[j] * abs(z[i] - z[j])
    return t1 - t2 / Fraction(2)


def test_exact_rational_grid_crps_kernel_and_strict_propriety_50_grids() -> None:
    """Exact Fraction verification of grid_crps_eq_kernel & grid_crps_strictly_proper on 50 random non-uniform grids."""
    rng = np.random.default_rng(20261201)
    for _ in range(50):
        m = int(rng.integers(2, 8))
        steps = [Fraction(int(rng.integers(1, 20)), int(rng.integers(1, 7))) for _ in range(m - 1)]
        z = [Fraction(int(rng.integers(-50, 10)), 1)]
        for s in steps:
            z.append(z[-1] + s)

        raw_p = [int(rng.integers(1, 30)) for _ in range(m)]
        raw_q = [int(rng.integers(1, 30)) for _ in range(m)]
        if raw_p == raw_q:
            raw_q[0] += 1
        sp = sum(raw_p)
        sq = sum(raw_q)
        p = [Fraction(x, sp) for x in raw_p]
        q = [Fraction(x, sq) for x in raw_q]

        for r in range(m):
            assert frac_grid_crps(z, q, r) == frac_kernel_crps(z, q, r)

        exp_q = sum((p[r] * frac_grid_crps(z, q, r) for r in range(m)), Fraction(0))
        exp_p = sum((p[r] * frac_grid_crps(z, p, r) for r in range(m)), Fraction(0))
        expected_excess = sum(
            ((z[k + 1] - z[k]) * (frac_cdf(q, k) - frac_cdf(p, k)) ** 2 for k in range(m - 1)),
            Fraction(0),
        )
        assert exp_q - exp_p == expected_excess
        assert expected_excess > Fraction(0)


def test_exact_lean_witnesses_and_claimed_false_failures() -> None:
    """Verify exact Lean witnesses and assert claimed-false identification statements fail."""
    # Witness 1: (-50, 0, 50), bimodal p = (1/2, 0, 1/2) vs point mass q = (0, 1, 0)
    z1 = [Fraction(-50), Fraction(0), Fraction(50)]
    p1 = [Fraction(1, 2), Fraction(0), Fraction(1, 2)]
    q1 = [Fraction(0), Fraction(1), Fraction(0)]
    mean_p1 = sum((z1[i] * p1[i] for i in range(3)), Fraction(0))
    mean_q1 = sum((z1[i] * q1[i] for i in range(3)), Fraction(0))
    assert mean_p1 == mean_q1 == Fraction(0)

    exp_crps_p1 = sum((p1[r] * frac_grid_crps(z1, p1, r) for r in range(3)), Fraction(0))
    exp_crps_q1 = sum((p1[r] * frac_grid_crps(z1, q1, r) for r in range(3)), Fraction(0))
    assert exp_crps_p1 == Fraction(25)
    assert exp_crps_q1 == Fraction(50)
    assert exp_crps_q1 != exp_crps_p1  # Equal mean != equal CRPS

    # Witness 2: (-50, -25, 0, 25, 50), p2 = (1/8, 0, 3/4, 0, 1/8) vs q2 = (0, 1/2, 0, 1/2, 0)
    z2 = [Fraction(-50), Fraction(-25), Fraction(0), Fraction(25), Fraction(50)]
    p2 = [Fraction(1, 8), Fraction(0), Fraction(3, 4), Fraction(0), Fraction(1, 8)]
    q2 = [Fraction(0), Fraction(1, 2), Fraction(0), Fraction(1, 2), Fraction(0)]
    assert sum((z2[i] * p2[i] for i in range(5)), Fraction(0)) == Fraction(0)
    assert sum((z2[i] * q2[i] for i in range(5)), Fraction(0)) == Fraction(0)
    assert sum((z2[i] ** 2 * p2[i] for i in range(5)), Fraction(0)) == Fraction(625)
    assert sum((z2[i] ** 2 * q2[i] for i in range(5)), Fraction(0)) == Fraction(625)
    exp_crps_p2 = sum((p2[r] * frac_grid_crps(z2, p2, r) for r in range(5)), Fraction(0))
    exp_crps_q2 = sum((p2[r] * frac_grid_crps(z2, q2, r) for r in range(5)), Fraction(0))
    assert exp_crps_q2 - exp_crps_p2 == Fraction(125, 16)
    assert exp_crps_q2 != exp_crps_p2  # Equal mean AND variance != equal CRPS

    # Independent check of Theorem 5: joint-law single-rating unbiasedness over correlated draws
    # 2 items, 3 grid points, 4 correlated joint scenarios with weights w summing to 1
    z_joint = [Fraction(-50), Fraction(0), Fraction(50)]
    q_joint = [
        [Fraction(1, 3), Fraction(1, 2), Fraction(1, 6)],
        [Fraction(1, 5), Fraction(1, 5), Fraction(3, 5)],
    ]
    scenarios = [
        (Fraction(1, 6), (0, 2)),
        (Fraction(1, 3), (1, 0)),
        (Fraction(1, 4), (2, 1)),
        (Fraction(1, 4), (0, 0)),
    ]
    assert sum((w_s for w_s, _ in scenarios), Fraction(0)) == Fraction(1)
    marg = [[Fraction(0), Fraction(0), Fraction(0)] for _ in range(2)]
    for w_s, (r0, r1) in scenarios:
        marg[0][r0] += w_s
        marg[1][r1] += w_s
    lhs = sum(
        (
            w_s
            * (frac_grid_crps(z_joint, q_joint[0], r0) + frac_grid_crps(z_joint, q_joint[1], r1))
            / Fraction(2)
            for w_s, (r0, r1) in scenarios
        ),
        Fraction(0),
    )
    rhs = sum(
        (
            sum((marg[m][r] * frac_grid_crps(z_joint, q_joint[m], r) for r in range(3)), Fraction(0))
            for m in range(2)
        ),
        Fraction(0),
    ) / Fraction(2)
    assert lhs == rhs

    # Claimed-false test: Pearson r does NOT identify the true noisy draw over collapsed point mean
    # On 2 items with X in {0, 1}, item 0 has Y in {-10, +10} equiprobably, item 1 has Y in {+10, +30} equiprobably
    # Point means are (0, 20); single truthful draw Y_draw has extra variance -> lower Corr with Y_target
    means = np.array([0.0, 20.0] * 100)
    rng = np.random.default_rng(20261201)
    y_target = means + rng.choice([-10.0, 10.0], size=means.size)
    y_draw = means + rng.choice([-10.0, 10.0], size=means.size)
    r_mean = np.corrcoef(means, y_target)[0, 1]
    r_draw = np.corrcoef(y_draw, y_target)[0, 1]
    assert r_mean > r_draw


def test_numerical_crps_and_pearson_gradient() -> None:
    """Verify fast CDF CRPS == kernel CRPS, Gaussian CRPS == fine quadrature, and Pearson grad == finite diff."""
    rng = np.random.default_rng(20261201)
    for _ in range(50):
        m = int(rng.integers(2, 25))
        pts = rng.uniform(-50.0, 50.0, size=m)
        if m >= 4:
            pts[0] = pts[1]  # duplicate point stress test
        w = rng.uniform(0.1, 3.0, size=m)
        w = w / np.sum(w)
        ys = np.array([np.min(pts) - 7.5, pts[0], float(np.mean(pts)), pts[-1], np.max(pts) + 7.5])
        fast = run_exp82.crps_empirical_cdf_many(pts, w, ys)
        exact = np.array([run_exp82.crps_empirical_kernel(pts, w, float(y)) for y in ys])
        assert np.allclose(fast, exact, atol=1e-11, rtol=0.0)

    # Gaussian CRPS vs adaptive Gaussian quadrature split cleanly at y_test
    mu, sigma, y_test = -7.3, 14.2, 11.4
    from scipy.integrate import quad
    from scipy.stats import norm

    left_int, _ = quad(lambda t: norm.cdf((t - mu) / sigma) ** 2, mu - 10.0 * sigma, y_test)
    right_int, _ = quad(lambda t: (norm.cdf((t - mu) / sigma) - 1.0) ** 2, y_test, mu + 10.0 * sigma)
    crps_quad = float(left_int + right_int)
    crps_closed = float(run_exp82.crps_gaussian(np.array([mu]), np.array([sigma]), np.array([y_test]))[0])
    assert abs(crps_closed - crps_quad) < 1e-8

    # L-BFGS-B Pearson objective analytical gradient vs central finite differences
    X = rng.normal(size=(40, 12))
    y = rng.normal(scale=20.0, size=40)
    yc = y - np.mean(y)
    yn = float(np.linalg.norm(yc))
    w = rng.normal(size=12)
    _, grad = run_exp82.pearson_linear_obj_grad(w, X, yc, yn, l2_reg=0.01)
    eps = 1e-6
    fd = np.empty_like(w)
    for j in range(w.shape[0]):
        e = np.zeros_like(w)
        e[j] = eps
        lp, _ = run_exp82.pearson_linear_obj_grad(w + e, X, yc, yn, l2_reg=0.01)
        lm, _ = run_exp82.pearson_linear_obj_grad(w - e, X, yc, yn, l2_reg=0.01)
        fd[j] = (lp - lm) / (2.0 * eps)
    assert np.allclose(grad, fd, atol=1e-6, rtol=0.0)


def test_real_data_leak_free_ties_and_reconstruction() -> None:
    """Check raw file SHA-256, 0 premise leakage across Design B folds, exact scalar ties, and CRPS reconstruction."""
    results_path = EXP_DIR / "results" / "exp82_results.json"
    data_path = EXP_DIR / "data" / "preprocessed-data.jsonl"
    payload = json.loads(results_path.read_text(encoding="utf-8"))
    raw_bytes = data_path.read_bytes()
    assert hashlib.sha256(raw_bytes).hexdigest() == payload["dataset"]["sha256"]

    rows = [json.loads(line) for line in raw_bytes.decode("utf-8").splitlines() if line.strip()]
    assert len(rows) == 496
    groups = np.asarray([r["premise"].strip().lower() for r in rows])
    assert len(set(groups.tolist())) == 490 == payload["dataset"]["n_unique_normalized_premises"]

    # Zero premise overlap in 5-fold GroupKFold
    gkf = GroupKFold(n_splits=5)
    for tr, te in gkf.split(rows, groups=groups):
        assert len(set(groups[tr].tolist()) & set(groups[te].tolist())) == 0

    # Independent reconstruction of Design A single-rating CRPS and scalar tie check
    rng = np.random.default_rng(run_exp82.SEED)
    y_single = []
    crps_emp = []
    crps_gauss = []
    crps_pm = []
    mu_a_arr = []
    for r in rows:
        perm = rng.permutation(np.asarray(r["labels"], dtype=np.float64))
        ys = float(perm[0])
        n_a = (perm.shape[0] - 1) // 2
        a_i = perm[1 : 1 + n_a]
        mu = float(np.mean(a_i))
        sd = float(np.std(a_i, ddof=0))
        w = np.full(n_a, 1.0 / n_a)
        y_single.append(ys)
        mu_a_arr.append(mu)
        crps_emp.append(float(run_exp82.crps_empirical_cdf_many(a_i, w, np.array([ys]))[0]))
        crps_gauss.append(float(run_exp82.crps_gaussian(np.array([mu]), np.array([sd]), np.array([ys]))[0]))
        crps_pm.append(abs(ys - mu))

    da = payload["design_a"]["methods"]
    assert abs(float(np.mean(crps_emp)) - da["Oracle-Emp"]["crps_single"]["mean"]) < 1e-12
    assert abs(float(np.mean(crps_gauss)) - da["Oracle-Gauss"]["crps_single"]["mean"]) < 1e-12
    assert abs(float(np.mean(crps_pm)) - da["Point-Mean"]["crps_single"]["mean"]) < 1e-12

    for metric in ("mse_single", "pearson_single", "spearman_single", "kendall_single"):
        v_emp = da["Oracle-Emp"][metric]["mean"]
        v_gauss = da["Oracle-Gauss"][metric]["mean"]
        v_pm = da["Point-Mean"][metric]["mean"]
        assert abs(v_emp - v_pm) < 1e-12
        assert abs(v_gauss - v_pm) < 1e-12
