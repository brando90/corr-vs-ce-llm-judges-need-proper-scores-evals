"""Vectorized Multidimensional Graded Response Model (MIRT-GRM) and proper-score utilities.

All models are trained by penalized Maximum Likelihood Estimation (MLE, i.e., cross-entropy)
with exact analytic gradients under L-BFGS-B. Strictly no test-set leakage:
  - fit_mirt_grm fits (theta, a, tau) on a training block (R_train, I_train).
  - fit_rater_thetas_fixed_items fits theta for held-out raters on (R_test, I_train).
  - fit_item_params_fixed_thetas fits (a, tau) for held-out items on (R_train, I_test).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.stats import pearsonr, spearmanr

FLOOR = 1e-6
TAU_GAP = 1e-4
A_POS_FLOOR = 1e-4


def sigmoid(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    out = np.empty_like(x)
    pos = x >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-np.clip(x[pos], -500.0, 500.0)))
    ex = np.exp(np.clip(x[~pos], -500.0, 500.0))
    out[~pos] = ex / (1.0 + ex)
    return out


def softplus(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    return np.where(x > 30.0, x, np.log1p(np.exp(np.clip(x, -500.0, 30.0))))


def floor_probs(q: np.ndarray, eps: float = FLOOR) -> np.ndarray:
    q = np.asarray(q, dtype=np.float64)
    K = q.shape[-1]
    q = np.clip(q, 0.0, 1.0)
    q = q / np.maximum(q.sum(axis=-1, keepdims=True), 1e-15)
    return (1.0 - K * eps) * q + eps


def score_matrix(q: np.ndarray, kind: str) -> np.ndarray:
    """Loss matrix S[i, k] for forecast q [..., K] and realized level k in {0..K-1}."""
    q = np.asarray(q, dtype=np.float64)
    K = q.shape[-1]
    if kind == "brier":
        return (q ** 2).sum(-1, keepdims=True) - 2.0 * q + 1.0
    if kind == "ce":
        return -np.log(np.clip(q, 1e-15, 1.0))
    if kind == "nrps":
        if K < 2:
            raise ValueError("nRPS requires K >= 2")
        Q = np.cumsum(q, axis=-1)[..., : K - 1]
        ind = (np.arange(K)[:, None] <= np.arange(K - 1)[None, :]).astype(np.float64)
        return ((Q[..., None, :] - ind) ** 2).sum(-1) / (K - 1)
    raise ValueError(f"Unknown proper score kind: {kind}")


def risk_items(q: np.ndarray, counts: np.ndarray, kind: str, apply_floor: bool = True) -> np.ndarray:
    """Unbiased per-sample proper risk averaged over each item's ratings: shape [N]."""
    qf = floor_probs(q) if apply_floor else np.asarray(q, dtype=np.float64)
    S = score_matrix(qf, kind)
    c = np.asarray(counts, dtype=np.float64)
    denom = np.maximum(c.sum(axis=-1), 1e-15)
    return (c * S).sum(axis=-1) / denom


def tvd_items(q: np.ndarray, counts: np.ndarray, apply_floor: bool = True) -> np.ndarray:
    """Total variation distance 0.5 * sum_k |q_k - p_emp_k| per item: shape [N]."""
    qf = floor_probs(q) if apply_floor else np.asarray(q, dtype=np.float64)
    c = np.asarray(counts, dtype=np.float64)
    p_emp = c / np.maximum(c.sum(axis=-1, keepdims=True), 1e-15)
    return 0.5 * np.abs(qf - p_emp).sum(axis=-1)


def skill_score(risk: float, base_risk: float) -> float:
    return float(1.0 - risk / base_risk) if base_risk > 0 else 0.0


def safe_pearson(x: np.ndarray, y: np.ndarray) -> float:
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    if len(x) < 2 or np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    return float(pearsonr(x, y)[0])


