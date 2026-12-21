#!/usr/bin/env python3
"""Exp 104: Finite-Rater Noise & Debiased Proper Scores (k = 1, 2, 3, 5 raters/item).

Reviewer 2 attack: 'Real evals only have k=1-3 human raters per item, not 5-100.'
Subsamples individual human ratings WITHOUT replacement from true vote counts on Exp 94's 4 multi-rater sets
(Humicroedit 5 raters/item, SBIC 3 raters/item, DynaSent R1 5 raters/item, DynaSent R2 5 raters/item).
Note: For each item, only evaluates k <= min_raters_available (or clips to available raters and reports mean k_eff).

Compares 6 validation selectors (n_val=100, evaluated against FULL true human distribution on held-out test split):
  1. Unbiased nRPS (linear-in-h_k: E[RPS(q, e_Y)] = sum_m (cq_m^2 - 2 cq_m ch_k,m + ch_k,m)/(K-1), unbiased even at k=1!)
  2. Naive plug-in nRPS (sum_m (cq_m - ch_k,m)^2 / (K-1), has finite-k variance bias on ch_k^2)
  3. Unbiased Brier (linear-in-h_k: sum_c (q_c^2 - 2 q_c h_k,c + h_k,c), unbiased even at k=1!)
  4. Naive plug-in Brier (sum_c (q_c - h_k,c)^2)
  5. Spearman (against noisy k-rater mean score)
  6. Pearson (against noisy k-rater mean score)
  7. Cohen's kappa (argmax judge vs k-rater majority/single label)

B=300 item-clustered bootstrap replicates x 10 splits = 3,000 splits per (set, k).
"""
from __future__ import annotations
import csv, gzip, json, math, time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

SEED = 202612104
K_GRID = [1, 2, 3, 5]
N_VAL = 100
B_REPS = 300
SPLITS = 10
G = {}

def floor_p(p):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * 1e-6) * p + 1e-6

def nrps_unbiased(q, h):
    k = q.shape[-1]
    cq = np.cumsum(q, axis=-1)[..., :-1]
    ch = np.cumsum(h, axis=-1)[..., :-1]
    return np.sum(cq ** 2 - 2.0 * cq * ch + ch, axis=-1) / (k - 1)

def nrps_plugin(q, h):
    k = q.shape[-1]
    cq = np.cumsum(q, axis=-1)[..., :-1]
    ch = np.cumsum(h, axis=-1)[..., :-1]
    return np.sum((cq - ch) ** 2, axis=-1) / (k - 1)

def brier_unbiased(q, h):
    return np.sum(q ** 2 - 2.0 * q * h + h, axis=-1)

def brier_plugin(q, h):
    return np.sum((q - h) ** 2, axis=-1)

def spearman_1d(x, y):
    rx, ry = rankdata(x), rankdata(y)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0

def pearson_1d(x, y):
    dx, dy = x - x.mean(), y - y.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0

def cohen_kappa(y_pred, y_true, K):
    cm = np.zeros((K, K), float)
    np.add.at(cm, (y_true, y_pred), 1.0)
    n = np.sum(cm)
    if n == 0:
        return 0.0
    po = np.trace(cm) / n
    pe = float(np.sum(np.sum(cm, axis=0) * np.sum(cm, axis=1)) / (n * n))
    return float((po - pe) / (1.0 - pe)) if (1.0 - pe) > 1e-12 else 0.0

def subsample_raters(C, k, rng):
    """Subsample min(k, n_i) individual ratings without replacement per item from count matrix C (N, K_cls)."""
    N, K_cls = C.shape
    H_sub = np.zeros((N, K_cls), float)
    for i in range(N):
        ci = C[i].astype(int)
        tot = int(ci.sum())
        if tot <= k:
            H_sub[i] = ci / tot
        else:
            # Build pool of individual ratings (tot <= 10 for Exp 94, super fast)
            pool = np.repeat(np.arange(K_cls), ci)
            draw = rng.choice(pool, size=k, replace=False)
            bc = np.bincount(draw, minlength=K_cls)
            H_sub[i] = bc / k
    return H_sub

