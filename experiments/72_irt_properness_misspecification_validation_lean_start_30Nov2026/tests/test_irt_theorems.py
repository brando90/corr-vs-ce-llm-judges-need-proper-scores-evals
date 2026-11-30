"""Deterministic pytest suite for Experiment 72 (gradients, theorems, refutations, synthetic controls)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

EXP = Path(__file__).resolve().parents[1]
SCRIPTS = EXP / "scripts"
sys.path.insert(0, str(SCRIPTS))
import irt_models as IM  # noqa: E402
import check_irt_theorems as CT  # noqa: E402


def _finite_diff_check(func_and_grad, x0: np.ndarray, eps: float = 1e-6, tol: float = 1e-6) -> None:
    _, grad_analytic = func_and_grad(x0)
    grad_num = np.zeros_like(x0)
    for idx in range(len(x0)):
        xp = x0.copy()
        xm = x0.copy()
        xp[idx] += eps
        xm[idx] -= eps
        fp, _ = func_and_grad(xp)
        fm, _ = func_and_grad(xm)
        grad_num[idx] = (fp - fm) / (2.0 * eps)
    max_err = float(np.max(np.abs(grad_analytic - grad_num)))
    assert max_err < tol, f"Gradient mismatch: max_err={max_err} >= tol={tol}"


@pytest.mark.parametrize("K,dim,positive_a", [(2, 1, True), (2, 1, False), (3, 1, True), (5, 2, False), (5, 3, False)])
def test_analytic_gradients_match_finite_differences(K: int, dim: int, positive_a: bool) -> None:
    rng = np.random.default_rng(1000 + K * 10 + dim + int(positive_a))
    n_items, n_raters = 6, 8
    ii, jj = np.meshgrid(np.arange(n_items), np.arange(n_raters), indexing="ij")
    item_idx = ii.ravel()
    rater_idx = jj.ravel()
    y = rng.integers(0, K, size=len(item_idx))
    weights = rng.uniform(0.3, 2.0, size=len(item_idx))
    l2 = 0.2
    scale = 1.0 / float(np.sum(weights))

    n_th = n_raters * dim
    n_a = n_items * dim
    n_tf = n_items

    def full_obj(vec: np.ndarray):
        th = vec[:n_th].reshape(n_raters, dim)
        a_raw = vec[n_th : n_th + n_a].reshape(n_items, dim)
        tf = vec[n_th + n_a : n_th + n_a + n_tf]
        td = vec[n_th + n_a + n_tf :].reshape(n_items, max(K - 2, 0))
        a = IM.unpack_a(a_raw, positive_a)
        tau = IM.unpack_thresholds(tf, td)
        eta = np.sum(a[item_idx] * th[rater_idx], axis=1)
        nll, g_eta, g_tau_obs = IM._obs_nll_and_local_grads(eta, tau[item_idx], y, weights, K)

        g_th = np.zeros_like(th)
        np.add.at(g_th, rater_idx, g_eta[:, None] * a[item_idx])
        g_a = np.zeros_like(a)
        np.add.at(g_a, item_idx, g_eta[:, None] * th[rater_idx])
        g_a_raw = g_a * IM.sigmoid(a_raw) if positive_a else g_a
        g_tau_item = np.zeros_like(tau)
        np.add.at(g_tau_item, item_idx, g_tau_obs)
        g_tf, g_td = IM._chain_tau_grads(g_tau_item, td)

        pen = 0.5 * l2 * (np.sum(th ** 2) + np.sum(a_raw ** 2) + 0.25 * (np.sum(tf ** 2) + np.sum(td ** 2)))
        g_th += l2 * th
        g_a_raw += l2 * a_raw
        g_tf += 0.25 * l2 * tf
        g_td += 0.25 * l2 * td
        grad = np.concatenate([g_th.ravel(), g_a_raw.ravel(), g_tf.ravel(), g_td.ravel()]) * scale
        return float((nll + pen) * scale), grad

    x0 = rng.normal(0.0, 0.5, size=n_th + n_a + n_tf + n_items * max(K - 2, 0))
    _finite_diff_check(full_obj, x0, tol=1e-6)


def test_theorem_numerics_all_pass_and_deterministic() -> None:
    p1 = subprocess.run([sys.executable, str(SCRIPTS / "check_irt_theorems.py")], capture_output=True, text=True, check=True)
    p2 = subprocess.run([sys.executable, str(SCRIPTS / "check_irt_theorems.py")], capture_output=True, text=True, check=True)
    assert p1.stdout == p2.stdout
    assert "6/6 groups passed (ALL_OK=True)" in p1.stdout


def test_claimed_false_refutations_explicit() -> None:
    # Claimed false 1: unrestricted 1D 2PL (negative a_i allowed) cannot match rank-2 matrix
    # Verify logistic determinant of L = [[0,0],[1,0],[0,1]] is nonzero
    L = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    det = (L[1, 0] - L[0, 0]) * (L[2, 1] - L[0, 1]) - (L[2, 0] - L[0, 0]) * (L[1, 1] - L[0, 1])
    assert abs(det - 1.0) < 1e-12
    # Any 1D 2PL fit on P = sigmoid(L) has strictly positive KL > 0.03
    P = IM.sigmoid(L)
    ii, jj = np.meshgrid(np.arange(2), np.arange(3), indexing="ij")
    item_idx = ii.ravel()
    rater_idx = jj.ravel()
    y_all = np.concatenate([np.ones(6, dtype=np.int64), np.zeros(6, dtype=np.int64)])
    w_all = np.concatenate([P.T.ravel(), (1.0 - P.T).ravel()])
    fit = IM.fit_mirt_grm(
        np.concatenate([item_idx, item_idx]),
        np.concatenate([rater_idx, rater_idx]),
        y_all, 2, 3, 2, dim=1, l2=0.0, positive_a=False, weights=w_all, n_starts=5, seed=7
    )
    q = IM.grm_probs_grid(fit["theta"], fit["a"], fit["tau"])[:, :, 1]
    kl = float(np.sum(P * np.log(P / q) + (1.0 - P) * np.log((1.0 - P) / (1.0 - q))))
    assert kl > 0.03

    # Claimed false 2: 2D MIRT DOES recover P exactly (KL < 1e-8)
    fit2 = IM.fit_mirt_grm(
        np.concatenate([item_idx, item_idx]),
        np.concatenate([rater_idx, rater_idx]),
        y_all, 2, 3, 2, dim=2, l2=0.0, positive_a=False, weights=w_all, n_starts=5, seed=8
    )
    q2 = IM.grm_probs_grid(fit2["theta"], fit2["a"], fit2["tau"])[:, :, 1]
    kl2 = float(np.sum(P * np.log(P / q2) + (1.0 - P) * np.log((1.0 - P) / (1.0 - q2))))
    assert kl2 < 1e-8


def test_bootstrap_and_holm_properties() -> None:
    rng = np.random.default_rng(42)
    a = rng.normal(0.5, 0.1, size=200)
    b = a - 0.15
    clusters = np.repeat(np.arange(50), 4)
    r1 = IM.item_clustered_bootstrap_diff(a, b, clusters, B=500, seed=99)
    r2 = IM.item_clustered_bootstrap_diff(a, b, clusters, B=500, seed=99)
    assert r1 == r2
    assert abs(r1["diff"] - 0.15) < 1e-12
    assert r1["ci"][0] > 0.0 and r1["p_val"] >= 2.0 / (500 + 1) and r1["p_val"] < 0.01
    assert "skill_ci" in r1 and len(r1["skill_ci"]) == 2
    adj = IM.holm_bonferroni([0.04, 0.005, 0.20, 0.02])
    assert np.allclose(adj, [0.08, 0.02, 0.20, 0.06])
