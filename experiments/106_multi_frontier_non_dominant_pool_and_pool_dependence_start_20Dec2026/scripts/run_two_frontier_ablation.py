#!/usr/bin/env python3
"""Exp 106 Part C: Two-Frontier Pool Analysis on the 480-item matched subset (120 items/set)
adding vals_codex__gpt-6.2-astra alongside codex__gpt-6.3-astra and the 7 open-weight judges.
Item-clustered bootstrap: B=500 x 10 splits, n_val=60, n_test=60, two-sided p-values + Holm.
"""
from __future__ import annotations
import csv, gzip, hashlib, json, math, time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

REPO = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parents[1]
OUT = EXP / "results"
OUT.mkdir(parents=True, exist_ok=True)

SEED = 2026121063
N_VAL = 60
B_REPS = 500
SPLITS = 10
G = {}

OW7 = [
    "meta-llama__Llama-3.1-8B-Instruct", "google__gemma-3-12b-it", "google__gemma-3-27b-it",
    "Qwen__Qwen2.5-7B-Instruct", "Qwen__Qwen2.5-1.5B-Instruct",
    "microsoft__Phi-3.5-mini-instruct", "mistralai__Mistral-7B-Instruct-v0.3",
]
ALL9 = OW7 + ["codex__gpt-6.3-astra", "vals_codex__gpt-6.2-astra"]

POOLS = {
    "ow7_all": OW7,
    "ow7_plus_gpt63": OW7 + ["codex__gpt-6.3-astra"],
    "ow7_plus_gpt62": OW7 + ["vals_codex__gpt-6.2-astra"],
    "ow7_plus_2frontier": ALL9,
    "two_frontier_only": ["codex__gpt-6.3-astra", "vals_codex__gpt-6.2-astra"],
}

def floor_p(p):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * 1e-6) * p + 1e-6

def nrps_item(q, h):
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

def stable_offset(pool_name: str, s: str) -> int:
    h = hashlib.sha256(f"{pool_name}:{s}".encode()).hexdigest()
    return int(h[:8], 16) % 100000

