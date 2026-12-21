#!/usr/bin/env python3
"""Exp 103: Post-Hoc Recalibration Under Distribution Shift (Stress-Testing H3).

Tests whether 'pick by correlation and recalibrate on source A' degrades more than proper-score selection
when deployed on shifted target B:
  1. Natural domain shift: DynaSent R1 -> R2 and R2 -> R1
  2. Agreement-stratum shift: High-agreement -> Low-agreement and Low -> High (all 4 Exp 94 sets)
  3. Text-length shift: Short -> Long and Long -> Short (all 4 Exp 94 sets)

Recalibrator: temperature scaling + bias (affine-logit / Dirichlet-diag with L2 ridge=1e-2, clip=1e-3, matching Exp 93 F2 stability).
Bootstrap: B=500 item-clustered replicates (resample source A and target B independently), n_val=100 from source A.
"""
from __future__ import annotations
import csv, gzip, json, math, time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.stats import rankdata

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

SEED = 202612103
N_VAL = 100
B_REPS = 300
G = {}

def floor_p(p, eps=1e-6):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * eps) * p + eps

def softmax(z):
    z = z - np.max(z, axis=-1, keepdims=True)
    ez = np.exp(z)
    return ez / np.sum(ez, axis=-1, keepdims=True)

def nrps_per_item(q, h):
    k = q.shape[-1]
    cq = np.cumsum(q, axis=-1)[..., :-1]
    ch = np.cumsum(h, axis=-1)[..., :-1]
    return np.sum(cq ** 2 - 2.0 * cq * ch + ch, axis=-1) / (k - 1)

def spearman_1d(x, y):
    rx, ry = rankdata(x), rankdata(y)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0

def pearson_1d(x, y):
    dx, dy = x - x.mean(), y - y.mean()
    d = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 0 else 0.0

def fit_recal_temp_bias(q_tr, h_tr, clip=1e-3, ridge=1e-2):
    """Exp 93 F2-style temperature + class-bias logistic recalibrator: softmax(a * log(q_clip) + b), minimizing CE + ridge."""
    K = q_tr.shape[-1]
    logq = np.log(floor_p(q_tr, clip))
    def loss_grad(theta):
        a = theta[0]
        b = theta[1:]
        z = a * logq + b[None, :]
        p = softmax(z)
        # Cross-entropy against h_tr + ridge on (a-1)^2 + ||b||^2
        ce = -np.mean(np.sum(h_tr * np.log(np.maximum(p, 1e-12)), axis=-1))
        reg = 0.5 * ridge * ((a - 1.0) ** 2 + np.sum(b ** 2))
        diff = (p - h_tr) / len(h_tr)
        ga = float(np.sum(diff * logq)) + ridge * (a - 1.0)
        gb = np.sum(diff, axis=0) + ridge * b
        return float(ce + reg), np.concatenate([[ga], gb])

    x0 = np.zeros(K + 1)
    x0[0] = 1.0
    res = minimize(loss_grad, x0, jac=True, method="L-BFGS-B", options={"maxiter": 150, "ftol": 1e-6})
    return res.x

def apply_recal(q, theta, clip=1e-3):
    logq = np.log(floor_p(q, clip))
    return floor_p(softmax(theta[0] * logq + theta[1:][None, :]), 1e-6)

def item_text_len(fields: dict) -> int:
    return sum(len(str(v)) for v in fields.values())

def item_agreement(counts: list) -> float:
    c = np.asarray(counts, float)
    return float(np.max(c) / np.sum(c))

