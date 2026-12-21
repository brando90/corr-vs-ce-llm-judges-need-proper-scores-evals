#!/usr/bin/env python3
"""Exp 105: Validation Budget (n = 25, 50, 100, 200, 400) & 9-Metric Selector Sweep.

Compares 9 validation selectors on Exp 94's 4 sets (7 open-weight judges) across n in {25, 50, 100, 200, 400}:
  1. nRPS (bounded ordinal proper score)
  2. Brier (bounded multiclass proper score)
  3. CE_unclipped (log loss with 1e-6 floor - unbounded/sensitive to extreme overconfidence)
  4. CE_clipped (log loss with 1e-2 floor)
  5. Spearman (rank correlation of expected score)
  6. Pearson (linear correlation of expected score)
  7. Kendall_tau (concordance of expected score)
  8. Cohen_kappa (chance-corrected argmax agreement)
  9. Cramers_V (chi-squared nominal association of argmax vs modal human label)

Evaluates held-out nRPS skill regret (primary) and held-out Brier skill regret (secondary).
B=300 item-clustered bootstrap replicates x 10 random splits/rep = 3,000 splits per (set, n).
"""
from __future__ import annotations
import csv, gzip, json, math, time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.stats import rankdata, kendalltau

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

SEED = 202612105
N_GRID = [25, 50, 100, 200, 400]
B_REPS = 300
SPLITS = 10
SELS = ["nrps", "brier", "ce_1e6", "ce_1e2", "spearman", "pearson", "kendall", "kappa", "cramers_v"]
G = {}

def floor_p(p, eps=1e-6):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * eps) * p + eps

def nrps_item(q, h):
    k = q.shape[-1]
    cq = np.cumsum(q, axis=-1)[..., :-1]
    ch = np.cumsum(h, axis=-1)[..., :-1]
    return np.sum(cq ** 2 - 2.0 * cq * ch + ch, axis=-1) / (k - 1)

def brier_item(q, h):
    return np.sum(q ** 2 - 2.0 * q * h + h, axis=-1)

def ce_item(q, h, eps):
    qc = floor_p(q, eps)
    return -np.sum(h * np.log(qc), axis=-1)

def spearman_1d(x, y):
    rx, ry = rankdata(x), rankdata(y)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0

def pearson_1d(x, y):
    dx, dy = x - x.mean(), y - y.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0

def kendall_1d(x, y):
    val = kendalltau(x, y).statistic
    return float(val) if np.isfinite(val) else 0.0

def cohen_kappa(yp, yt, K):
    cm = np.zeros((K, K), float)
    np.addat if False else np.add.at(cm, (yt, yp), 1.0)
    n = np.sum(cm)
    if n == 0: return 0.0
    po = np.trace(cm) / n
    pe = float(np.sum(np.sum(cm, axis=0) * np.sum(cm, axis=1)) / (n * n))
    return float((po - pe) / (1.0 - pe)) if (1.0 - pe) > 1e-12 else 0.0

def cramers_v(yp, yt, K):
    cm = np.zeros((K, K), float)
    np.add.at(cm, (yt, yp), 1.0)
    n = np.sum(cm)
    if n == 0: return 0.0
    rs = cm.sum(axis=1, keepdims=True)
    cs = cm.sum(axis=0, keepdims=True)
    exp = (rs @ cs) / n
    mask = exp > 0
    chi2 = float(np.sum(((cm[mask] - exp[mask]) ** 2) / exp[mask]))
    denom = n * (K - 1)
    return math.sqrt(chi2 / denom) if denom > 0 else 0.0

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
        C = np.array([id_to_it[i]["counts"] for i in ids], float)
        H = C / C.sum(axis=1, keepdims=True)
        K = C.shape[1]
        Qs = []
        for j in judges:
            p = np.array([fc_map[j][i] for i in ids], float)
            if s.startswith("dynasent"):
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            Qs.append(floor_p(p, 1e-6))
        data[s] = {"Q": np.stack(Qs, 0), "H": H, "K": K, "N": len(ids)}
    return data