def safe_spearman(x: np.ndarray, y: np.ndarray) -> float:
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    if len(x) < 2 or np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    return float(spearmanr(x, y)[0])


def unpack_thresholds(tau_first: np.ndarray, tau_deltas: np.ndarray) -> np.ndarray:
    """Convert [n_items] tau_first and [n_items, K-2] raw deltas -> ordered [n_items, K-1]."""
    n_items = tau_first.shape[0]
    K_minus_1 = 1 + (tau_deltas.shape[1] if tau_deltas.ndim == 2 else 0)
    tau = np.empty((n_items, K_minus_1), dtype=np.float64)
    tau[:, 0] = tau_first
    if K_minus_1 > 1:
        gaps = softplus(tau_deltas) + TAU_GAP
        tau[:, 1:] = tau_first[:, None] + np.cumsum(gaps, axis=1)
    return tau


def unpack_a(a_raw: np.ndarray, positive_a: bool) -> np.ndarray:
    """If positive_a (1D only), map R -> (A_POS_FLOOR, inf) via softplus."""
    if positive_a:
        if a_raw.shape[1] != 1:
            raise ValueError("positive_a is supported only for dim == 1")
        return softplus(a_raw) + A_POS_FLOOR
    return a_raw


def grm_probs_pairwise(
    theta: np.ndarray,
    a: np.ndarray,
    tau: np.ndarray,
    item_idx: np.ndarray,
    rater_idx: np.ndarray,
) -> np.ndarray:
    """Compute category probability matrix [N_obs, K] for each (item, rater) pair."""
    K = tau.shape[1] + 1
    eta = np.sum(a[item_idx] * theta[rater_idx], axis=1)  # [N_obs]
    cum = sigmoid(eta[:, None] - tau[item_idx])  # [N_obs, K-1] = P(Y >= m) for m=1..K-1
    probs = np.empty((len(eta), K), dtype=np.float64)
    probs[:, 0] = 1.0 - cum[:, 0]
    if K > 2:
        probs[:, 1 : K - 1] = cum[:, :-1] - cum[:, 1:]
    probs[:, K - 1] = cum[:, -1]
    return probs


def grm_probs_grid(theta: np.ndarray, a: np.ndarray, tau: np.ndarray) -> np.ndarray:
    """Compute full [n_raters, n_items, K] probability array."""
    K = tau.shape[1] + 1
    eta = theta @ a.T  # [n_raters, n_items]
    cum = sigmoid(eta[..., None] - tau[None, :, :])  # [n_raters, n_items, K-1]
    probs = np.empty((*eta.shape, K), dtype=np.float64)
    probs[..., 0] = 1.0 - cum[..., 0]
    if K > 2:
        probs[..., 1 : K - 1] = cum[..., :-1] - cum[..., 1:]
    probs[..., K - 1] = cum[..., -1]
    return probs


def _obs_nll_and_local_grads(
    eta: np.ndarray,
    tau_obs: np.ndarray,
    y: np.ndarray,
    weights: np.ndarray | None,
    K: int,
) -> tuple[float, np.ndarray, np.ndarray]:
    """Exact NLL and derivatives w.r.t. eta [N_obs] and tau_obs [N_obs, K-1]."""
    n_obs = len(eta)
    cum = sigmoid(eta[:, None] - tau_obs)  # [N_obs, K-1]
    # Pad cum with 1 on left and 0 on right for vectorized indexing
    q_pad = np.empty((n_obs, K + 1), dtype=np.float64)
    q_pad[:, 0] = 1.0
    q_pad[:, 1:K] = cum
    q_pad[:, K] = 0.0

    idx = np.arange(n_obs)
    q_hi = q_pad[idx, y]
    q_lo = q_pad[idx, y + 1]
    p = q_hi - q_lo
    p_safe = p + 1e-15

    w = np.ones(n_obs, dtype=np.float64) if weights is None else weights
    nll = float(-np.sum(w * np.log(p_safe)))

    inv_p = -w / p_safe
    s_hi = q_hi * (1.0 - q_hi)  # 0 when y == 0 (q_hi == 1)
    s_lo = q_lo * (1.0 - q_lo)  # 0 when y == K-1 (q_lo == 0)

    grad_eta = inv_p * (s_hi - s_lo)
    grad_tau = np.zeros((n_obs, K - 1), dtype=np.float64)
    m_hi = y > 0
    if np.any(m_hi):
        grad_tau[idx[m_hi], y[m_hi] - 1] += -inv_p[m_hi] * s_hi[m_hi]
    m_lo = y < K - 1
    if np.any(m_lo):
        grad_tau[idx[m_lo], y[m_lo]] += inv_p[m_lo] * s_lo[m_lo]

    return nll, grad_eta, grad_tau