def load_shifts():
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

    raw = {}
    for s, items in items_by_set.items():
        ids = [it["id"] for it in items if all(it["id"] in fc_map[j] for j in judges)]
        id_to_it = {it["id"]: it for it in items}
        K = len(id_to_it[ids[0]]["counts"])
        H = np.array([np.array(id_to_it[i]["counts"], float) / sum(id_to_it[i]["counts"]) for i in ids])
        ag = np.array([item_agreement(id_to_it[i]["counts"]) for i in ids])
        tl = np.array([item_text_len(id_to_it[i]["fields"]) for i in ids])
        Qs = []
        for j in judges:
            p = np.array([fc_map[j][i] for i in ids], float)
            if s.startswith("dynasent"):
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            Qs.append(floor_p(p))
        raw[s] = {"Q": np.stack(Qs, 0), "H": H, "K": K, "ag": ag, "tl": tl, "N": len(ids)}

    shifts = {}
    # 1. Natural domain shifts: DynaSent R1 <-> R2
    shifts["domain|dynasent_r1->r2"] = (raw["dynasent_r1"]["Q"], raw["dynasent_r1"]["H"], raw["dynasent_r2"]["Q"], raw["dynasent_r2"]["H"], 3)
    shifts["domain|dynasent_r2->r1"] = (raw["dynasent_r2"]["Q"], raw["dynasent_r2"]["H"], raw["dynasent_r1"]["Q"], raw["dynasent_r1"]["H"], 3)

    # 2. Agreement-stratum shifts & 3. Length shifts on all 4 sets
    for s, d in raw.items():
        Q, H, K, ag, tl = d["Q"], d["H"], d["K"], d["ag"], d["tl"]
        # Agreement split: high = unanimous or >= median, low = strictly below (ensure both >= 120 items)
        med_ag = float(np.median(ag))
        hi_mask = ag >= med_ag
        lo_mask = ~hi_mask
        if np.sum(lo_mask) < 120:
            # Split at sorted midpoint
            order = np.argsort(ag)
            mid = len(order) // 2
            lo_mask = np.zeros(len(ag), bool); lo_mask[order[:mid]] = True
            hi_mask = ~lo_mask
        shifts[f"agreement|{s}:high->low"] = (Q[:, hi_mask, :], H[hi_mask], Q[:, lo_mask, :], H[lo_mask], K)
        shifts[f"agreement|{s}:low->high"] = (Q[:, lo_mask, :], H[lo_mask], Q[:, hi_mask, :], H[hi_mask], K)

        # Length split: short vs long at median
        order_l = np.argsort(tl)
        mid_l = len(order_l) // 2
        sh_mask = np.zeros(len(tl), bool); sh_mask[order_l[:mid_l]] = True
        lg_mask = ~sh_mask
        shifts[f"length|{s}:short->long"] = (Q[:, sh_mask, :], H[sh_mask], Q[:, lg_mask, :], H[lg_mask], K)
        shifts[f"length|{s}:long->short"] = (Q[:, lg_mask, :], H[lg_mask], Q[:, sh_mask, :], H[sh_mask], K)

    return shifts

def worker(args):
    name, rep = args
    Qa, Ha, Qb, Hb, K = G[name]
    J, Na, _ = Qa.shape
    Nb = Qb.shape[1]
    vals = np.arange(K, dtype=float)
    rng = np.random.default_rng(SEED + rep * 1013 + (hash(name) % 991))

    # Item-clustered bootstrap: draw n_val from source A, full bootstrap sample of target B
    idx_a = rng.integers(0, Na, size=min(N_VAL, Na))
    idx_b = rng.integers(0, Nb, size=Nb)

    Qva, Hva = Qa[:, idx_a, :], Ha[idx_a]
    Qtb, Htb = Qb[:, idx_b, :], Hb[idx_b]

    # Target base-rate RPS for skill normalization
    br_b = np.mean(Htb, axis=0, keepdims=True)
    bt = float(np.mean(nrps_per_item(np.repeat(br_b, len(Htb), axis=0), Htb)))

    # Selectors on source A
    eha = Hva @ vals
    eqa = np.tensordot(Qva, vals, axes=([-1], [0]))
    val_rps = np.array([float(np.mean(nrps_per_item(Qva[j], Hva))) for j in range(J)])
    val_sp = np.array([spearman_1d(eqa[j], eha) for j in range(J)])
    val_pe = np.array([pearson_1d(eqa[j], eha) for j in range(J)])

    j_pr = int(np.argmin(val_rps))
    j_sp = int(np.argmax(val_sp))
    j_pe = int(np.argmax(val_pe))

    # Evaluate raw & source-recalibrated on shifted target B
    raw_risk = {}
    recal_risk = {}
    for j in {j_pr, j_sp, j_pe}:
        raw_risk[j] = float(np.mean(nrps_per_item(Qtb[j], Htb)))
        theta = fit_recal_temp_bias(Qva[j], Hva)
        q_cal_b = apply_recal(Qtb[j], theta)
        recal_risk[j] = float(np.mean(nrps_per_item(q_cal_b, Htb)))

    # Convert differences to target skill points (positive = proper beats comparator)
    return name, rep, {
        "raw_sp_minus_pr": (raw_risk[j_sp] - raw_risk[j_pr]) / bt * 100.0,
        "raw_pe_minus_pr": (raw_risk[j_pe] - raw_risk[j_pr]) / bt * 100.0,
        "recal_sp_minus_pr": (recal_risk[j_sp] - recal_risk[j_pr]) / bt * 100.0,
        "recal_pe_minus_pr": (recal_risk[j_pe] - recal_risk[j_pr]) / bt * 100.0,
        "recal_sp_minus_raw_pr": (recal_risk[j_sp] - raw_risk[j_pr]) / bt * 100.0,
        "recal_pr_gain_over_raw_pr": (raw_risk[j_pr] - recal_risk[j_pr]) / bt * 100.0,
    }

