#!/usr/bin/env python3
"""Experiment 111: Multi-frontier (3-company) & above-base-rate model-output judge selection.

Reads ONLY the self-contained de-identified arrays in `experiments/111_.../data/`.
Strictly task-disjoint outer bootstrap splits (`assert len(np.intersect1d(vi_tasks, ti_tasks)) == 0`).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from multiprocessing import get_context
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.stats import rankdata

EXP_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = EXP_DIR / "data"
OUT_DIR = EXP_DIR / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SEED = 202612111
B_REPS = 1000
SPLITS = 50
VALS = np.arange(6, dtype=float)
G: dict = {}


def floor_p(p: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * eps) * p + eps


def nrps_item(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    k = q.shape[-1]
    cq = np.cumsum(q, axis=-1)[..., :-1]
    ch = np.cumsum(h, axis=-1)[..., :-1]
    return np.sum(cq ** 2 - 2.0 * cq * ch + ch, axis=-1) / (k - 1)


def ce_item(q: np.ndarray, h: np.ndarray, eps: float = 1e-3) -> np.ndarray:
    qs = floor_p(q, eps=eps)
    return -np.sum(h * np.log(qs), axis=-1)


def tvd_item(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return 0.5 * np.sum(np.abs(q - h), axis=-1)


def spearman_1d(x: np.ndarray, y: np.ndarray) -> float:
    rx, ry = rankdata(x), rankdata(y)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0


def pearson_1d(x: np.ndarray, y: np.ndarray) -> float:
    dx, dy = x - x.mean(), y - y.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0


def spearman_batch(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    rx = rankdata(X, axis=1)
    ry = rankdata(y)
    dx = rx - rx.mean(axis=1, keepdims=True)
    dy = ry - ry.mean()
    num = dx @ dy
    den = np.sqrt(np.sum(dx * dx, axis=1) * float(np.dot(dy, dy)))
    return np.where(den > 0, num / den, 0.0)


def pearson_batch(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    dx = X - X.mean(axis=1, keepdims=True)
    dy = y - y.mean()
    num = dx @ dy
    den = np.sqrt(np.sum(dx * dx, axis=1) * float(np.dot(dy, dy)))
    return np.where(den > 0, num / den, 0.0)


def _init_worker(configs_dict: dict) -> None:
    global G
    G = configs_dict
def stable_offset(tag: str) -> int:
    return int(hashlib.sha256(tag.encode()).hexdigest()[:8], 16) % 100000


def two_sided_boot_p(arr: np.ndarray) -> float:
    arr = np.asarray(arr, float)
    B = len(arr)
    p_le = (1.0 + float(np.sum(arr <= 0.0))) / (B + 1.0)
    p_ge = (1.0 + float(np.sum(arr >= 0.0))) / (B + 1.0)
    return min(1.0, 2.0 * min(p_le, p_ge))


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    prev = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, max(prev, pvals[idx] * (m - rank)))
        adj[idx] = val
        prev = val
    return adj


def summarize_boot(arr: np.ndarray) -> dict:
    arr = np.asarray(arr, float)
    return {
        "mean": float(np.mean(arr)),
        "ci95": [float(np.quantile(arr, 0.025)), float(np.quantile(arr, 0.975))],
        "p_two_sided": two_sided_boot_p(arr),
        "sd": float(np.std(arr, ddof=1)),
    }


def softmax(logits: np.ndarray) -> np.ndarray:
    z = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=-1, keepdims=True)


def fit_loglinear_recal(Q_val: np.ndarray, H_val: np.ndarray, reg: float = 1e-2) -> tuple[float, np.ndarray]:
    """Fit temperature tau > 0 and class bias b (6,) minimizing smoothed CE + L2 reg on val split."""
    log_q = np.log(floor_p(Q_val, eps=1e-4))

    def loss(theta: np.ndarray) -> float:
        tau = math.exp(float(np.clip(theta[0], -3.0, 3.0)))
        b = theta[1:]
        p = softmax(tau * log_q + b[None, :])
        ce = -float(np.mean(np.sum(H_val * np.log(np.clip(p, 1e-9, 1.0)), axis=-1)))
        pen = reg * (float(theta[0] ** 2) + float(np.sum(b ** 2)))
        return ce + pen

    res = minimize(loss, np.zeros(7), method="BFGS", options={"maxiter": 60})
    tau = math.exp(float(np.clip(res.x[0], -3.0, 3.0)))
    b = res.x[1:]
    return tau, b


def apply_loglinear_recal(Q: np.ndarray, tau: float, b: np.ndarray) -> np.ndarray:
    log_q = np.log(floor_p(Q, eps=1e-4))
    return floor_p(softmax(tau * log_q + b[None, :]), eps=1e-6)


def subsample_k1(C: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    N, K = C.shape
    H_sub = np.zeros((N, K), float)
    for i in range(N):
        probs = C[i] / C[i].sum()
        cls = int(rng.choice(K, p=probs))
        H_sub[i, cls] = 1.0
    return H_sub


def load_data() -> dict:
    rows = list(csv.DictReader(open(DATA_DIR / "codespec_items.csv", encoding="utf-8")))
    fc = json.loads((DATA_DIR / "forecasts_11judges.json").read_text(encoding="utf-8"))
    judges = [j["name"] for j in fc["judges"]]
    Q_all = np.asarray(fc["probs"], float).transpose(1, 0, 2)  # (J, N, 6)
    V_all = np.asarray(fc["valid_mask"], bool).transpose(1, 0)  # (J, N)
    Q_all = np.stack([floor_p(Q_all[j]) for j in range(len(judges))], axis=0)
    C_all = np.array([[int(r[f"c{k}"]) for k in range(6)] for r in rows], float)
    H_all = C_all / C_all.sum(axis=1, keepdims=True)
    pools = np.array([r["pool"] for r in rows])
    tasks = np.array([r["task_idx"] for r in rows])
    non_ph = np.array([int(r["non_placeholder"]) == 1 for r in rows])
    return {
        "judges": judges,
        "judges_meta": fc["judges"],
        "Q": Q_all,
        "V": V_all,
        "C": C_all,
        "H": H_all,
        "pools": pools,
        "tasks": tasks,
        "non_ph": non_ph,
    }


def make_subset_bundle(D: dict, item_mask: np.ndarray, judge_indices: list[int], common_valid: bool) -> dict:
    m = item_mask.copy()
    if common_valid:
        for ji in judge_indices:
            m &= D["V"][ji]
    idx = np.where(m)[0]
    Q = D["Q"][judge_indices][:, idx, :]
    C = D["C"][idx]
    H = D["H"][idx]
    tasks = D["tasks"][idx]
    uniq_tasks = list(dict.fromkeys(tasks.tolist()))
    task_to_items = [np.where(tasks == t)[0] for t in uniq_tasks]
    return {
        "judges": [D["judges"][ji] for ji in judge_indices],
        "Q": Q,
        "C": C,
        "H": H,
        "tasks": tasks,
        "uniq_tasks": uniq_tasks,
        "task_to_items": task_to_items,
        "n_items": int(len(idx)),
        "n_tasks": int(len(uniq_tasks)),
        "n_ratings": int(C.sum()),
    }


def per_judge_summary(bundle: dict) -> list[dict]:
    Q, H = bundle["Q"], bundle["H"]
    J, N, _ = Q.shape
    br = np.mean(H, axis=0, keepdims=True)
    base_rps = float(np.mean(nrps_item(np.repeat(br, N, axis=0), H)))
    eh = H @ VALS
    out = []
    for j, name in enumerate(bundle["judges"]):
        rps = float(np.mean(nrps_item(Q[j], H)))
        ce3 = float(np.mean(ce_item(Q[j], H, eps=1e-3)))
        tvd = float(np.mean(tvd_item(Q[j], H)))
        eq = Q[j] @ VALS
        sp = spearman_1d(eq, eh)
        pe = pearson_1d(eq, eh)
        skill = 1.0 - rps / base_rps
        out.append({
            "judge": name,
            "nrps": rps,
            "base_nrps": base_rps,
            "skill": skill,
            "skill_pct": 100.0 * skill,
            "ce_e3": ce3,
            "tvd_x100": 100.0 * tvd,
            "spearman": sp,
            "pearson": pe,
            "h1_sp_ge_05_neg_skill": bool(sp >= 0.5 and skill < 0.0),
        })
    return out


def _within_worker(args):
    key, rep = args
    cfg = G[key]
    bundle = cfg["bundle"]
    m_val = cfg["m_val"]
    k1_mode = cfg["k1_mode"]
    train_filter_pos = cfg["train_filter_pos"]

    Q, C, H = bundle["Q"], bundle["C"], bundle["H"]
    task_to_items = bundle["task_to_items"]
    J = Q.shape[0]
    T = len(task_to_items)

    rng = np.random.default_rng(SEED + rep * 1061 + stable_offset(key))
    boot_w = rng.multinomial(T, np.full(T, 1.0 / T))
    H_val_full = subsample_k1(C, rng) if k1_mode else H

    eq = np.tensordot(Q, VALS, axes=([-1], [0]))  # (J, N)
    eh_val = H_val_full @ VALS
    val_rps_item = np.array([nrps_item(Q[j], H_val_full) for j in range(J)])
    test_rps_item = np.array([nrps_item(Q[j], H) for j in range(J)])
    test_ce_item = np.array([ce_item(Q[j], H, eps=1e-3) for j in range(J)])
    test_tvd_item = np.array([tvd_item(Q[j], H) for j in range(J)])

    br_full = np.mean(H, axis=0, keepdims=True)
    bt_full = float(np.mean(nrps_item(np.repeat(br_full, len(H), axis=0), H)))

    d_sp_nrps, d_pe_nrps = [], []
    d_sp_ce, d_pe_ce = [], []
    d_sp_tvd, d_pe_tvd = [], []
    picks_pr = np.zeros(J, float)
    picks_sp = np.zeros(J, float)
    picks_pe = np.zeros(J, float)

    for _ in range(SPLITS):
        perm = rng.permutation(T)
        v_t, t_t = perm[:m_val], perm[m_val:]
        vi_t = np.repeat(v_t, boot_w[v_t])
        ti_t = np.repeat(t_t, boot_w[t_t])
        if len(vi_t) < 2:
            vi_t = v_t
        if len(ti_t) < 2:
            ti_t = t_t
        assert len(np.intersect1d(vi_t, ti_t)) == 0

        vi = np.concatenate([task_to_items[t] for t in vi_t])
        ti = np.concatenate([task_to_items[t] for t in ti_t])

        val_r = np.mean(val_rps_item[:, vi], axis=1)
        cand = list(range(J))
        if train_filter_pos:
            br_v = np.mean(H_val_full[vi], axis=0, keepdims=True)
            bv = float(np.mean(nrps_item(np.repeat(br_v, len(vi), axis=0), H_val_full[vi])))
            pos_c = [j for j in range(J) if val_r[j] < bv]
            cand = pos_c if len(pos_c) >= 1 else [int(np.argmin(val_r))]

        j_pr = cand[int(np.argmin(val_r[cand]))]
        sp_all = spearman_batch(eq[cand][:, vi], eh_val[vi])
        pe_all = pearson_batch(eq[cand][:, vi], eh_val[vi])
        j_sp = cand[int(np.argmax(sp_all))]
        j_pe = cand[int(np.argmax(pe_all))]

        picks_pr[j_pr] += 1.0
        picks_sp[j_sp] += 1.0
        picks_pe[j_pe] += 1.0

        br_t = np.mean(H[ti], axis=0, keepdims=True)
        bt = float(np.mean(nrps_item(np.repeat(br_t, len(ti), axis=0), H[ti])))
        if bt <= 1e-12:
            bt = bt_full
        te_r = np.mean(test_rps_item[:, ti], axis=1)
        te_c = np.mean(test_ce_item[:, ti], axis=1)
        te_t = np.mean(test_tvd_item[:, ti], axis=1)

        d_sp_nrps.append((te_r[j_sp] - te_r[j_pr]) / bt * 100.0)
        d_pe_nrps.append((te_r[j_pe] - te_r[j_pr]) / bt * 100.0)
        d_sp_ce.append(te_c[j_sp] - te_c[j_pr])
        d_pe_ce.append(te_c[j_pe] - te_c[j_pr])
        d_sp_tvd.append((te_t[j_sp] - te_t[j_pr]) * 100.0)
        d_pe_tvd.append((te_t[j_pe] - te_t[j_pr]) * 100.0)

    return (
        key,
        rep,
        float(np.mean(d_sp_nrps)),
        float(np.mean(d_pe_nrps)),
        float(np.mean(d_sp_ce)),
        float(np.mean(d_pe_ce)),
        float(np.mean(d_sp_tvd)),
        float(np.mean(d_pe_tvd)),
        picks_pr / SPLITS,
        picks_sp / SPLITS,
        picks_pe / SPLITS,
    )


def run_cross_pool_transfer(src_bundle: dict, tgt_bundle: dict, tag: str) -> dict:
    """Task- and rater-disjoint cross-pool selection transfer (as-is H4 + source-recalibrated H3)."""
    assert src_bundle["judges"] == tgt_bundle["judges"]
    J = len(src_bundle["judges"])
    Q_s, H_s, t2i_s = src_bundle["Q"], src_bundle["H"], src_bundle["task_to_items"]
    Q_t, H_t, t2i_t = tgt_bundle["Q"], tgt_bundle["H"], tgt_bundle["task_to_items"]
    Ts, Tt = len(t2i_s), len(t2i_t)

    eq_s = np.tensordot(Q_s, VALS, axes=([-1], [0]))
    eh_s = H_s @ VALS
    rps_s = np.array([nrps_item(Q_s[j], H_s) for j in range(J)])
    rps_t = np.array([nrps_item(Q_t[j], H_t) for j in range(J)])
    ce_t = np.array([ce_item(Q_t[j], H_t, eps=1e-3) for j in range(J)])
    tvd_t = np.array([tvd_item(Q_t[j], H_t) for j in range(J)])

    # Fit source-level log-linear recalibrator per judge on full source pool (deterministic)
    recal_params = [fit_loglinear_recal(Q_s[j], H_s) for j in range(J)]
    Q_t_recal = np.stack([apply_loglinear_recal(Q_t[j], *recal_params[j]) for j in range(J)], axis=0)
    rps_t_recal = np.array([nrps_item(Q_t_recal[j], H_t) for j in range(J)])

    rng = np.random.default_rng(SEED + 77777 + stable_offset(tag))
    d_sp, d_pe = np.zeros(B_REPS), np.zeros(B_REPS)
    d_sp_ce, d_pe_ce = np.zeros(B_REPS), np.zeros(B_REPS)
    d_sp_tvd, d_pe_tvd = np.zeros(B_REPS), np.zeros(B_REPS)
    d_sp_h3, d_pe_h3 = np.zeros(B_REPS), np.zeros(B_REPS)
    picks_pr, picks_sp, picks_pe = np.zeros(J), np.zeros(J), np.zeros(J)

    for rep in range(B_REPS):
        ws = rng.multinomial(Ts, np.full(Ts, 1.0 / Ts))
        wt = rng.multinomial(Tt, np.full(Tt, 1.0 / Tt))
        vi_t = np.repeat(np.arange(Ts), ws)
        ti_t = np.repeat(np.arange(Tt), wt)
        vi = np.concatenate([t2i_s[t] for t in vi_t])
        ti = np.concatenate([t2i_t[t] for t in ti_t])

        j_pr = int(np.argmin(np.mean(rps_s[:, vi], axis=1)))
        j_sp = int(np.argmax([spearman_1d(eq_s[j, vi], eh_s[vi]) for j in range(J)]))
        j_pe = int(np.argmax([pearson_1d(eq_s[j, vi], eh_s[vi]) for j in range(J)]))
        picks_pr[j_pr] += 1.0
        picks_sp[j_sp] += 1.0
        picks_pe[j_pe] += 1.0

        br_t = np.mean(H_t[ti], axis=0, keepdims=True)
        bt = float(np.mean(nrps_item(np.repeat(br_t, len(ti), axis=0), H_t[ti])))
        te_r = np.mean(rps_t[:, ti], axis=1)
        te_c = np.mean(ce_t[:, ti], axis=1)
        te_v = np.mean(tvd_t[:, ti], axis=1)
        te_r3 = np.mean(rps_t_recal[:, ti], axis=1)

        d_sp[rep] = (te_r[j_sp] - te_r[j_pr]) / bt * 100.0
        d_pe[rep] = (te_r[j_pe] - te_r[j_pr]) / bt * 100.0
        d_sp_ce[rep] = te_c[j_sp] - te_c[j_pr]
        d_pe_ce[rep] = te_c[j_pe] - te_c[j_pr]
        d_sp_tvd[rep] = (te_v[j_sp] - te_v[j_pr]) * 100.0
        d_pe_tvd[rep] = (te_v[j_pe] - te_v[j_pr]) * 100.0
        d_sp_h3[rep] = (te_r3[j_sp] - te_r3[j_pr]) / bt * 100.0
        d_pe_h3[rep] = (te_r3[j_pe] - te_r3[j_pr]) / bt * 100.0

    return {
        "n_src_tasks": Ts,
        "n_tgt_tasks": Tt,
        "n_judges": J,
        "judges": src_bundle["judges"],
        "vs_spearman_nrps_sp": summarize_boot(d_sp),
        "vs_pearson_nrps_sp": summarize_boot(d_pe),
        "vs_spearman_ce_nats": summarize_boot(d_sp_ce),
        "vs_pearson_ce_nats": summarize_boot(d_pe_ce),
        "vs_spearman_tvd_x100": summarize_boot(d_sp_tvd),
        "vs_pearson_tvd_x100": summarize_boot(d_pe_tvd),
        "h3_source_recal_vs_spearman_sp": summarize_boot(d_sp_h3),
        "h3_source_recal_vs_pearson_sp": summarize_boot(d_pe_h3),
        "pick_shares": {
            "proper": {src_bundle["judges"][j]: float(picks_pr[j] / B_REPS) for j in range(J)},
            "spearman": {src_bundle["judges"][j]: float(picks_sp[j] / B_REPS) for j in range(J)},
            "pearson": {src_bundle["judges"][j]: float(picks_pe[j] / B_REPS) for j in range(J)},
        },
    }


def main() -> int:
    D = load_data()
    all_idx = list(range(len(D["judges"])))
    front4_idx = [i for i, m in enumerate(D["judges_meta"]) if m["tier"] == "frontier"]

    m_A = D["pools"] == "CodeSpec-A"
    m_B20 = (D["pools"] == "CodeSpec-B") & D["non_ph"]
    m_B25 = D["pools"] == "CodeSpec-B"
    m_S45 = m_A | m_B20
    m_S50 = m_A | m_B25

    # Per-judge summaries on each clean set
    b_A_all = make_subset_bundle(D, m_A, all_idx, common_valid=True)
    b_B20_all = make_subset_bundle(D, m_B20, all_idx, common_valid=True)
    b_S45_all = make_subset_bundle(D, m_S45, all_idx, common_valid=True)
    b_S45_all_imp = make_subset_bundle(D, m_S45, all_idx, common_valid=False)
    b_A_all_imp = make_subset_bundle(D, m_A, all_idx, common_valid=False)
    b_B25_all = make_subset_bundle(D, m_B25, all_idx, common_valid=True)
    b_S50_all = make_subset_bundle(D, m_S50, all_idx, common_valid=True)

    b_A_f4 = make_subset_bundle(D, m_A, front4_idx, common_valid=True)
    b_B20_f4 = make_subset_bundle(D, m_B20, front4_idx, common_valid=True)
    b_S45_f4 = make_subset_bundle(D, m_S45, front4_idx, common_valid=True)

    pj_A = per_judge_summary(b_A_all)
    pj_B20 = per_judge_summary(b_B20_all)
    pj_S45 = per_judge_summary(b_S45_all)

    # Oracle Above-Base-Rate (skill > 0) sub-pools
    pos_A_idx = [D["judges"].index(r["judge"]) for r in pj_A if r["skill"] > 0.0]
    pos_B20_idx = [D["judges"].index(r["judge"]) for r in pj_B20 if r["skill"] > 0.0]
    pos_S45_idx = [D["judges"].index(r["judge"]) for r in pj_S45 if r["skill"] > 0.0]

    b_A_pos = make_subset_bundle(D, m_A, pos_A_idx, common_valid=True)
    b_B20_pos = make_subset_bundle(D, m_B20, pos_B20_idx, common_valid=True)
    b_S45_pos = make_subset_bundle(D, m_S45, pos_S45_idx, common_valid=True)

    configs = {
        # Primary family (sets x pools with >= 2 judges)
        "S45__All11__m28": {"bundle": b_S45_all, "m_val": 28, "k1_mode": False, "train_filter_pos": False, "primary": True},
        "A__All11__m12": {"bundle": b_A_all, "m_val": 12, "k1_mode": False, "train_filter_pos": False, "primary": True},
        "B20__All11__m10": {"bundle": b_B20_all, "m_val": 10, "k1_mode": False, "train_filter_pos": False, "primary": True},
        "S45__Frontier4__m28": {"bundle": b_S45_f4, "m_val": 28, "k1_mode": False, "train_filter_pos": False, "primary": True},
        "A__Frontier4__m12": {"bundle": b_A_f4, "m_val": 12, "k1_mode": False, "train_filter_pos": False, "primary": True},
        "B20__Frontier4__m10": {"bundle": b_B20_f4, "m_val": 10, "k1_mode": False, "train_filter_pos": False, "primary": True},
        # Secondary: leak-free train-filtered Above-Base-Rate, k=1 single-rater, imputation, half-split, budget curve, S25/S50
        "S45__All11_TrainPos__m28": {"bundle": b_S45_all, "m_val": 28, "k1_mode": False, "train_filter_pos": True, "primary": False},
        "A__All11_TrainPos__m12": {"bundle": b_A_all, "m_val": 12, "k1_mode": False, "train_filter_pos": True, "primary": False},
        "B20__All11_TrainPos__m10": {"bundle": b_B20_all, "m_val": 10, "k1_mode": False, "train_filter_pos": True, "primary": False},
        "S45__All11__m28__k1": {"bundle": b_S45_all, "m_val": 28, "k1_mode": True, "train_filter_pos": False, "primary": False},
        "S45__Frontier4__m28__k1": {"bundle": b_S45_f4, "m_val": 28, "k1_mode": True, "train_filter_pos": False, "primary": False},
        "B20__Frontier4__m10__k1": {"bundle": b_B20_f4, "m_val": 10, "k1_mode": True, "train_filter_pos": False, "primary": False},
        "S45__All11_Imputed__m28": {"bundle": b_S45_all_imp, "m_val": 28, "k1_mode": False, "train_filter_pos": False, "primary": False},
        "A__All11_Imputed__m12": {"bundle": b_A_all_imp, "m_val": 12, "k1_mode": False, "train_filter_pos": False, "primary": False},
        "S45__All11__m22": {"bundle": b_S45_all, "m_val": 22, "k1_mode": False, "train_filter_pos": False, "primary": False},
        "S45__All11__m12": {"bundle": b_S45_all, "m_val": 12, "k1_mode": False, "train_filter_pos": False, "primary": False},
        "S45__All11__m6": {"bundle": b_S45_all, "m_val": 6, "k1_mode": False, "train_filter_pos": False, "primary": False},
        "B25__All11__m12": {"bundle": b_B25_all, "m_val": 12, "k1_mode": False, "train_filter_pos": False, "primary": False},
        "S50__All11__m28": {"bundle": b_S50_all, "m_val": 28, "k1_mode": False, "train_filter_pos": False, "primary": False},
    }
    if len(pos_S45_idx) >= 2:
        configs["S45__AboveBase__m28"] = {"bundle": b_S45_pos, "m_val": 28, "k1_mode": False, "train_filter_pos": False, "primary": True}
    if len(pos_A_idx) >= 2:
        configs["A__AboveBase__m12"] = {"bundle": b_A_pos, "m_val": 12, "k1_mode": False, "train_filter_pos": False, "primary": True}
    if len(pos_B20_idx) >= 2:
        configs["B20__AboveBase__m10"] = {"bundle": b_B20_pos, "m_val": 10, "k1_mode": False, "train_filter_pos": False, "primary": True}
    G.update(configs)

    jobs = [(k, rep) for k in configs for rep in range(B_REPS)]
    with get_context("spawn").Pool(initializer=_init_worker, initargs=(configs,)) as pool:
        res_list = pool.map(_within_worker, jobs, chunksize=128)

    by_key: dict[str, dict] = {
        k: {
            "sp_nrps": np.zeros(B_REPS),
            "pe_nrps": np.zeros(B_REPS),
            "sp_ce": np.zeros(B_REPS),
            "pe_ce": np.zeros(B_REPS),
            "sp_tvd": np.zeros(B_REPS),
            "pe_tvd": np.zeros(B_REPS),
            "p_pr": np.zeros(len(configs[k]["bundle"]["judges"])),
            "p_sp": np.zeros(len(configs[k]["bundle"]["judges"])),
            "p_pe": np.zeros(len(configs[k]["bundle"]["judges"])),
        }
        for k in configs
    }
    for k, rep, sn, pn, sc, pc, st, pt, ppr, psp, ppe in res_list:
        d = by_key[k]
        d["sp_nrps"][rep] = sn
        d["pe_nrps"][rep] = pn
        d["sp_ce"][rep] = sc
        d["pe_ce"][rep] = pc
        d["sp_tvd"][rep] = st
        d["pe_tvd"][rep] = pt
        d["p_pr"] += ppr
        d["p_sp"] += psp
        d["p_pe"] += ppe

    within_out = {}
    primary_keys = [k for k, v in configs.items() if v["primary"]]
    for k, v in configs.items():
        d = by_key[k]
        b = v["bundle"]
        within_out[k] = {
            "n_tasks": b["n_tasks"],
            "m_val": v["m_val"],
            "n_items": b["n_items"],
            "n_ratings": b["n_ratings"],
            "n_judges": len(b["judges"]),
            "judges": b["judges"],
            "k1_mode": v["k1_mode"],
            "train_filter_pos": v["train_filter_pos"],
            "primary": v["primary"],
            "vs_spearman_nrps_sp": summarize_boot(d["sp_nrps"]),
            "vs_pearson_nrps_sp": summarize_boot(d["pe_nrps"]),
            "vs_spearman_ce_nats": summarize_boot(d["sp_ce"]),
            "vs_pearson_ce_nats": summarize_boot(d["pe_ce"]),
            "vs_spearman_tvd_x100": summarize_boot(d["sp_tvd"]),
            "vs_pearson_tvd_x100": summarize_boot(d["pe_tvd"]),
            "pick_shares": {
                "proper": {b["judges"][j]: float(d["p_pr"][j] / B_REPS) for j in range(len(b["judges"]))},
                "spearman": {b["judges"][j]: float(d["p_sp"][j] / B_REPS) for j in range(len(b["judges"]))},
                "pearson": {b["judges"][j]: float(d["p_pe"][j] / B_REPS) for j in range(len(b["judges"]))},
            },
        }

    # Holm-Bonferroni across the 9 primary cells (separately for Spearman and Pearson)
    sp_holm = holm([within_out[k]["vs_spearman_nrps_sp"]["p_two_sided"] for k in primary_keys])
    pe_holm = holm([within_out[k]["vs_pearson_nrps_sp"]["p_two_sided"] for k in primary_keys])
    for k, sh, ph in zip(primary_keys, sp_holm, pe_holm):
        within_out[k]["vs_spearman_nrps_sp"]["p_holm_9"] = sh
        within_out[k]["vs_pearson_nrps_sp"]["p_holm_9"] = ph

    # Cross-pool shift transfer (CodeSpec-A <-> CodeSpec-B, 0 shared tasks/items)
    transfer_out = {
        "A_to_B20__All11": run_cross_pool_transfer(b_A_all, b_B20_all, "A_to_B20__All11"),
        "B20_to_A__All11": run_cross_pool_transfer(b_B20_all, b_A_all, "B20_to_A__All11"),
        "A_to_B20__Frontier4": run_cross_pool_transfer(b_A_f4, b_B20_f4, "A_to_B20__Frontier4"),
        "B20_to_A__Frontier4": run_cross_pool_transfer(b_B20_f4, b_A_f4, "B20_to_A__Frontier4"),
    }

    report = {
        "seed": SEED,
        "B_reps": B_REPS,
        "splits_per_rep": SPLITS,
        "per_judge": {
            "CodeSpec-A": pj_A,
            "CodeSpec-B_S20": pj_B20,
            "CodeSpec-Pool_S45": pj_S45,
        },
        "within_pool": within_out,
        "cross_pool_transfer": transfer_out,
    }
    (OUT_DIR / "exp111_results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    # Summary CSV
    with open(OUT_DIR / "exp111_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "cell", "primary", "n_tasks", "m_val", "n_items", "n_judges",
            "sp_mean", "sp_lo", "sp_hi", "sp_p", "sp_p_holm",
            "pe_mean", "pe_lo", "pe_hi", "pe_p", "pe_p_holm",
            "sp_ce", "pe_ce", "sp_tvd", "pe_tvd",
        ])
        for k, r in within_out.items():
            sp = r["vs_spearman_nrps_sp"]
            pe = r["vs_pearson_nrps_sp"]
            w.writerow([
                k, r["primary"], r["n_tasks"], r["m_val"], r["n_items"], r["n_judges"],
                f"{sp['mean']:.4f}", f"{sp['ci95'][0]:.4f}", f"{sp['ci95'][1]:.4f}",
                f"{sp['p_two_sided']:.4f}", f"{sp.get('p_holm_9', float('nan')):.4f}",
                f"{pe['mean']:.4f}", f"{pe['ci95'][0]:.4f}", f"{pe['ci95'][1]:.4f}",
                f"{pe['p_two_sided']:.4f}", f"{pe.get('p_holm_9', float('nan')):.4f}",
                f"{r['vs_spearman_ce_nats']['mean']:.4f}", f"{r['vs_pearson_ce_nats']['mean']:.4f}",
                f"{r['vs_spearman_tvd_x100']['mean']:.4f}", f"{r['vs_pearson_tvd_x100']['mean']:.4f}",
            ])

    # Compact stdout table
    print("=== PER-JUDGE SKILL & SPEARMAN (CodeSpec-A / CodeSpec-B S20 / Pool S45) ===")
    for name in D["judges"]:
        a = next(x for x in pj_A if x["judge"] == name)
        b = next(x for x in pj_B20 if x["judge"] == name)
        p = next(x for x in pj_S45 if x["judge"] == name)
        print(
            f"{name:22s} | A: skill={a['skill_pct']:+6.2f}% sp={a['spearman']:+.3f} "
            f"| B20: skill={b['skill_pct']:+6.2f}% sp={b['spearman']:+.3f} "
            f"| S45: skill={p['skill_pct']:+6.2f}% sp={p['spearman']:+.3f}"
        )
    print("\n=== PRIMARY WITHIN-POOL SELECTION (Skill Points, Positive = Proper Wins) ===")
    for k in primary_keys:
        r = within_out[k]
        sp, pe = r["vs_spearman_nrps_sp"], r["vs_pearson_nrps_sp"]
        print(
            f"{k:24s} (J={r['n_judges']:2d}) | Sp: {sp['mean']:+6.2f} [{sp['ci95'][0]:+6.2f}, {sp['ci95'][1]:+6.2f}] pH={sp['p_holm_9']:.4f} "
            f"| Pe: {pe['mean']:+6.2f} [{pe['ci95'][0]:+6.2f}, {pe['ci95'][1]:+6.2f}] pH={pe['p_holm_9']:.4f}"
        )
    print("\n=== CROSS-POOL TRANSFER (CodeSpec-A <-> CodeSpec-B) ===")
    for k, r in transfer_out.items():
        sp, pe = r["vs_spearman_nrps_sp"], r["vs_pearson_nrps_sp"]
        h3s, h3p = r["h3_source_recal_vs_spearman_sp"], r["h3_source_recal_vs_pearson_sp"]
        print(
            f"{k:24s} | Raw Sp: {sp['mean']:+6.2f} [{sp['ci95'][0]:+6.2f}, {sp['ci95'][1]:+6.2f}] "
            f"| Raw Pe: {pe['mean']:+6.2f} [{pe['ci95'][0]:+6.2f}, {pe['ci95'][1]:+6.2f}] "
            f"| H3 Sp: {h3s['mean']:+6.2f} | H3 Pe: {h3p['mean']:+6.2f}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