def _chain_tau_grads(
    grad_tau_item: np.ndarray, tau_deltas: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Map [n_items, K-1] dL/dtau -> (dL/dtau_first, dL/dtau_deltas)."""
    grad_tau_first = grad_tau_item.sum(axis=1)
    if tau_deltas.shape[1] == 0:
        return grad_tau_first, np.zeros_like(tau_deltas)
    # reverse cumsum over k >= r+1
    rev_cum = np.cumsum(grad_tau_item[:, 1:][:, ::-1], axis=1)[:, ::-1]
    grad_deltas = rev_cum * sigmoid(tau_deltas)
    return grad_tau_first, grad_deltas


def fit_mirt_grm(
    item_idx: np.ndarray,
    rater_idx: np.ndarray,
    y: np.ndarray,
    n_items: int,
    n_raters: int,
    K: int,
    dim: int = 1,
    l2: float = 0.2,
    positive_a: bool = True,
    n_starts: int = 3,
    maxiter: int = 400,
    seed: int = 20261130,
    weights: np.ndarray | None = None,
) -> dict:
    """Fit full (theta, a, tau) by penalized MLE using exact analytic gradients."""
    item_idx = np.asarray(item_idx, dtype=np.int64)
    rater_idx = np.asarray(rater_idx, dtype=np.int64)
    y = np.asarray(y, dtype=np.int64)
    total_w = float(len(y) if weights is None else np.sum(weights))
    scale = 1.0 / max(total_w, 1.0)

    n_theta = n_raters * dim
    n_a = n_items * dim
    n_tf = n_items
    n_td = n_items * max(K - 2, 0)

    def unpack_vec(vec: np.ndarray):
        p1 = n_theta
        p2 = p1 + n_a
        p3 = p2 + n_tf
        theta = vec[:p1].reshape(n_raters, dim)
        a_raw = vec[p1:p2].reshape(n_items, dim)
        tf = vec[p2:p3]
        td = vec[p3:].reshape(n_items, max(K - 2, 0))
        return theta, a_raw, tf, td

    def obj_and_grad(vec: np.ndarray):
        theta, a_raw, tf, td = unpack_vec(vec)
        a = unpack_a(a_raw, positive_a)
        tau = unpack_thresholds(tf, td)

        th_obs = theta[rater_idx]
        a_obs = a[item_idx]
        eta = np.sum(a_obs * th_obs, axis=1)
        nll, g_eta, g_tau_obs = _obs_nll_and_local_grads(eta, tau[item_idx], y, weights, K)

        g_th = np.zeros_like(theta)
        np.add.at(g_th, rater_idx, g_eta[:, None] * a_obs)

        g_a = np.zeros_like(a)
        np.add.at(g_a, item_idx, g_eta[:, None] * th_obs)
        g_a_raw = g_a * sigmoid(a_raw) if positive_a else g_a

        g_tau_item = np.zeros_like(tau)
        np.add.at(g_tau_item, item_idx, g_tau_obs)
        g_tf, g_td = _chain_tau_grads(g_tau_item, td)

        # L2 penalty on theta, a_raw, and weak penalty (0.25x) on thresholds
        pen = 0.5 * l2 * (
            np.sum(theta ** 2) + np.sum(a_raw ** 2) + 0.25 * (np.sum(tf ** 2) + np.sum(td ** 2))
        )
        g_th += l2 * theta
        g_a_raw += l2 * a_raw
        g_tf += 0.25 * l2 * tf
        g_td += 0.25 * l2 * td

        loss = (nll + pen) * scale
        grad = np.concatenate([g_th.ravel(), g_a_raw.ravel(), g_tf.ravel(), g_td.ravel()]) * scale
        return float(loss), grad

    rng = np.random.default_rng(seed)
    best_res = None
    for s in range(n_starts):
        if s == 0:
            th0 = np.zeros((n_raters, dim))
            if dim == 1:
                a0 = np.zeros((n_items, 1)) if positive_a else np.ones((n_items, 1))
            else:
                a0 = 0.25 * rng.standard_normal((n_items, dim))
            tf0 = np.zeros(n_items)
            td0 = np.zeros((n_items, max(K - 2, 0)))
        else:
            th0 = 0.35 * rng.standard_normal((n_raters, dim))
            a0 = 0.35 * rng.standard_normal((n_items, dim))
            tf0 = 0.2 * rng.standard_normal(n_items)
            td0 = 0.2 * rng.standard_normal((n_items, max(K - 2, 0)))
        x0 = np.concatenate([th0.ravel(), a0.ravel(), tf0.ravel(), td0.ravel()])
        res = minimize(obj_and_grad, x0, jac=True, method="L-BFGS-B", options={"maxiter": maxiter, "ftol": 1e-11})
        if best_res is None or res.fun < best_res.fun:
            best_res = res

    theta, a_raw, tf, td = unpack_vec(best_res.x)
    return {
        "theta": theta,
        "a_raw": a_raw,
        "a": unpack_a(a_raw, positive_a),
        "tau_first": tf,
        "tau_deltas": td,
        "tau": unpack_thresholds(tf, td),
        "fun": float(best_res.fun),
        "nit": int(best_res.nit),
        "success": bool(best_res.success),
        "dim": dim,
        "positive_a": positive_a,
        "l2": l2,
    }


def fit_rater_thetas_fixed_items(
    item_idx: np.ndarray,
    rater_idx: np.ndarray,
    y: np.ndarray,
    n_raters: int,
    a: np.ndarray,
    tau: np.ndarray,
    l2: float = 0.2,
    maxiter: int = 300,
    weights: np.ndarray | None = None,
) -> np.ndarray:
    """Convex MLE inference of held-out rater traits theta given fixed (a, tau)."""
    dim = a.shape[1]
    K = tau.shape[1] + 1
    if len(y) == 0:
        return np.zeros((n_raters, dim), dtype=np.float64)

    item_idx = np.asarray(item_idx, dtype=np.int64)
    rater_idx = np.asarray(rater_idx, dtype=np.int64)
    y = np.asarray(y, dtype=np.int64)
    total_w = float(len(y) if weights is None else np.sum(weights))
    scale = 1.0 / max(total_w, 1.0)
    a_obs = a[item_idx]
    tau_obs = tau[item_idx]

    def obj_and_grad(vec: np.ndarray):
        theta = vec.reshape(n_raters, dim)
        eta = np.sum(a_obs * theta[rater_idx], axis=1)
        nll, g_eta, _ = _obs_nll_and_local_grads(eta, tau_obs, y, weights, K)
        g_th = np.zeros_like(theta)
        np.add.at(g_th, rater_idx, g_eta[:, None] * a_obs)
        pen = 0.5 * l2 * np.sum(theta ** 2)
        g_th += l2 * theta
        return float((nll + pen) * scale), (g_th.ravel() * scale)

    res = minimize(obj_and_grad, np.zeros(n_raters * dim), jac=True, method="L-BFGS-B", options={"maxiter": maxiter, "ftol": 1e-11})
    return res.x.reshape(n_raters, dim)


def fit_item_params_fixed_thetas(
    item_idx: np.ndarray,
    rater_idx: np.ndarray,
    y: np.ndarray,
    n_items: int,
    K: int,
    theta: np.ndarray,
    l2: float = 0.2,
    positive_a: bool = True,
    n_starts: int = 3,
    maxiter: int = 350,
    seed: int = 20261130,
    weights: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Infer held-out item (a, tau) given fixed training rater traits theta."""
    dim = theta.shape[1]
    if len(y) == 0:
        a = np.ones((n_items, dim)) if (dim == 1 and positive_a) else np.zeros((n_items, dim))
        tau = np.tile(np.linspace(-1.0, 1.0, K - 1), (n_items, 1)) if K > 1 else np.zeros((n_items, 0))
        return a, tau

    item_idx = np.asarray(item_idx, dtype=np.int64)
    rater_idx = np.asarray(rater_idx, dtype=np.int64)
    y = np.asarray(y, dtype=np.int64)
    total_w = float(len(y) if weights is None else np.sum(weights))
    scale = 1.0 / max(total_w, 1.0)
    th_obs = theta[rater_idx]
    n_a = n_items * dim
    n_tf = n_items
    n_td = n_items * max(K - 2, 0)

    def unpack_vec(vec: np.ndarray):
        a_raw = vec[:n_a].reshape(n_items, dim)
        tf = vec[n_a : n_a + n_tf]
        td = vec[n_a + n_tf :].reshape(n_items, max(K - 2, 0))
        return a_raw, tf, td

    def obj_and_grad(vec: np.ndarray):
        a_raw, tf, td = unpack_vec(vec)
        a = unpack_a(a_raw, positive_a)
        tau = unpack_thresholds(tf, td)
        eta = np.sum(a[item_idx] * th_obs, axis=1)
        nll, g_eta, g_tau_obs = _obs_nll_and_local_grads(eta, tau[item_idx], y, weights, K)

        g_a = np.zeros_like(a)
        np.add.at(g_a, item_idx, g_eta[:, None] * th_obs)
        g_a_raw = g_a * sigmoid(a_raw) if positive_a else g_a

        g_tau_item = np.zeros_like(tau)
        np.add.at(g_tau_item, item_idx, g_tau_obs)
        g_tf, g_td = _chain_tau_grads(g_tau_item, td)

        pen = 0.5 * l2 * (np.sum(a_raw ** 2) + 0.25 * (np.sum(tf ** 2) + np.sum(td ** 2)))
        g_a_raw += l2 * a_raw
        g_tf += 0.25 * l2 * tf
        g_td += 0.25 * l2 * td

        loss = (nll + pen) * scale
        grad = np.concatenate([g_a_raw.ravel(), g_tf.ravel(), g_td.ravel()]) * scale
        return float(loss), grad

    rng = np.random.default_rng(seed)
    best_res = None
    for s in range(n_starts):
        if s == 0:
            a0 = np.zeros((n_items, dim)) if (dim == 1 and positive_a) else (0.1 * np.ones((n_items, dim)))
            tf0 = np.zeros(n_items)
            td0 = np.zeros((n_items, max(K - 2, 0)))
        else:
            a0 = 0.3 * rng.standard_normal((n_items, dim))
            tf0 = 0.2 * rng.standard_normal(n_items)
            td0 = 0.2 * rng.standard_normal((n_items, max(K - 2, 0)))
        x0 = np.concatenate([a0.ravel(), tf0.ravel(), td0.ravel()])
        res = minimize(obj_and_grad, x0, jac=True, method="L-BFGS-B", options={"maxiter": maxiter, "ftol": 1e-11})
        if best_res is None or res.fun < best_res.fun:
            best_res = res

    a_raw, tf, td = unpack_vec(best_res.x)
    return unpack_a(a_raw, positive_a), unpack_thresholds(tf, td)


def predict_marginal_item_probs(theta_pop: np.ndarray, a: np.ndarray, tau: np.ndarray) -> np.ndarray:
    """Marginalize item response curve over empirical population distribution of theta_pop: [n_items, K]."""
    grid = grm_probs_grid(theta_pop, a, tau)  # [N_pop, n_items, K]
    return grid.mean(axis=0)


def item_clustered_bootstrap_diff(
    vals_a: np.ndarray,
    vals_b: np.ndarray,
    clusters: np.ndarray,
    B: int = 10000,
    seed: int | np.random.SeedSequence = 20261130,
) -> dict:
    """Paired cluster bootstrap on diff = vals_a - vals_b (clusters resampled with replacement).

    Uses Phipson-Smyth (r + 1) / (B + 1) two-sided p-value (never returns literal 0.0)
    and computes paired bootstrap skill CIs via 1 - boot_a / boot_b when boot_b > 0.
    """
    vals_a = np.asarray(vals_a, dtype=np.float64)
    vals_b = np.asarray(vals_b, dtype=np.float64)
    diff = vals_a - vals_b
    clusters = np.asarray(clusters)
    uniq, inv = np.unique(clusters, return_inverse=True)
    G = len(uniq)

    # Aggregate cluster sums and counts for fast vectorized bootstrap
    csum_d = np.bincount(inv, weights=diff, minlength=G)
    csum_a = np.bincount(inv, weights=vals_a, minlength=G)
    csum_b = np.bincount(inv, weights=vals_b, minlength=G)
    ccount = np.bincount(inv, minlength=G).astype(np.float64)

    point_a = float(vals_a.mean())
    point_b = float(vals_b.mean())
    point_d = float(diff.mean())

    rng = np.random.default_rng(seed)
    boot_d_chunks = []
    boot_a_chunks = []
    boot_b_chunks = []
    chunk_size = 2000
    done = 0
    while done < B:
        bs = min(chunk_size, B - done)
        idx = rng.integers(0, G, size=(bs, G))
        denom = np.maximum(ccount[idx].sum(axis=1), 1.0)
        boot_d_chunks.append(csum_d[idx].sum(axis=1) / denom)
        boot_a_chunks.append(csum_a[idx].sum(axis=1) / denom)
        boot_b_chunks.append(csum_b[idx].sum(axis=1) / denom)
        done += bs

    boot_d = np.concatenate(boot_d_chunks)
    boot_a = np.concatenate(boot_a_chunks)
    boot_b = np.concatenate(boot_b_chunks)

    lo, hi = np.percentile(boot_d, [2.5, 97.5])
    lo_a, hi_a = np.percentile(boot_a, [2.5, 97.5])
    lo_b, hi_b = np.percentile(boot_b, [2.5, 97.5])
    if np.all(boot_b > 0.0):
        boot_sk = 1.0 - boot_a / boot_b
        lo_sk, hi_sk = np.percentile(boot_sk, [2.5, 97.5])
        skill_ci = [float(lo_sk), float(hi_sk)]
    else:
        skill_ci = None
    r_le = int(np.sum(boot_d <= 0.0))
    r_ge = int(np.sum(boot_d >= 0.0))
    p_two = float(min(1.0, 2.0 * (min(r_le, r_ge) + 1) / (B + 1)))
    out = {
        "mean_a": point_a,
        "ci_a": [float(lo_a), float(hi_a)],
        "mean_b": point_b,
        "ci_b": [float(lo_b), float(hi_b)],
        "diff": point_d,
        "ci": [float(lo), float(hi)],
        "p_val": p_two,
        "B": B,
        "n_clusters": G,
        "n_obs": int(len(diff)),
    }
    if skill_ci is not None:
        out["skill_ci"] = skill_ci
    return out


def holm_bonferroni(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running_max = max(running_max, val)
        adj[idx] = running_max
    return adj