def load_exp94():
    base = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/data_frozen"
    items_by_set = defaultdict(list)
    with gzip.open(base / "items.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            items_by_set[r["set"]].append(r)

    fc_files = sorted((base / "forecasts").glob("*.jsonl.gz"))
    judges = [p.name.replace(".jsonl.gz", "") for p in fc_files]
    fc_map = {}
    for j, p in zip(judges, fc_files):
        m = {}
        with gzip.open(p, "rt") as f:
            for line in f:
                r = json.loads(line)
                m[r["id"]] = r["p_raw"]
        fc_map[j] = m

    data = {}
    for s, items in items_by_set.items():
        ids = [it["id"] for it in items if all(it["id"] in fc_map[j] for j in judges)]
        id_to_it = {it["id"]: it for it in items}
        C = np.array([id_to_it[i]["counts"] for i in ids], int)
        H = C / C.sum(axis=1, keepdims=True)
        K = C.shape[1]
        Qs = []
        for j in judges:
            p = np.array([fc_map[j][i] for i in ids], float)
            if s.startswith("dynasent"):
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            Qs.append(floor_p(p))
        data[s] = {"Q": np.stack(Qs, 0), "C": C, "H": H, "K": K, "N": len(ids), "mean_raters": float(np.mean(C.sum(axis=1)))}
    return data

def worker(args):
    s, k_rat, rep = args
    Q, C, H, K = G[s]["Q"], G[s]["C"], G[s]["H"], G[s]["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=float)
    rng = np.random.default_rng(SEED + rep * 1019 + k_rat * 97 + (hash(s) % 977))

    # Leak-free outer item-clustered bootstrap: split UNIQUE original items first, keep all copies on one side
    boot_w = rng.multinomial(N, np.full(N, 1.0 / N))
    Qb, Cb, Hb_true = Q, C, H
    Hb_noisy = subsample_raters(Cb, k_rat, rng)

    eq_b = np.tensordot(Qb, vals, axes=([-1], [0]))  # (J, N)
    eh_noisy = Hb_noisy @ vals
    pred_b = np.argmax(Qb, axis=-1)  # (J, N)
    y_noisy = np.argmax(Hb_noisy, axis=-1)  # (N,)

    # Precompute item-level validation scores against NOISY k-rater distribution
    val_nrps_u = np.array([nrps_unbiased(Qb[j], Hb_noisy) for j in range(J)])
    val_nrps_p = np.array([nrps_plugin(Qb[j], Hb_noisy) for j in range(J)])
    val_br_u = np.array([brier_unbiased(Qb[j], Hb_noisy) for j in range(J)])
    val_br_p = np.array([brier_plugin(Qb[j], Hb_noisy) for j in range(J)])
    # Precompute TRUE test nRPS against FULL human distribution
    true_nrps = np.array([nrps_unbiased(Qb[j], Hb_true) for j in range(J)])

    sels = ["nrps_unbiased", "nrps_plugin", "brier_unbiased", "brier_plugin", "spearman", "pearson", "kappa"]
    reg = {sel: [] for sel in sels}

    for sp in range(SPLITS):
        perm = rng.permutation(N)
        v_orig, t_orig = perm[:N_VAL], perm[N_VAL:]
        vi = np.repeat(v_orig, boot_w[v_orig])
        ti = np.repeat(t_orig, boot_w[t_orig])
        if len(vi) < 3: vi = v_orig
        if len(ti) < 3: ti = t_orig
        assert len(np.intersect1d(vi, ti)) == 0
        br_t = np.mean(Hb_true[ti], axis=0, keepdims=True)
        bt = float(np.mean(nrps_unbiased(np.repeat(br_t, len(ti), axis=0), Hb_true[ti])))
        test_r = np.mean(true_nrps[:, ti], axis=1)
        oracle = float(np.min(test_r))

        picks = {
            "nrps_unbiased": int(np.argmin(np.mean(val_nrps_u[:, vi], axis=1))),
            "nrps_plugin": int(np.argmin(np.mean(val_nrps_p[:, vi], axis=1))),
            "brier_unbiased": int(np.argmin(np.mean(val_br_u[:, vi], axis=1))),
            "brier_plugin": int(np.argmin(np.mean(val_br_p[:, vi], axis=1))),
            "spearman": int(np.argmax([spearman_1d(eq_b[j, vi], eh_noisy[vi]) for j in range(J)])),
            "pearson": int(np.argmax([pearson_1d(eq_b[j, vi], eh_noisy[vi]) for j in range(J)])),
            "kappa": int(np.argmax([cohen_kappa(pred_b[j, vi], y_noisy[vi], K) for j in range(J)])),
        }
        for sel, j in picks.items():
            reg[sel].append((test_r[j] - oracle) / bt * 100.0)

    out_mean = {sel: float(np.mean(reg[sel])) for sel in sels}
    return s, k_rat, rep, out_mean

def main():
    t0 = time.time()
    data = load_exp94()
    G.update(data)
    tasks = [(s, k_rat, r) for s in sorted(data.keys()) for k_rat in K_GRID for r in range(B_REPS)]
    with Pool(4) as pool:
        res_list = pool.map(worker, tasks)

    by_sk = defaultdict(list)
    for s, k_rat, rep, d in res_list:
        by_sk[(s, k_rat)].append(d)

    sels = ["nrps_unbiased", "nrps_plugin", "brier_unbiased", "brier_plugin", "spearman", "pearson", "kappa"]
    summary = {"meta": {"k_grid": K_GRID, "n_val": N_VAL, "b_reps": B_REPS, "splits": SPLITS, "elapsed_s": round(time.time() - t0, 1)}, "cells": {}}
    csv_rows = []
    for s in sorted(data.keys()):
        for k_rat in K_GRID:
            arrs = {sel: np.array([x[sel] for x in by_sk[(s, k_rat)]]) for sel in sels}
            cell = {"set": s, "k": k_rat, "mean_raters_avail": data[s]["mean_raters"], "regret": {}, "diff_vs_nrps_unbiased": {}}
            for sel in sels:
                cell["regret"][sel] = {"mean": float(np.mean(arrs[sel])), "lo": float(np.percentile(arrs[sel], 2.5)), "hi": float(np.percentile(arrs[sel], 97.5))}
                if sel != "nrps_unbiased":
                    d = arrs[sel] - arrs["nrps_unbiased"]
                    cell["diff_vs_nrps_unbiased"][sel] = {"mean": float(np.mean(d)), "lo": float(np.percentile(d, 2.5)), "hi": float(np.percentile(d, 97.5))}
            summary["cells"][f"{s}|k={k_rat}"] = cell
            csv_rows.append({
                "set": s, "k": k_rat,
                "nrps_u": f"{cell['regret']['nrps_unbiased']['mean']:.2f}",
                "nrps_p": f"{cell['regret']['nrps_plugin']['mean']:.2f}",
                "brier_u": f"{cell['regret']['brier_unbiased']['mean']:.2f}",
                "spearman": f"{cell['regret']['spearman']['mean']:.2f}",
                "pearson": f"{cell['regret']['pearson']['mean']:.2f}",
                "kappa": f"{cell['regret']['kappa']['mean']:.2f}",
                "sp_minus_nrpsu": f"{cell['diff_vs_nrps_unbiased']['spearman']['mean']:+.2f} [{cell['diff_vs_nrps_unbiased']['spearman']['lo']:+.2f},{cell['diff_vs_nrps_unbiased']['spearman']['hi']:+.2f}]",
                "pe_minus_nrpsu": f"{cell['diff_vs_nrps_unbiased']['pearson']['mean']:+.2f} [{cell['diff_vs_nrps_unbiased']['pearson']['lo']:+.2f},{cell['diff_vs_nrps_unbiased']['pearson']['hi']:+.2f}]",
            })

    (OUT / "finite_rater_exp104.json").write_text(json.dumps(summary, indent=2))
    with open(OUT / "finite_rater_exp104.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    print(f"Exp 104 done in {summary['meta']['elapsed_s']}s. Regret in nRPS skill points (lower=better):")
    for r in csv_rows:
        print(f"  {r['set']:15s} k={r['k']} | nRPS_u={r['nrps_u']:5s} nRPS_p={r['nrps_p']:5s} Br_u={r['brier_u']:5s} Sp={r['spearman']:5s} Pe={r['pearson']:5s} Kap={r['kappa']:5s} | Sp-Pr={r['sp_minus_nrpsu']} | Pe-Pr={r['pe_minus_nrpsu']}")

if __name__ == "__main__":
    main()