def main():
    t0 = time.time()
    shifts = load_shifts()
    G.update(shifts)
    tasks = [(name, r) for name in sorted(shifts.keys()) for r in range(B_REPS)]
    with Pool(4) as pool:
        res_list = pool.map(worker, tasks)

    by_shift = defaultdict(list)
    for name, rep, d in res_list:
        by_shift[name].append(d)

    keys = ["raw_sp_minus_pr", "raw_pe_minus_pr", "recal_sp_minus_pr", "recal_pe_minus_pr", "recal_sp_minus_raw_pr", "recal_pr_gain_over_raw_pr"]
    summary = {"meta": {"n_val": N_VAL, "b_reps": B_REPS, "elapsed_s": round(time.time() - t0, 1)}, "shifts": {}}
    csv_rows = []
    for name in sorted(shifts.keys()):
        Na, Nb = shifts[name][0].shape[1], shifts[name][2].shape[1]
        summary["shifts"][name] = {"Na": Na, "Nb": Nb}
        row = {"shift": name, "Na": Na, "Nb": Nb}
        for k in keys:
            arr = np.array([x[k] for x in by_shift[name]])
            p_up = float((np.sum(arr <= 0) + 1) / (len(arr) + 1))
            p_dn = float((np.sum(arr >= 0) + 1) / (len(arr) + 1))
            summary["shifts"][name][k] = {
                "mean": float(np.mean(arr)),
                "lo": float(np.percentile(arr, 2.5)),
                "hi": float(np.percentile(arr, 97.5)),
                "p2": min(1.0, 2.0 * min(p_up, p_dn)),
            }
            row[f"{k}_mean"] = f"{np.mean(arr):.2f}"
            row[f"{k}_lo"] = f"{np.percentile(arr, 2.5):.2f}"
            row[f"{k}_hi"] = f"{np.percentile(arr, 97.5):.2f}"
        csv_rows.append(row)

    (OUT / "shift_recal_exp103.json").write_text(json.dumps(summary, indent=2))
    with open(OUT / "shift_recal_exp103.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    print(f"Done in {summary['meta']['elapsed_s']}s. Positive = Proper beats Corr (skill points on shifted target B).")
    print(f"{'SHIFT':34s} | {'Raw Sp-Pr':>18s} | {'Recal Sp-Pr':>18s} | {'Recal Pe-Pr':>18s} | {'RecalSp - RawPr':>18s}")
    for name in sorted(shifts.keys()):
        d = summary["shifts"][name]
        def fmt(k): return f"{d[k]['mean']:+5.1f}[{d[k]['lo']:+5.1f},{d[k]['hi']:+5.1f}]"
        print(f"{name:34s} | {fmt('raw_sp_minus_pr'):>18s} | {fmt('recal_sp_minus_pr'):>18s} | {fmt('recal_pe_minus_pr'):>18s} | {fmt('recal_sp_minus_raw_pr'):>18s}")

if __name__ == "__main__":
    main()
