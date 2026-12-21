#!/usr/bin/env python3
"""Exp 106 Part B: Pool-Composition Ablation on Exp 96 frozen subset96.jsonl.gz (1,200 items, 300/set)
comparing 4 judge pools:
  1. ow7_all: All 7 open-weight judges (Exp 94 pool on subset96)
  2. ow7_plus_codex: All 7 open-weight judges + Codex gpt-6.3-astra (Exp 96 dominant-judge pool)
  3. strong_only_with_codex: Codex + Gemma-3-27B + Gemma-3-12B + Llama-3.1-8B (4 strong judges)
  4. strong_ow_only: Gemma-3-27B + Gemma-3-12B + Llama-3.1-8B + Qwen2.5-7B + Mistral-7B (5 strong open-weight judges, dropping 1.5B/Phi-3.5)

B=500 item-clustered bootstrap replicates x 10 splits, n_val=100.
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

SEED = 202612106
N_VAL = 100
B_REPS = 500
SPLITS = 10
G = {}

POOLS = {
    "ow7_all": [
        "meta-llama__Llama-3.1-8B-Instruct", "google__gemma-3-12b-it", "google__gemma-3-27b-it",
        "Qwen__Qwen2.5-7B-Instruct", "Qwen__Qwen2.5-1.5B-Instruct",
        "microsoft__Phi-3.5-mini-instruct", "mistralai__Mistral-7B-Instruct-v0.3",
    ],
    "ow7_plus_codex": [
        "meta-llama__Llama-3.1-8B-Instruct", "google__gemma-3-12b-it", "google__gemma-3-27b-it",
        "Qwen__Qwen2.5-7B-Instruct", "Qwen__Qwen2.5-1.5B-Instruct",
        "microsoft__Phi-3.5-mini-instruct", "mistralai__Mistral-7B-Instruct-v0.3",
        "codex__gpt-6.3-astra",
    ],
    "strong_only_with_codex": [
        "meta-llama__Llama-3.1-8B-Instruct", "google__gemma-3-12b-it", "google__gemma-3-27b-it",
        "codex__gpt-6.3-astra",
    ],
    "strong_ow5": [
        "meta-llama__Llama-3.1-8B-Instruct", "google__gemma-3-12b-it", "google__gemma-3-27b-it",
        "Qwen__Qwen2.5-7B-Instruct", "mistralai__Mistral-7B-Instruct-v0.3",
    ],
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

def load_subset96():
    p96 = REPO / "experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/data_frozen"
    p94 = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/data_frozen/forecasts"
    items_by_set = defaultdict(list)
    with gzip.open(p96 / "subset96.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            items_by_set[r["set"]].append(r)

    fc = {}
    for j in POOLS["ow7_all"]:
        m = {}
        with gzip.open(p94 / f"{j}.jsonl.gz", "rt") as f:
            for line in f:
                r = json.loads(line)
                m[r["id"]] = r["p_raw"]
        fc[j] = m
    mc = {}
    with open(p96 / "codex__gpt-6.3-astra.jsonl") as f:
        for line in f:
            r = json.loads(line)
            mc[r["id"]] = r["p_raw"]
    fc["codex__gpt-6.3-astra"] = mc

    data = {}
    all_j = POOLS["ow7_plus_codex"]
    for s, items in items_by_set.items():
        ids = [it["id"] for it in items if all(it["id"] in fc[j] for j in all_j)]
        id_to_it = {it["id"]: it for it in items}
        C = np.array([id_to_it[i]["counts"] for i in ids], float)
        H = C / C.sum(axis=1, keepdims=True)
        K = C.shape[1]
        jmap = {}
        for j in all_j:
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
    rng = np.random.default_rng(SEED + rep * 1049 + (hash((pool_name, s)) % 983))

    # Leak-free outer item-clustered bootstrap: split UNIQUE original items first, keep all copies on one side
    boot_w = rng.multinomial(N, np.full(N, 1.0 / N))
    Qb, Hb = Q, H
    eq_b = np.tensordot(Qb, vals, axes=([-1], [0]))
    eh_b = Hb @ vals
    rps_b = np.array([nrps_item(Qb[j], Hb) for j in range(J)])

    diff_sp, diff_pe = [], []
    for sp in range(SPLITS):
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

def main():
    t0 = time.time()
    data = load_subset96()
    G.update(data)
    tasks = [(pn, s, r) for pn in POOLS for s in sorted(data.keys()) for r in range(B_REPS)]
    with Pool(4) as pool:
        res_list = pool.map(worker, tasks)

    by_ps = defaultdict(list)
    for pn, s, rep, dsp, dpe in res_list:
        by_ps[(pn, s)].append((dsp, dpe))

    summary = {"meta": {"n_val": N_VAL, "b_reps": B_REPS, "splits": SPLITS, "elapsed_s": round(time.time() - t0, 1)}, "pools": {}}
    csv_rows = []
    for pn in POOLS:
        summary["pools"][pn] = {}
        print(f"\n=== POOL: {pn} ({len(POOLS[pn])} judges) ===")
        for s in sorted(data.keys()):
            sp_arr = np.array([x[0] for x in by_ps[(pn, s)]])
            pe_arr = np.array([x[1] for x in by_ps[(pn, s)]])
            cell = {
                "sp_minus_pr": {"mean": float(np.mean(sp_arr)), "lo": float(np.percentile(sp_arr, 2.5)), "hi": float(np.percentile(sp_arr, 97.5))},
                "pe_minus_pr": {"mean": float(np.mean(pe_arr)), "lo": float(np.percentile(pe_arr, 2.5)), "hi": float(np.percentile(pe_arr, 97.5))},
            }
            summary["pools"][pn][s] = cell
            csv_rows.append({"pool": pn, "set": s,
                             "sp_mean": f"{cell['sp_minus_pr']['mean']:.2f}", "sp_lo": f"{cell['sp_minus_pr']['lo']:.2f}", "sp_hi": f"{cell['sp_minus_pr']['hi']:.2f}",
                             "pe_mean": f"{cell['pe_minus_pr']['mean']:.2f}", "pe_lo": f"{cell['pe_minus_pr']['lo']:.2f}", "pe_hi": f"{cell['pe_minus_pr']['hi']:.2f}"})
            print(f"  {s:16s} | Sp-Pr={cell['sp_minus_pr']['mean']:+6.2f} [{cell['sp_minus_pr']['lo']:+6.2f},{cell['sp_minus_pr']['hi']:+6.2f}] | Pe-Pr={cell['pe_minus_pr']['mean']:+6.2f} [{cell['pe_minus_pr']['lo']:+6.2f},{cell['pe_minus_pr']['hi']:+6.2f}]")

    (OUT / "pool_composition_ablation_exp106.json").write_text(json.dumps(summary, indent=2))
    with open(OUT / "pool_composition_ablation_exp106.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

if __name__ == "__main__":
    main()
