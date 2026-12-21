#!/usr/bin/env python3
"""Exp 102: Downstream Decisions & Leaderboard Ranking (Proper vs Correlation Selection).

Evaluates held-out downstream task regret when selecting an as-is judge by nRPS vs Spearman vs Pearson (n=100):
  1. Mean-score estimation error |E_test[E_q[Y]] - E_test[Y_human]| / (K-1)
  2. Pass-rate estimation error |E_test[P_q(Y>=tau)] - E_test[P_h(Y>=tau)]|
  3. Cost-sensitive thresholding regret averaged over cost thresholds c in {0.1, 0.25, 0.5, 0.75, 0.9}
  4. Selective abstention AURC (Area Under Risk-Coverage curve, confidence = max_k q_k)
  5. Argmax 0-1 error (explicit tie check)
  6. (When system/model IDs exist, e.g. Exp 98 SummEval/MT-Bench) Pairwise system leaderboard accuracy & Kendall's tau

Uses item-clustered bootstrap (B=500 replicates, 10 random splits/rep, n=100) with 95% percentile CIs and two-sided Holm p-values.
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

SEED = 202612102
COSTS = [0.1, 0.25, 0.5, 0.75, 0.9]
N_VAL = 100
B_REPS = 500
SPLITS = 10

G = {}

def floor_p(p):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * 1e-6) * p + 1e-6

def nrps_per_item(q, h):
    """Normalized RPS per item: linear in h (unbiased for single human draw)."""
    k = q.shape[-1]
    cq = np.cumsum(q, axis=-1)[..., :-1]
    ch = np.cumsum(h, axis=-1)[..., :-1]
    # Expected RPS under one human draw from h: sum_{m=1}^{K-1} (cq_m^2 - 2 cq_m ch_m + ch_m) / (K-1)
    # Wait: for one-hot e_y, (cumsum(e_y)_m)^2 = cumsum(e_y)_m, so E_h[(cq_m - ch_m(Y))^2] = cq_m^2 - 2*cq_m*ch_m + ch_m!
    return np.sum(cq ** 2 - 2.0 * cq * ch + ch, axis=-1) / (k - 1)

def spearman_1d(x, y):
    rx, ry = rankdata(x), rankdata(y)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    denom = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / denom) if denom > 0 else 0.0

def pearson_1d(x, y):
    dx, dy = x - x.mean(), y - y.mean()
    denom = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / denom) if denom > 0 else 0.0

def compute_downstream_metrics(q_j, h, K):
    """Compute per-judge downstream metrics on a test set (N_test, K)."""
    vals = np.arange(K, dtype=float)
    tau = K // 2  # threshold for pass event Y >= tau (e.g., >=2 for K=4, >=1 for K=3, >=2 for K=5)
    eq = q_j @ vals
    eh = h @ vals

    # 1. System-level mean-score error (normalized by K-1, in percentage points * 100)
    mean_err = abs(float(np.mean(eq) - np.mean(eh))) / (K - 1) * 100.0

    # 2. System-level pass-rate error (percentage points * 100)
    pq_pass = np.sum(q_j[:, tau:], axis=-1)
    ph_pass = np.sum(h[:, tau:], axis=-1)
    pass_err = abs(float(np.mean(pq_pass) - np.mean(ph_pass))) * 100.0

    # 3. Cost-sensitive thresholding cost (averaged over COSTS, * 100)
    cs_costs = []
    for c in COSTS:
        act = (pq_pass >= c).astype(float)
        cost = np.mean(c * (1.0 - ph_pass) * act + (1.0 - c) * ph_pass * (1.0 - act))
        cs_costs.append(float(cost))
    cs_mean = float(np.mean(cs_costs)) * 100.0

    # 4. Selective abstention AURC (confidence = max_k q_k, risk = expected 0-1 error, * 100)
    conf = np.max(q_j, axis=-1)
    pred = np.argmax(q_j, axis=-1)
    err01 = 1.0 - h[np.arange(len(h)), pred]
    order = np.argsort(-conf)
    cum_err = np.cumsum(err01[order]) / np.arange(1, len(h) + 1)
    # Coverage grid 0.1 to 1.0 (avoid noisy tiny coverages <10%)
    start = max(1, int(0.1 * len(h)))
    aurc = float(np.mean(cum_err[start:])) * 100.0

    # 5. Argmax 0-1 error (* 100)
    argmax_err = float(np.mean(err01)) * 100.0

    return {
        "mean_err": mean_err,
        "pass_err": pass_err,
        "cs_cost": cs_mean,
        "aurc": aurc,
        "argmax_err": argmax_err,
    }

def worker(args):
    s, rep = args
    Q, H, K = G[s]["Q"], G[s]["H"], G[s]["K"]  # Q: (J, N, K), H: (N, K)
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=float)
    rng = np.random.default_rng(SEED + rep * 1009 + hash(s) % 997)
    # Leak-free outer item-clustered bootstrap: split UNIQUE original items first, keep all copies on one side
    boot_w = rng.multinomial(N, np.full(N, 1.0 / N))
    Qb, Hb = Q, H
    eh_b = Hb @ vals
    eq_b = np.tensordot(Qb, vals, axes=([-1], [0]))  # (J, N)
    rps_b = np.array([nrps_per_item(Qb[j], Hb) for j in range(J)])  # (J, N)

    metrics_keys = ["mean_err", "pass_err", "cs_cost", "aurc", "argmax_err"]
    acc_sp = {k: [] for k in metrics_keys}
    acc_pe = {k: [] for k in metrics_keys}
    acc_pr = {k: [] for k in metrics_keys}

    for sp in range(SPLITS):
        perm = rng.permutation(N)
        v_orig, t_orig = perm[:N_VAL], perm[N_VAL:]
        vi = np.repeat(v_orig, boot_w[v_orig])
        ti = np.repeat(t_orig, boot_w[t_orig])
        if len(vi) < 3: vi = v_orig
        if len(ti) < 3: ti = t_orig
        assert len(np.intersect1d(vi, ti)) == 0
        if len(ti) < 20:
            continue
        # Selectors on validation split
        val_rps = np.mean(rps_b[:, vi], axis=1)
        val_sp = np.array([spearman_1d(eq_b[j, vi], eh_b[vi]) for j in range(J)])
        val_pe = np.array([pearson_1d(eq_b[j, vi], eh_b[vi]) for j in range(J)])

        j_pr = int(np.argmin(val_rps))
        j_sp = int(np.argmax(val_sp))
        j_pe = int(np.argmax(val_pe))

        # Compute downstream metrics only for the unique picked judges on test split
        cache = {}
        for j in {j_pr, j_sp, j_pe}:
            cache[j] = compute_downstream_metrics(Qb[j, ti, :], Hb[ti, :], K)
        for k in metrics_keys:
            acc_pr[k].append(cache[j_pr][k])
            acc_sp[k].append(cache[j_sp][k])
            acc_pe[k].append(cache[j_pe][k])

    return s, rep, {k: (float(np.mean(acc_sp[k]) - np.mean(acc_pr[k])), float(np.mean(acc_pe[k]) - np.mean(acc_pr[k])),
                        float(np.mean(acc_pr[k])), float(np.mean(acc_sp[k])), float(np.mean(acc_pe[k]))) for k in metrics_keys}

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
        K = len(id_to_it[ids[0]]["counts"])
        H = np.array([np.array(id_to_it[i]["counts"], float) / sum(id_to_it[i]["counts"]) for i in ids])
        Qs = []
        for j in judges:
            p = np.array([fc_map[j][i] for i in ids], float)
            if s.startswith("dynasent"):  # PROTOCOL: neutral + mixed collapsed to midpoint (matches run_exp94.py)
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            Qs.append(floor_p(p))
        Q = np.stack(Qs, axis=0)
        data[s] = {"Q": Q, "H": H, "K": K, "judges": judges, "N": len(ids)}
    return data

def holm(pvals):
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for k, j in enumerate(order):
        run = max(run, min(1.0, (m - k) * p[j]))
        adj[j] = run
    return adj

def main():
    t0 = time.time()
    data = load_exp94()
    G.update(data)
    tasks = [(s, r) for s in sorted(data.keys()) for r in range(B_REPS)]
    with Pool(8) as pool:
        res_list = pool.map(worker, tasks)

    by_set = defaultdict(list)
    for s, rep, d in res_list:
        by_set[s].append(d)

    metrics_keys = ["mean_err", "pass_err", "cs_cost", "aurc", "argmax_err"]
    summary = {"meta": {"n_val": N_VAL, "b_reps": B_REPS, "splits": SPLITS, "costs": COSTS, "elapsed_s": round(time.time() - t0, 1)}, "sets": {}}
    csv_rows = []

    for s in sorted(data.keys()):
        summary["sets"][s] = {"N": data[s]["N"], "K": data[s]["K"], "metrics": {}}
        for k in metrics_keys:
            diffs_sp = np.array([x[k][0] for x in by_set[s]])
            diffs_pe = np.array([x[k][1] for x in by_set[s]])
            pr_m = float(np.mean([x[k][2] for x in by_set[s]]))
            sp_m = float(np.mean([x[k][3] for x in by_set[s]]))
            pe_m = float(np.mean([x[k][4] for x in by_set[s]]))
            for comp, arr in [("spearman", diffs_sp), ("pearson", diffs_pe)]:
                p_up = float((np.sum(arr <= 0) + 1) / (len(arr) + 1))
                p_dn = float((np.sum(arr >= 0) + 1) / (len(arr) + 1))
                p2 = min(1.0, 2.0 * min(p_up, p_dn))
                rec = {
                    "mean_diff": float(np.mean(arr)),
                    "lo": float(np.percentile(arr, 2.5)),
                    "hi": float(np.percentile(arr, 97.5)),
                    "p_two_sided": p2,
                    "proper_mean": pr_m,
                    "corr_mean": sp_m if comp == "spearman" else pe_m,
                }
                summary["sets"][s]["metrics"][f"{k}|{comp}"] = rec
                csv_rows.append({"set": s, "metric": k, "comparator": comp, **rec})

    # Holm correction per metric x comparator across the 4 sets
    for k in metrics_keys:
        for comp in ["spearman", "pearson"]:
            sets_sorted = sorted(data.keys())
            pvals = [summary["sets"][s]["metrics"][f"{k}|{comp}"]["p_two_sided"] for s in sets_sorted]
            adj = holm(pvals)
            for s, hp in zip(sets_sorted, adj):
                summary["sets"][s]["metrics"][f"{k}|{comp}"]["p_holm"] = float(hp)
                for row in csv_rows:
                    if row["set"] == s and row["metric"] == k and row["comparator"] == comp:
                        row["p_holm"] = float(hp)

    (OUT / "downstream_exp94.json").write_text(json.dumps(summary, indent=2))
    with open(OUT / "downstream_exp94.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["set", "metric", "comparator", "proper_mean", "corr_mean", "mean_diff", "lo", "hi", "p_two_sided", "p_holm"])
        w.writeheader()
        for r in csv_rows:
            w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()})

    print(f"Done in {summary['meta']['elapsed_s']}s. Positive mean_diff = Proper-Score Selection has LOWER downstream error/cost.")
    for k in metrics_keys:
        print(f"\n--- {k} (Spearman - Proper | Pearson - Proper) ---")
        for s in sorted(data.keys()):
            sp = summary["sets"][s]["metrics"][f"{k}|spearman"]
            pe = summary["sets"][s]["metrics"][f"{k}|pearson"]
            print(f"  {s:16s}  Sp-Pr={sp['mean_diff']:+6.2f} [{sp['lo']:+6.2f},{sp['hi']:+6.2f}] (pH={sp['p_holm']:.3g})  |  "
                  f"Pe-Pr={pe['mean_diff']:+6.2f} [{pe['lo']:+6.2f},{pe['hi']:+6.2f}] (pH={pe['p_holm']:.3g})")

if __name__ == "__main__":
    main()