def load_matched480():
    p96 = REPO / "experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/data_frozen"
    p94 = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/data_frozen/forecasts"
    p62 = EXP / "data_frozen/vals_codex__gpt-6.2-astra.jsonl"

    items_by_set = defaultdict(list)
    with gzip.open(p96 / "subset96.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            items_by_set[r["set"]].append(r)

    fc = {}
    for j in OW7:
        m = {}
        with gzip.open(p94 / f"{j}.jsonl.gz", "rt") as f:
            for line in f:
                r = json.loads(line)
                m[r["id"]] = r["p_raw"]
        fc[j] = m
    for j, fp in [("codex__gpt-6.3-astra", p96 / "codex__gpt-6.3-astra.jsonl"),
                  ("vals_codex__gpt-6.2-astra", p62)]:
        m = {}
        with open(fp) as f:
            for line in f:
                r = json.loads(line)
                m[r["id"]] = r["p_raw"]
        fc[j] = m

    data = {}
    for s, items in sorted(items_by_set.items()):
        ids = [it["id"] for it in items if all(it["id"] in fc[j] for j in ALL9)]
        id_to_it = {it["id"]: it for it in items}
        C = np.array([id_to_it[i]["counts"] for i in ids], float)
        H = C / C.sum(axis=1, keepdims=True)
        K = C.shape[1]
        jmap = {}
        for j in ALL9:
            p = np.array([fc[j][i] for i in ids], float)
            if s.startswith("dynasent") and p.shape[1] == 4:
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            jmap[j] = floor_p(p)
        data[s] = {"jmap": jmap, "H": H, "K": K, "N": len(ids)}
    return data

def worker(args):
    pool_name, s, rep = args
    jlist = POOLS[pool_name]
    Q = np.stack([G[s]["jmap"][j] for j in jlist], axis=0)
    H, K = G[s]["H"], G[s]["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=float)
    rng = np.random.default_rng(SEED + rep * 1049 + stable_offset(pool_name, s))

    # Leak-free outer item-clustered bootstrap: split UNIQUE original items first, keep all copies on one side
    boot_w = rng.multinomial(N, np.full(N, 1.0 / N))
    Qb, Hb = Q, H
    eq_b = np.tensordot(Qb, vals, axes=([-1], [0]))
    eh_b = Hb @ vals
    rps_b = np.array([nrps_item(Qb[j], Hb) for j in range(J)])

    diff_sp, diff_pe = [], []
    for _ in range(SPLITS):
        perm = rng.permutation(N)
        v_orig, t_orig = perm[:N_VAL], perm[N_VAL:]
        vi = np.repeat(v_orig, boot_w[v_orig])
        ti = np.repeat(t_orig, boot_w[t_orig])
        if len(vi) < 3: vi = v_orig
        if len(ti) < 3: ti = t_orig
        assert len(np.intersect1d(vi, ti)) == 0
        br_t = np.mean(Hb[ti], axis=0, keepdims=True)
        bt = float(np.mean(nrps_item(np.repeat(br_t, len(ti), axis=0), Hb[ti])))
        test_r = np.mean(rps_b[:, ti], axis=1)
        j_pr = int(np.argmin(np.mean(rps_b[:, vi], axis=1)))
        j_sp = int(np.argmax([spearman_1d(eq_b[j, vi], eh_b[vi]) for j in range(J)]))
        j_pe = int(np.argmax([pearson_1d(eq_b[j, vi], eh_b[vi]) for j in range(J)]))
        diff_sp.append((test_r[j_sp] - test_r[j_pr]) / bt * 100.0)
        diff_pe.append((test_r[j_pe] - test_r[j_pr]) / bt * 100.0)
    return pool_name, s, rep, float(np.mean(diff_sp)), float(np.mean(diff_pe))

def two_sided_boot_p(arr):
    arr = np.asarray(arr, float)
    B = len(arr)
    p_le = (1.0 + float(np.sum(arr <= 0.0))) / (B + 1.0)
    p_ge = (1.0 + float(np.sum(arr >= 0.0))) / (B + 1.0)
    return min(1.0, 2.0 * min(p_le, p_ge))

def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    prev = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, max(prev, pvals[idx] * (m - rank)))
        adj[idx] = val
        prev = val
    return adj

def main():
    t0 = time.time()
    data = load_matched480()
    G.update(data)

    # Population table per dataset & judge
    pop_stats = {}
    print("=== POPULATION JUDGE STATS (matched 120 items/set = 480 items) ===")
    for s, d in sorted(data.items()):
        H, K, N = d["H"], d["K"], d["N"]
        vals = np.arange(K, dtype=float)
        eh = H @ vals
        br = np.mean(H, axis=0, keepdims=True)
        b_nrps = float(np.mean(nrps_item(np.repeat(br, N, axis=0), H)))
        pop_stats[s] = {"N": N, "base_nrps": b_nrps, "judges": {}}
        print(f"\nSet: {s} (N={N}, K={K})")
        rows = []
        for j in ALL9:
            q = d["jmap"][j]
            r = float(np.mean(nrps_item(q, H)))
            skill = (1.0 - r / b_nrps) * 100.0
            eq = q @ vals
            sp = spearman_1d(eq, eh)
            pe = pearson_1d(eq, eh)
            pop_stats[s]["judges"][j] = {"nrps_skill": round(skill, 3), "spearman": round(sp, 4), "pearson": round(pe, 4)}
            rows.append((j, skill, sp, pe))
        for j, sk, sp, pe in sorted(rows, key=lambda x: -x[1]):
            print(f"  {j:38s} | skill={sk:+7.2f} | Sp={sp:+.4f} | Pe={pe:+.4f}")

    tasks = [(pn, s, r) for pn in POOLS for s in sorted(data.keys()) for r in range(B_REPS)]
    with Pool(4) as pool:
        res_list = pool.map(worker, tasks)

    by_ps = defaultdict(list)
    for pn, s, rep, dsp, dpe in res_list:
        by_ps[(pn, s)].append((dsp, dpe))

    sets = sorted(data.keys())
    summary = {
        "meta": {"n_per_set": 120, "n_total": 480, "n_val": N_VAL, "b_reps": B_REPS, "splits": SPLITS, "elapsed_s": round(time.time() - t0, 1)},
        "population": pop_stats,
        "pools": {},
    }
    csv_rows = []
    for pn in POOLS:
        summary["pools"][pn] = {}
        sp_pvals, pe_pvals = [], []
        cells = {}
        for s in sets:
            sp_arr = np.array([x[0] for x in by_ps[(pn, s)]])
            pe_arr = np.array([x[1] for x in by_ps[(pn, s)]])
            sp_p = two_sided_boot_p(sp_arr)
            pe_p = two_sided_boot_p(pe_arr)
            sp_pvals.append(sp_p)
            pe_pvals.append(pe_p)
            cells[s] = {
                "sp_minus_pr": {"mean": float(np.mean(sp_arr)), "lo": float(np.percentile(sp_arr, 2.5)), "hi": float(np.percentile(sp_arr, 97.5)), "p_raw": sp_p},
                "pe_minus_pr": {"mean": float(np.mean(pe_arr)), "lo": float(np.percentile(pe_arr, 2.5)), "hi": float(np.percentile(pe_arr, 97.5)), "p_raw": pe_p},
            }
        sp_holm = holm(sp_pvals)
        pe_holm = holm(pe_pvals)
        print(f"\n=== POOL: {pn} ({len(POOLS[pn])} judges) ===")
        for idx, s in enumerate(sets):
            cells[s]["sp_minus_pr"]["p_holm"] = sp_holm[idx]
            cells[s]["pe_minus_pr"]["p_holm"] = pe_holm[idx]
            summary["pools"][pn][s] = cells[s]
            sp = cells[s]["sp_minus_pr"]
            pe = cells[s]["pe_minus_pr"]
            csv_rows.append({
                "pool": pn, "set": s,
                "sp_mean": f"{sp['mean']:.2f}", "sp_lo": f"{sp['lo']:.2f}", "sp_hi": f"{sp['hi']:.2f}", "sp_p_holm": f"{sp['p_holm']:.4f}",
                "pe_mean": f"{pe['mean']:.2f}", "pe_lo": f"{pe['lo']:.2f}", "pe_hi": f"{pe['hi']:.2f}", "pe_p_holm": f"{pe['p_holm']:.4f}",
            })
            print(f"  {s:16s} | Sp-Pr={sp['mean']:+6.2f} [{sp['lo']:+6.2f},{sp['hi']:+6.2f}] (p_H={sp['p_holm']:.4f}) | Pe-Pr={pe['mean']:+6.2f} [{pe['lo']:+6.2f},{pe['hi']:+6.2f}] (p_H={pe['p_holm']:.4f})")

    (OUT / "two_frontier_ablation_exp106.json").write_text(json.dumps(summary, indent=2))
    with open(OUT / "two_frontier_ablation_exp106.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)
    print(f"\nDone in {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()
