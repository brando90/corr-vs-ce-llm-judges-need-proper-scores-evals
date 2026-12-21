#!/usr/bin/env python3
"""Exp 107: Extraction Format Robustness (Native Token Logprobs vs Verbalized JSON vs Mixed-Format Pool).

Uses Exp 46's paired local open-weight judge forecasts (same models, same 150-item subsets per dataset across
ChaosNLI SNLI, MNLI, AlphaNLI, DICES-350, DICES-990) with BOTH native next-token probabilities AND verbalized JSON probabilities.
Tests whether proper-score selection (Brier for nominal ChaosNLI, nRPS for ordinal DICES) beats Spearman and Pearson
across all three extraction regimes:
  1. Native-only pool (6 models, or 4 high-validity models)
  2. Verbalized-only pool (same models, paired valid items)
  3. Mixed-format pool (all 2*J native+verbalized variants competing together — tests if proper scores pick the better format!)

B=500 item-clustered bootstrap replicates x 10 splits, n_val=50 (since each paired set has N~110-150 items).
"""
from __future__ import annotations
import csv, json, math, time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

SEED = 202612107
JUDGES = ["gemma-2-2b", "llama3.2-3b", "qwen2.5-1.5b", "qwen2.5-3b"]
SETS = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990"]
RULE = {s: ("brier" if s.startswith("chaosnli") else "nrps") for s in SETS}
NOMINAL = {"chaosnli_snli", "chaosnli_mnli"}
N_VAL = 50
B_REPS = 500
SPLITS = 10
G = {}

def floor_p(p):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * 1e-6) * p + 1e-6

def item_risk(q, h, rule):
    if rule == "brier":
        return np.sum(q ** 2 - 2.0 * q * h + h, axis=-1)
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

def corr_score(q, h, s, kind):
    fn = spearman_1d if kind == "spearman" else pearson_1d
    if s in NOMINAL:
        # Exp 93 macro one-vs-rest correlation for nominal 3-class NLI
        return float(np.mean([fn(q[:, c], h[:, c]) for c in range(q.shape[-1])]))
    vals = np.arange(q.shape[-1], dtype=float)
    return fn(q @ vals, h @ vals)

def load_paired():
    jdir = REPO / "experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/localjudges"
    subset = json.loads((REPO / "experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/subset_ids.json").read_text())
    labels = json.loads(Path("/workspace/calib_followups/e28prep/labels.json").read_text())

    fc = {}
    for j in JUDGES:
        for fmt in ("native", "verbalized"):
            m = {}
            with open(jdir / f"{j}_{fmt}.jsonl") as f:
                for line in f:
                    r = json.loads(line)
                    if r.get("status") == "valid" and r.get("p") is not None:
                        p = np.asarray(r["p"], float)
                        if np.all(np.isfinite(p)) and p.sum() > 0:
                            m[r["id"]] = p / p.sum()
            fc[(j, fmt)] = m

    data = {}
    for s in SETS:
        # Common paired items valid across ALL 4 judges in BOTH native and verbalized formats
        ids = sorted(i for i in subset[s] if i in labels and all(i in fc[(j, fmt)] for j in JUDGES for fmt in ("native", "verbalized")))
        C = np.array([labels[i]["counts"] for i in ids], float)
        H = C / C.sum(axis=1, keepdims=True)
        Q_nat = np.stack([floor_p([fc[(j, "native")][i] for i in ids]) for j in JUDGES], axis=0)
        Q_ver = np.stack([floor_p([fc[(j, "verbalized")][i] for i in ids]) for j in JUDGES], axis=0)
        Q_mix = np.concatenate([Q_nat, Q_ver], axis=0)
        data[s] = {"native": Q_nat, "verbalized": Q_ver, "mixed": Q_mix, "H": H, "N": len(ids), "K": C.shape[1]}
    return data

