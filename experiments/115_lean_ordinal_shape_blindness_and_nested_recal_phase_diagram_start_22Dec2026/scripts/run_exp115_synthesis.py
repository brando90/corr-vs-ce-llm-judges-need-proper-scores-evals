#!/usr/bin/env python3
"""Exp 115B: Real-Judge Mean-Matched Dispersion Audit (K>=3) & Leak-Free 5-Fold Nested CV Recalibration Phase Diagram.

Read-only post hoc mechanism synthesis across frozen frontier & open-weight datasets:
  - Exp 112/112b HelpSteer2 (Frontier-6, K=5, prompt-cluster-disjoint)
  - Exp 113A FRANK CNN/DM (Frontier-6, K=2, article-cluster-disjoint)
  - Exp 114 Arena 140k (Frontier-6, K=3, battle-disjoint)
  - Exp 111 CodeSpec-S45 (All-11, K=6, Audit A only)
  - Exp 94 4 open-weight sets (Humicroedit K=4, SBIC K=3, DynaSent R1/R2 K=3)
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import rankdata

EXP115_DIR = Path(__file__).resolve().parents[1]
REPO = EXP115_DIR.parents[1]
RESULTS_DIR = EXP115_DIR / "results"
EPS_FLOOR = 1e-6


def floor_renorm(p: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=np.float64), 0.0, None)
    k = p.shape[-1]
    s = p.sum(axis=-1, keepdims=True)
    p = np.where(s > 0, p / np.where(s > 0, s, 1.0), 1.0 / k)
    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    return p / p.sum(axis=-1, keepdims=True)


def rps_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return np.mean(f * f - 2.0 * f * g + g, axis=-1)


def pearson_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(x, y)[0, 1])


def spearman_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.max(vals)
    if not np.isfinite(m):
        return int(rng.integers(len(vals)))
    c = np.where(vals >= m - 1e-12)[0]
    return int(rng.choice(c))


def mean_matched_adjacent(mu: np.ndarray, K: int) -> np.ndarray:
    """Exact sharp adjacent-pair distribution on {0..K-1} matching expected grade mu."""
    mu_c = np.clip(mu, 0.0, float(K - 1))
    lo = np.floor(mu_c).astype(np.int64)
    lo = np.minimum(lo, K - 2)
    hi = lo + 1
    frac = mu_c - lo
    out = np.zeros((*mu.shape, K), dtype=np.float64)
    idx_prefix = np.indices(mu.shape)
    out[(*idx_prefix, lo)] = 1.0 - frac
    out[(*idx_prefix, hi)] = frac
    return out


def mean_matched_maxent(mu: np.ndarray, K: int, iters: int = 75) -> np.ndarray:
    """Exact maximum-entropy (exponential-tilt uniform) distribution on {0..K-1} matching expected grade mu."""
    vals = np.arange(K, dtype=np.float64)
    mu_c = np.clip(mu, 1e-7, float(K - 1) - 1e-7)
    lo = np.full(mu.shape, -60.0, dtype=np.float64)
    hi = np.full(mu.shape, 60.0, dtype=np.float64)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        logits = mid[..., None] * vals
        logits = logits - np.max(logits, axis=-1, keepdims=True)
        e = np.exp(logits)
        q = e / np.sum(e, axis=-1, keepdims=True)
        m = np.sum(q * vals, axis=-1)
        hi = np.where(m > mu_c, mid, hi)
        lo = np.where(m > mu_c, lo, mid)
    mid = 0.5 * (lo + hi)
    logits = mid[..., None] * vals
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return e / np.sum(e, axis=-1, keepdims=True)


def fit_tilt_1p_k(log_q: np.ndarray, y: np.ndarray, vals: np.ndarray) -> float:
    """Fast 35-step bisection solving d/dd [mean NLL + 1e-4 d^2] = 0 (strictly monotone in d)."""
    y_mean = float(np.mean(y))
    lo, hi = -5.0, 5.0
    for _ in range(35):
        mid = 0.5 * (lo + hi)
        logits = log_q + mid * vals[None, :]
        logits = logits - np.max(logits, axis=-1, keepdims=True)
        e = np.exp(logits)
        q = e / np.sum(e, axis=-1, keepdims=True)
        grad = float(np.mean(q @ vals)) - y_mean + 2e-4 * mid
        if grad > 0.0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def apply_tilt_1p_k(log_q: np.ndarray, delta: float, vals: np.ndarray) -> np.ndarray:
    logits = log_q + delta * vals[None, :]
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))


def fit_temp_tilt_2p_k(log_q: np.ndarray, y: np.ndarray, vals: np.ndarray) -> tuple[float, float]:
    """L-BFGS-B with exact analytical gradient (jac=True) for 6x speedup."""
    n_idx = np.arange(len(y))
    lq_y = log_q[n_idx, y]
    y_mean = float(np.mean(y))
    lq_y_mean = float(np.mean(lq_y))

    def nll_and_grad(params: np.ndarray) -> tuple[float, np.ndarray]:
        tau, d = float(params[0]), float(params[1])
        logits = tau * log_q + d * vals[None, :]
        m = np.max(logits, axis=-1, keepdims=True)
        e = np.exp(logits - m)
        s = np.sum(e, axis=-1, keepdims=True)
        q = e / s
        lse = np.log(s[:, 0]) + m[:, 0]
        loss = float(np.mean(lse - logits[n_idx, y])) + 1e-3 * ((tau - 1.0) ** 2 + d * d)
        g_tau = float(np.mean(np.sum(q * log_q, axis=-1))) - lq_y_mean + 2e-3 * (tau - 1.0)
        g_d = float(np.mean(q @ vals)) - y_mean + 2e-3 * d
        return loss, np.array([g_tau, g_d], dtype=np.float64)

    res = minimize(nll_and_grad, x0=np.array([1.0, 0.0]), jac=True, bounds=[(0.1, 5.0), (-5.0, 5.0)], method="L-BFGS-B")
    if res.success and np.all(np.isfinite(res.x)):
        return float(res.x[0]), float(res.x[1])
    return 1.0, 0.0


def apply_temp_tilt_2p_k(log_q: np.ndarray, tau: float, delta: float, vals: np.ndarray) -> np.ndarray:
    logits = tau * log_q + delta * vals[None, :]
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))


def cv5_oof_nrps(log_q: np.ndarray, y: np.ndarray, h_oh: np.ndarray, vals: np.ndarray, mode: str, cluster_ids: np.ndarray) -> float:
    """Strictly cluster-grouped 5-fold out-of-fold validation nRPS (zero sibling-cluster leakage across inner folds)."""
    n = len(y)
    uniq_cl = sorted(set(cluster_ids.tolist()))
    cl_to_fold = {c: idx % 5 for idx, c in enumerate(uniq_cl)}
    fold_ids = np.array([cl_to_fold[c] for c in cluster_ids.tolist()], dtype=np.int64)
    oof = np.empty(n, dtype=np.float64)
    for f in range(5):
        vm = fold_ids == f
        if not np.any(vm):
            continue
        tm = ~vm
        if not np.any(tm):
            oof[vm] = rps_vec(floor_renorm(np.exp(log_q[vm] - np.max(log_q[vm], axis=-1, keepdims=True))), h_oh[vm])
            continue
        if mode == "1p":
            d = fit_tilt_1p_k(log_q[tm], y[tm], vals)
            qv = apply_tilt_1p_k(log_q[vm], d, vals)
        else:
            tau, d = fit_temp_tilt_2p_k(log_q[tm], y[tm], vals)
            qv = apply_temp_tilt_2p_k(log_q[vm], tau, d, vals)
        oof[vm] = rps_vec(qv, h_oh[vm])
    return float(np.mean(oof))


# --- Dataset Loaders ---
def load_helpsteer2_frontier6() -> dict:
    d112 = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026"
    manifest = json.loads((d112 / "manifest/exp112_sample_manifest.json").read_text(encoding="utf-8"))
    tasks = manifest["tasks"]
    tids = [str(t["task_id"]) for t in tasks]
    clusters = [str(t["group_id"]) for t in tasks]
    C = np.array([t["counts"] for t in tasks], dtype=np.float64)
    H = C / C.sum(axis=-1, keepdims=True)

    judges = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-opus-5-5",
        "anthropic__claude-sonnet-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    q_list = []
    for j in judges:
        fp = (
            d112 / "exp112b_frontier6_sensitivity/anthropic__claude-opus-5-5_complete.jsonl"
            if j == "anthropic__claude-opus-5-5"
            else d112 / "forecasts" / f"{j}.jsonl"
        )
        preds = {}
        for line in fp.read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                preds[str(obj["task_id"])] = obj["p"]
        mat = np.array([preds.get(tid, [0.2] * 5) for tid in tids], dtype=np.float64)
        q_list.append(floor_renorm(mat))
    return {"name": "helpsteer2_frontier6", "K": 5, "judges": judges, "Q": np.stack(q_list, 0), "C": C, "H": H, "clusters": clusters}


def load_frank_frontier6() -> dict:
    d113 = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026"
    sys.path.insert(0, str(d113 / "scripts"))
    import elicit_frontier_exp113 as E113
    import run_exp113 as R113

    manifest = json.loads((d113 / "manifest/exp113_sample_manifest.json").read_text(encoding="utf-8"))
    E113.ensure_frank_texts(manifest)
    C = R113.load_human_counts(manifest)
    tasks = manifest["tasks"]
    tids = [str(t["task_id"]) for t in tasks]
    clusters = [str(t["article_hash"]) for t in tasks]
    H = C / C.sum(axis=-1, keepdims=True)
    judges = sorted(p.stem for p in (d113 / "forecasts").glob("*.jsonl"))
    q_list = []
    for j in judges:
        preds = {}
        for line in (d113 / "forecasts" / f"{j}.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                preds[str(obj["task_id"])] = obj["p"]
        mat = np.array([preds.get(tid, [0.5, 0.5]) for tid in tids], dtype=np.float64)
        q_list.append(floor_renorm(mat))
    return {"name": "frank_cnndm_frontier6", "K": 2, "judges": judges, "Q": np.stack(q_list, 0), "C": C, "H": H, "clusters": clusters}


def load_arena_frontier6() -> dict | None:
    d114 = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026"
    labels_p = Path("/tmp/exp114_labels_private.jsonl")
    if not (d114 / "results/exp114_results.json").exists() or not labels_p.exists():
        return None
    sys.path.insert(0, str(d114 / "scripts"))
    import run_exp114 as R114

    reg = R114.verify_freeze(d114)
    tasks, judges, Q, y, h, _ = R114.load_data(labels_p, reg_commit=str(reg["registration_commit"]))
    clusters = [t["group_id"] for t in tasks]
    return {"name": "arena140k_frontier6", "K": 3, "judges": judges, "Q": Q, "C": h.copy(), "H": h, "clusters": clusters}


def load_codespec_s45() -> dict:
    import csv as _csv
    d111 = REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/data"
    rows = list(_csv.DictReader((d111 / "codespec_items.csv").open(encoding="utf-8")))
    fc = json.loads((d111 / "forecasts_11judges.json").read_text(encoding="utf-8"))
    judges = [j["name"] for j in fc["judges"]]
    Q_all = np.asarray(fc["probs"], dtype=np.float64).transpose(1, 0, 2)
    V_all = np.asarray(fc["valid_mask"], dtype=bool).transpose(1, 0)
    mask = np.array([int(r["non_placeholder"]) == 1 for r in rows], dtype=bool) & np.all(V_all, axis=0)
    C = np.array([[float(r[f"c{k}"]) for k in range(6)] for r, m in zip(rows, mask) if m], dtype=np.float64)
    H = C / C.sum(axis=-1, keepdims=True)
    Q = floor_renorm(Q_all[:, mask, :])
    clusters = [r["task_idx"] for r, m in zip(rows, mask) if m]
    return {"name": "codespec_s45_all11", "K": 6, "judges": judges, "Q": Q, "C": C, "H": H, "clusters": clusters}


def load_exp94_sets() -> list[dict]:
    base = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/data_frozen"
    items_by_set = defaultdict(list)
    with gzip.open(base / "items.jsonl.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            items_by_set[r["set"]].append(r)
    fc_files = sorted((base / "forecasts").glob("*.jsonl.gz"))
    judges = [p.name.replace(".jsonl.gz", "") for p in fc_files]
    fc_map = {}
    for j, p in zip(judges, fc_files):
        m = {}
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                m[r["id"]] = r["p_raw"]
        fc_map[j] = m
    out = []
    for s in sorted(items_by_set):
        items = items_by_set[s]
        ids = [it["id"] for it in items if all(it["id"] in fc_map[j] for j in judges)]
        id_to_it = {it["id"]: it for it in items}
        C = np.array([id_to_it[i]["counts"] for i in ids], dtype=np.float64)
        H = C / C.sum(axis=-1, keepdims=True)
        K = C.shape[1]
        qs = []
        for j in judges:
            p = np.array([fc_map[j][i] for i in ids], dtype=np.float64)
            if s.startswith("dynasent"):
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            qs.append(floor_renorm(p))
        out.append({"name": f"exp94_{s}", "K": K, "judges": judges, "Q": np.stack(qs, 0), "C": C, "H": H, "clusters": ids})
    return out


# --- Audit A: Mean-Matched Simplex Collapse & Dispersion Skill (K >= 3) ---
def run_audit_a_dispersion(ds: dict) -> dict:
    K = ds["K"]
    assert K >= 3
    Q, H, C = ds["Q"], ds["H"], ds["C"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    mu_H = H @ vals

    Q_adj = mean_matched_adjacent(mu_Q, K)
    Q_me = mean_matched_maxent(mu_Q, K)

    # Assert exact mean & correlation invariance
    max_dmu_adj = float(np.max(np.abs(np.einsum("jnk,k->jn", Q_adj, vals) - mu_Q)))
    max_dmu_me = float(np.max(np.abs(np.einsum("jnk,k->jn", Q_me, vals) - mu_Q)))
    assert max_dmu_adj < 1e-10 and max_dmu_me < 1e-6, f"Mean match error: {max_dmu_adj}, {max_dmu_me}"

    max_dsp = 0.0
    max_dpe = 0.0
    for j in range(J):
        sp0, pe0 = spearman_1d(np.round(mu_Q[j], 8), mu_H), pearson_1d(mu_Q[j], mu_H)
        for Qt in (Q_adj, Q_me):
            mut = Qt[j] @ vals
            max_dsp = max(max_dsp, abs(spearman_1d(np.round(mut, 8), mu_H) - sp0))
            max_dpe = max(max_dpe, abs(pearson_1d(mut, mu_H) - pe0))
    assert max_dsp < 1e-4 and max_dpe < 1e-10, f"Corr invariance violated: {max_dsp}, {max_dpe}"

    emp = np.mean(H, axis=0)
    base_rps = float(np.mean(rps_vec(np.broadcast_to(emp, H.shape), H)))

    # Empirical rater variance per item (for multi-rater disagreement stratification)
    m_raters = C.sum(axis=-1)
    is_multi = bool(np.mean(m_raters) > 1.5)
    item_var = np.sum(H * ((vals[None, :] - mu_H[:, None]) ** 2), axis=-1)
    med_v = float(np.median(item_var))
    hi_mask = item_var > med_v if is_multi else np.ones(N, dtype=bool)
    lo_mask = ~hi_mask if is_multi else np.zeros(N, dtype=bool)

    per_judge = []
    for j, jname in enumerate(ds["judges"]):
        r_full = float(np.mean(rps_vec(Q[j], H)))
        r_adj = float(np.mean(rps_vec(Q_adj[j], H)))
        r_me = float(np.mean(rps_vec(Q_me[j], H)))
        entry = {
            "judge": jname,
            "skill_full_sp": 100.0 * (1.0 - r_full / base_rps),
            "skill_adj_sp": 100.0 * (1.0 - r_adj / base_rps),
            "skill_maxent_sp": 100.0 * (1.0 - r_me / base_rps),
            "full_minus_adj_sp": 100.0 * (r_adj - r_full) / base_rps,
            "full_minus_maxent_sp": 100.0 * (r_me - r_full) / base_rps,
        }
        if is_multi and np.sum(hi_mask) >= 20 and np.sum(lo_mask) >= 20:
            base_hi = float(np.mean(rps_vec(np.broadcast_to(np.mean(H[hi_mask], axis=0), H[hi_mask].shape), H[hi_mask])))
            base_lo = float(np.mean(rps_vec(np.broadcast_to(np.mean(H[lo_mask], axis=0), H[lo_mask].shape), H[lo_mask])))
            entry["hi_disagree_full_minus_adj_sp"] = 100.0 * (float(np.mean(rps_vec(Q_adj[j, hi_mask], H[hi_mask]))) - float(np.mean(rps_vec(Q[j, hi_mask], H[hi_mask])))) / base_hi
            entry["lo_disagree_full_minus_adj_sp"] = 100.0 * (float(np.mean(rps_vec(Q_adj[j, lo_mask], H[lo_mask]))) - float(np.mean(rps_vec(Q[j, lo_mask], H[lo_mask])))) / base_lo
            entry["hi_disagree_full_minus_maxent_sp"] = 100.0 * (float(np.mean(rps_vec(Q_me[j, hi_mask], H[hi_mask]))) - float(np.mean(rps_vec(Q[j, hi_mask], H[hi_mask])))) / base_hi
        per_judge.append(entry)

    return {
        "dataset": ds["name"],
        "K": K,
        "N": int(N),
        "J": int(J),
        "is_multi_rater": is_multi,
        "max_abs_dmu_adj": max_dmu_adj,
        "max_abs_dmu_maxent": max_dmu_me,
        "max_abs_corr_diff": max(max_dsp, max_dpe),
        "mean_full_minus_adj_sp": float(np.mean([r["full_minus_adj_sp"] for r in per_judge])),
        "mean_full_minus_maxent_sp": float(np.mean([r["full_minus_maxent_sp"] for r in per_judge])),
        "n_judges_full_beats_adj": sum(1 for r in per_judge if r["full_minus_adj_sp"] > 0),
        "n_judges_full_beats_maxent": sum(1 for r in per_judge if r["full_minus_maxent_sp"] > 0),
        "mean_hi_disagree_full_minus_adj_sp": float(np.mean([r["hi_disagree_full_minus_adj_sp"] for r in per_judge])) if (is_multi and "hi_disagree_full_minus_adj_sp" in per_judge[0]) else None,
        "mean_lo_disagree_full_minus_adj_sp": float(np.mean([r["lo_disagree_full_minus_adj_sp"] for r in per_judge])) if (is_multi and "lo_disagree_full_minus_adj_sp" in per_judge[0]) else None,
        "per_judge": per_judge,
    }


# --- Audit B: Leak-Free 5-Fold Nested CV Recalibration Phase Diagram ---
def run_audit_b_recal_phase(ds: dict, budgets: tuple[int, ...] = (25, 50, 100, 200), reps: int = 120, splits: int = 5, seed: int = 202612115) -> dict:
    K = ds["K"]
    Q, H, C = ds["Q"], ds["H"], ds["C"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    logQ = np.log(np.clip(Q, EPS_FLOOR, 1.0))
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    rps_full = np.stack([rps_vec(Q[j], H) for j in range(J)], axis=0)

    # Map clusters to item indices
    cl_to_items: dict[str, list[int]] = defaultdict(list)
    for idx, cl in enumerate(ds["clusters"]):
        cl_to_items[cl].append(idx)
    cl_keys = sorted(cl_to_items.keys())
    cl_items = [np.array(cl_to_items[k], dtype=np.int64) for k in cl_keys]
    G_n = len(cl_keys)

    import zlib
    rng = np.random.default_rng(seed + (zlib.crc32(ds["name"].encode("utf-8")) % 10000))
    out_by_n = {}

    for n_bud in budgets:
        keys = (
            "raw_sp_gain", "raw_pe_gain",
            "cv1p_sp_gain", "cv1p_pe_gain", "ins1p_minus_cv1p",
            "cv2p_sp_gain", "cv2p_pe_gain", "ins2p_minus_cv2p",
            "cv1p_vs_raw_nrps", "cv2p_vs_cv1p",
        )
        rep_vals = {k: np.zeros(reps, dtype=np.float64) for k in keys}
        cap_hits = 0

        for r in range(reps):
            draw_g = rng.integers(0, G_n, size=G_n)
            uniq_g, mult_g = np.unique(draw_g, return_counts=True)
            half = len(uniq_g) // 2
            acc = {k: 0.0 for k in keys}

            for _ in range(splits):
                perm = rng.permutation(len(uniq_g))
                val_g = uniq_g[perm[:half]]
                tst_g = uniq_g[perm[half:]]
                tst_mult_g = mult_g[perm[half:]]

                val_items = np.concatenate([cl_items[g] for g in val_g])
                tst_items = np.concatenate([cl_items[g] for g in tst_g])
                tst_w = np.concatenate([np.full(len(cl_items[g]), float(m)) for g, m in zip(tst_g, tst_mult_g)])
                tst_w_norm = tst_w / np.sum(tst_w)

                emp_val = np.mean(H[val_items], axis=0)
                base_tst = float(np.sum(tst_w_norm * rps_vec(np.broadcast_to(emp_val, (len(tst_items), K)), H[tst_items])))
                scale = 100.0 / base_tst

                n_eff = min(n_bud, len(val_items))
                if n_eff < n_bud:
                    cap_hits += 1
                v_idx = rng.choice(val_items, size=n_eff, replace=False)

                # Draw 1 random human vote per validation item from empirical H[v_idx]
                cdf_h = np.cumsum(H[v_idx], axis=-1)
                u = rng.random(n_eff)[:, None]
                yv = np.argmax(u <= cdf_h, axis=-1).astype(np.int64)
                hv_oh = np.eye(K, dtype=np.float64)[yv]
                yvf = yv.astype(np.float64)

                # Raw selectors
                v_raw_rps = np.array([float(np.mean(rps_vec(Q[j, v_idx], hv_oh))) for j in range(J)])
                v_sp = np.array([spearman_1d(mu_Q[j, v_idx], yvf) for j in range(J)])
                v_pe = np.array([pearson_1d(mu_Q[j, v_idx], yvf) for j in range(J)])
                jr_raw = pick_max(-v_raw_rps, rng)
                js = pick_max(v_sp, rng)
                jp = pick_max(v_pe, rng)

                tst_raw = rps_full[:, tst_items] @ tst_w_norm
                acc["raw_sp_gain"] += scale * (tst_raw[js] - tst_raw[jr_raw])
                acc["raw_pe_gain"] += scale * (tst_raw[jp] - tst_raw[jr_raw])

                # 1-param & 2-param recalibration on the exact same split & votes
                tst_1p = np.empty(J, dtype=np.float64)
                tst_2p = np.empty(J, dtype=np.float64)
                cv_1p = np.empty(J, dtype=np.float64)
                cv_2p = np.empty(J, dtype=np.float64)
                ins_1p = np.empty(J, dtype=np.float64)
                ins_2p = np.empty(J, dtype=np.float64)

                cl_arr = np.asarray(ds["clusters"])
                v_cl = cl_arr[v_idx]
                for j in range(J):
                    cv_1p[j] = cv5_oof_nrps(logQ[j, v_idx], yv, hv_oh, vals, "1p", v_cl)
                    d1 = fit_tilt_1p_k(logQ[j, v_idx], yv, vals)
                    ins_1p[j] = float(np.mean(rps_vec(apply_tilt_1p_k(logQ[j, v_idx], d1, vals), hv_oh)))
                    tst_1p[j] = float(np.sum(tst_w_norm * rps_vec(apply_tilt_1p_k(logQ[j, tst_items], d1, vals), H[tst_items])))

                    cv_2p[j] = cv5_oof_nrps(logQ[j, v_idx], yv, hv_oh, vals, "2p", v_cl)
                    t2, d2 = fit_temp_tilt_2p_k(logQ[j, v_idx], yv, vals)
                    ins_2p[j] = float(np.mean(rps_vec(apply_temp_tilt_2p_k(logQ[j, v_idx], t2, d2, vals), hv_oh)))
                    tst_2p[j] = float(np.sum(tst_w_norm * rps_vec(apply_temp_tilt_2p_k(logQ[j, tst_items], t2, d2, vals), H[tst_items])))

                j_cv1, j_in1 = pick_max(-cv_1p, rng), pick_max(-ins_1p, rng)
                j_cv2, j_in2 = pick_max(-cv_2p, rng), pick_max(-ins_2p, rng)

                acc["cv1p_sp_gain"] += scale * (tst_1p[js] - tst_1p[j_cv1])
                acc["cv1p_pe_gain"] += scale * (tst_1p[jp] - tst_1p[j_cv1])
                acc["ins1p_minus_cv1p"] += scale * (tst_1p[j_in1] - tst_1p[j_cv1])

                acc["cv2p_sp_gain"] += scale * (tst_2p[js] - tst_2p[j_cv2])
                acc["cv2p_pe_gain"] += scale * (tst_2p[jp] - tst_2p[j_cv2])
                acc["ins2p_minus_cv2p"] += scale * (tst_2p[j_in2] - tst_2p[j_cv2])

                # Absolute improvement of recalibrated CV selection over raw nRPS selection
                acc["cv1p_vs_raw_nrps"] += scale * (tst_raw[jr_raw] - tst_1p[j_cv1])
                acc["cv2p_vs_cv1p"] += scale * (tst_1p[j_cv1] - tst_2p[j_cv2])

            for k in keys:
                rep_vals[k][r] = acc[k] / splits

        summ = {}
        for k in keys:
            arr = rep_vals[k]
            summ[k] = {
                "mean": round(float(np.mean(arr)), 3),
                "lo": round(float(np.percentile(arr, 2.5)), 3),
                "hi": round(float(np.percentile(arr, 97.5)), 3),
            }
        summ["cap_frac"] = round(cap_hits / (reps * splits), 4)
        out_by_n[str(n_bud)] = summ
    return {"dataset": ds["name"], "K": K, "N": int(N), "J": int(J), "reps": reps, "splits": splits, "by_n": out_by_n}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reps", type=int, default=120)
    ap.add_argument("--splits", type=int, default=5)
    args = ap.parse_args()

    hs2 = load_helpsteer2_frontier6()
    frank = load_frank_frontier6()
    arena = load_arena_frontier6()
    cs45 = load_codespec_s45()
    e94 = load_exp94_sets()

    audit_a_sets = [hs2, cs45, *e94]
    if arena is not None:
        audit_a_sets.insert(1, arena)

    audit_a = [run_audit_a_dispersion(ds) for ds in audit_a_sets]

    audit_b_sets = [hs2, frank, *e94]
    if arena is not None:
        audit_b_sets.insert(2, arena)

    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=min(len(audit_b_sets), 7)) as ex:
        futs = [ex.submit(run_audit_b_recal_phase, ds, (100,), args.reps, args.splits) for ds in audit_b_sets]
        audit_b = [f.result() for f in futs]

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = {"schema_version": "exp115b-synthesis-v1", "audit_a_dispersion": audit_a, "audit_b_recal_phase": audit_b}
    (RESULTS_DIR / "exp115b_synthesis.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("=== AUDIT A: MEAN-MATCHED DISPERSION (full minus sharp-adj / maxent, sp) ===")
    for r in audit_a:
        print(
            f"  {r['dataset']:24s} K={r['K']} full-adj={r['mean_full_minus_adj_sp']:+.2f} sp "
            f"({r['n_judges_full_beats_adj']}/{r['J']}) | full-maxent={r['mean_full_minus_maxent_sp']:+.2f} sp "
            f"({r['n_judges_full_beats_maxent']}/{r['J']}) | hi_dis={r['mean_hi_disagree_full_minus_adj_sp']}"
        )
    print("=== AUDIT B: 5-FOLD CV RECALIBRATION PHASE DIAGRAM (n=100, sp) ===")
    for r in audit_b:
        b100 = r["by_n"]["100"]
        print(
            f"  {r['dataset']:24s} raw={b100['raw_sp_gain']['mean']:+.2f}/{b100['raw_pe_gain']['mean']:+.2f} | "
            f"cv1p={b100['cv1p_sp_gain']['mean']:+.2f}/{b100['cv1p_pe_gain']['mean']:+.2f} (in-cv={b100['ins1p_minus_cv1p']['mean']:+.2f}) | "
            f"cv2p={b100['cv2p_sp_gain']['mean']:+.2f}/{b100['cv2p_pe_gain']['mean']:+.2f} (2p-1p={b100['cv2p_vs_cv1p']['mean']:+.2f})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