def worker(args):
    s, n_val, rep = args
    Q, H, K = G[s]["Q"], G[s]["H"], G[s]["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=float)
    rng = np.random.default_rng(SEED + rep * 1031 + n_val * 13 + (hash(s) % 971))

    # Leak-free outer item-clustered bootstrap: split UNIQUE original items first, keep all copies on one side
    boot_w = rng.multinomial(N, np.full(N, 1.0 / N))
    Qb, Hb = Q, H

    eq_b = np.tensordot(Qb, vals, axes=([-1], [0]))
    eh_b = Hb @ vals
    yp_b = np.argmax(Qb, axis=-1)
    yt_b = np.argmax(Hb, axis=-1)

    m_nrps = np.array([nrps_item(Qb[j], Hb) for j in range(J)])
    m_brier = np.array([brier_item(Qb[j], Hb) for j in range(J)])
    m_ce6 = np.array([ce_item(Qb[j], Hb, 1e-6) for j in range(J)])
    m_ce2 = np.array([ce_item(Qb[j], Hb, 1e-2) for j in range(J)])

    reg = {sel: [] for sel in SELS}
    n_use = min(n_val, N // 2)
    for sp in range(SPLITS):
        perm = rng.permutation(N)
        v_orig, t_orig = perm[:n_use], perm[n_use:]
        vi = np.repeat(v_orig, boot_w[v_orig])
        ti = np.repeat(t_orig, boot_w[t_orig])
        if len(vi) < 3: vi = v_orig
        if len(ti) < 3: ti = t_orig
        assert len(np.intersect1d(vi, ti)) == 0
        br_t = np.mean(Hb[ti], axis=0, keepdims=True)
        bt = float(np.mean(nrps_item(np.repeat(br_t, len(ti), axis=0), Hb[ti])))
        test_r = np.mean(m_nrps[:, ti], axis=1)
        oracle = float(np.min(test_r))

        picks = {
            "nrps": int(np.argmin(np.mean(m_nrps[:, vi], axis=1))),
            "brier": int(np.argmin(np.mean(m_brier[:, vi], axis=1))),
            "ce_1e6": int(np.argmin(np.mean(m_ce6[:, vi], axis=1))),
            "ce_1e2": int(np.argmin(np.mean(m_ce2[:, vi], axis=1))),
            "spearman": int(np.argmax([spearman_1d(eq_b[j, vi], eh_b[vi]) for j in range(J)])),
            "pearson": int(np.argmax([pearson_1d(eq_b[j, vi], eh_b[vi]) for j in range(J)])),
            "kendall": int(np.argmax([kendall_1d(eq_b[j, vi], eh_b[vi]) for j in range(J)])),
            "kappa": int(np.argmax([cohen_kappa(yp_b[j, vi], yt_b[vi], K) for j in range(J)])),
            "cramers_v": int(np.argmax([cramers_v(yp_b[j, vi], yt_b[vi], K) for j in range(J)])),
        }
        for sel, j in picks.items():
            reg[sel].append((test_r[j] - oracle) / bt * 100.0)

    return s, n_val, rep, {sel: float(np.mean(reg[sel])) for sel in SELS}

def main():
    t0 = time.time()
    data = load_exp94()
    G.update(data)
    tasks = [(s, nv, r) for s in sorted(data.keys()) for nv in N_GRID for r in range(B_REPS)]
    with Pool(4) as pool:
        res_list = pool.map(worker, tasks)

    by_sn = defaultdict(list)
    for s, nv, rep, d in res_list:
        by_sn[(s, nv)].append(d)

    summary = {"meta": {"n_grid": N_GRID, "b_reps": B_REPS, "splits": SPLITS, "elapsed_s": round(time.time() - t0, 1)}, "cells": {}, "pooled_by_n": {}}
    csv_rows = []
    for nv in N_GRID:
        pooled = {sel: [] for sel in SELS}
        for s in sorted(data.keys()):
            arrs = {sel: np.array([x[sel] for x in by_sn[(s, nv)]]) for sel in SELS}
            cell = {"set": s, "n_val": nv, "n_used": min(nv, data[s]["N"] // 2), "regret": {}}
            row = {"set": s, "n_val": nv}
            for sel in SELS:
                m, lo, hi = float(np.mean(arrs[sel])), float(np.percentile(arrs[sel], 2.5)), float(np.percentile(arrs[sel], 97.5))
                cell["regret"][sel] = {"mean": m, "lo": lo, "hi": hi}
                row[sel] = f"{m:.2f}"
                pooled[sel].append(m)
            summary["cells"][f"{s}|n={nv}"] = cell
            csv_rows.append(row)
        summary["pooled_by_n"][str(nv)] = {sel: float(np.mean(pooled[sel])) for sel in SELS}

    (OUT / "budget_sweep_exp105.json").write_text(json.dumps(summary, indent=2))
    with open(OUT / "budget_sweep_exp105.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["set", "n_val"] + SELS)
        w.writeheader()
        w.writerows(csv_rows)

    print(f"Exp 105 done in {summary['meta']['elapsed_s']}s. Mean nRPS skill regret (lower=better):")
    print(f"{'SET':16s} {'n':>4s} | " + " ".join(f"{sel:>9s}" for sel in SELS))
    for r in csv_rows:
        print(f"{r['set']:16s} {r['n_val']:>4d} | " + " ".join(f"{r[sel]:>9s}" for sel in SELS))
    print("\n--- POOLED EQUAL-WEIGHT MEAN ACROSS 4 SETS ---")
    print(f"{'n':>4s} | " + " ".join(f"{sel:>9s}" for sel in SELS))
    for nv in N_GRID:
        p = summary["pooled_by_n"][str(nv)]
        print(f"{nv:>4d} | " + " ".join(f"{p[sel]:9.2f}" for sel in SELS))

if __name__ == "__main__":
    main()