def worker(args):
    s, regime, rep = args
    Q = G[s][regime]
    H = G[s]["H"]
    rule = RULE[s]
    J, N, K = Q.shape
    # Paired seed across regimes for the same (dataset, rep) + leak-free outer item-clustered bootstrap
    import hashlib
    s_off = int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) % 10000
    rng = np.random.default_rng(SEED + rep * 1039 + s_off)

    boot_w = rng.multinomial(N, np.full(N, 1.0 / N))
    Qb, Hb = Q, H
    risk_b = np.array([item_risk(Qb[j], Hb, rule) for j in range(J)])

    n_use = min(N_VAL, N // 2)
    diff_sp, diff_pe, reg_pr, reg_sp, reg_pe = [], [], [], [], []
    mix_nat_pr, mix_nat_sp = [], []

    for sp in range(SPLITS):
        perm = rng.permutation(N)
        v_orig, t_orig = perm[:n_use], perm[n_use:]
        vi = np.repeat(v_orig, boot_w[v_orig])
        ti = np.repeat(t_orig, boot_w[t_orig])
        if len(vi) < 3: vi = v_orig
        if len(ti) < 3: ti = t_orig
        assert len(np.intersect1d(vi, ti)) == 0
        br_t = np.mean(Hb[ti], axis=0, keepdims=True)
        bt = float(np.mean(item_risk(np.repeat(br_t, len(ti), axis=0), Hb[ti], rule)))
        test_r = np.mean(risk_b[:, ti], axis=1)
        oracle = float(np.min(test_r))

        j_pr = int(np.argmin(np.mean(risk_b[:, vi], axis=1)))
        j_sp = int(np.argmax([corr_score(Qb[j, vi], Hb[vi], s, "spearman") for j in range(J)]))
        j_pe = int(np.argmax([corr_score(Qb[j, vi], Hb[vi], s, "pearson") for j in range(J)]))

        rp = (test_r[j_pr] - oracle) / bt * 100.0
        rs = (test_r[j_sp] - oracle) / bt * 100.0
        re = (test_r[j_pe] - oracle) / bt * 100.0
        reg_pr.append(rp); reg_sp.append(rs); reg_pe.append(re)
        diff_sp.append(rs - rp); diff_pe.append(re - rp)
        if regime == "mixed":
            mix_nat_pr.append(1.0 if j_pr < len(JUDGES) else 0.0)
            mix_nat_sp.append(1.0 if j_sp < len(JUDGES) else 0.0)

    return s, regime, rep, {
        "diff_sp": float(np.mean(diff_sp)), "diff_pe": float(np.mean(diff_pe)),
        "reg_pr": float(np.mean(reg_pr)), "reg_sp": float(np.mean(reg_sp)), "reg_pe": float(np.mean(reg_pe)),
        "nat_share_pr": float(np.mean(mix_nat_pr)) if mix_nat_pr else float("nan"),
        "nat_share_sp": float(np.mean(mix_nat_sp)) if mix_nat_sp else float("nan"),
    }

def main():
    t0 = time.time()
    data = load_paired()
    G.update(data)
    regimes = ["native", "verbalized", "mixed"]
    tasks = [(s, reg, r) for s in SETS for reg in regimes for r in range(B_REPS)]
    with Pool(4) as pool:
        res_list = pool.map(worker, tasks)

    by_sr = defaultdict(list)
    for s, reg, rep, d in res_list:
        by_sr[(s, reg)].append(d)

    summary = {"meta": {"judges": JUDGES, "n_val": N_VAL, "b_reps": B_REPS, "splits": SPLITS, "elapsed_s": round(time.time() - t0, 1)}, "cells": {}}
    csv_rows = []
    for reg in regimes:
        for s in SETS:
            arr_sp = np.array([x["diff_sp"] for x in by_sr[(s, reg)]])
            arr_pe = np.array([x["diff_pe"] for x in by_sr[(s, reg)]])
            cell = {
                "set": s, "regime": reg, "N": data[s]["N"],
                "sp_minus_pr": {"mean": float(np.mean(arr_sp)), "lo": float(np.percentile(arr_sp, 2.5)), "hi": float(np.percentile(arr_sp, 97.5))},
                "pe_minus_pr": {"mean": float(np.mean(arr_pe)), "lo": float(np.percentile(arr_pe, 2.5)), "hi": float(np.percentile(arr_pe, 97.5))},
                "reg_pr": float(np.mean([x["reg_pr"] for x in by_sr[(s, reg)]])),
                "reg_sp": float(np.mean([x["reg_sp"] for x in by_sr[(s, reg)]])),
                "reg_pe": float(np.mean([x["reg_pe"] for x in by_sr[(s, reg)]])),
            }
            if reg == "mixed":
                cell["nat_share_pr"] = float(np.mean([x["nat_share_pr"] for x in by_sr[(s, reg)]]))
                cell["nat_share_sp"] = float(np.mean([x["nat_share_sp"] for x in by_sr[(s, reg)]]))
            summary["cells"][f"{reg}|{s}"] = cell
            csv_rows.append({
                "regime": reg, "set": s, "N": data[s]["N"],
                "reg_pr": f"{cell['reg_pr']:.2f}", "reg_sp": f"{cell['reg_sp']:.2f}", "reg_pe": f"{cell['reg_pe']:.2f}",
                "sp_minus_pr": f"{cell['sp_minus_pr']['mean']:+.2f} [{cell['sp_minus_pr']['lo']:+.2f},{cell['sp_minus_pr']['hi']:+.2f}]",
                "pe_minus_pr": f"{cell['pe_minus_pr']['mean']:+.2f} [{cell['pe_minus_pr']['lo']:+.2f},{cell['pe_minus_pr']['hi']:+.2f}]",
            })

    (OUT / "format_ablation_exp107.json").write_text(json.dumps(summary, indent=2))
    with open(OUT / "format_ablation_exp107.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    print(f"Exp 107 done in {summary['meta']['elapsed_s']}s. Positive = Proper beats Corr (skill points):")
    for reg in regimes:
        print(f"\n=== REGIME: {reg.upper()} ===")
        for s in SETS:
            c = summary["cells"][f"{reg}|{s}"]
            extra = f" | nat_share(Pr={c['nat_share_pr']:.2f}, Sp={c['nat_share_sp']:.2f})" if reg == "mixed" else ""
            print(f"  {s:18s} (N={c['N']:3d}) | Sp-Pr={c['sp_minus_pr']['mean']:+6.2f} [{c['sp_minus_pr']['lo']:+6.2f},{c['sp_minus_pr']['hi']:+6.2f}] | Pe-Pr={c['pe_minus_pr']['mean']:+6.2f} [{c['pe_minus_pr']['lo']:+6.2f},{c['pe_minus_pr']['hi']:+6.2f}]{extra}")

if __name__ == "__main__":
    main()
