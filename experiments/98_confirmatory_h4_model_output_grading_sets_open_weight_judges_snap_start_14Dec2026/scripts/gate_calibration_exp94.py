#!/usr/bin/env python3
"""Operating characteristics of the Exp 98 pilot dominance gate on Exp 94's frozen forecasts (existing data, no model calls).

Exp 94 used the same seven-judge pool on four other rating sets. Here the gate (PROTOCOL section 6: 2,000 group-bootstrap draws,
seed 20261298, 90% joint-best threshold) is applied (a) to each full Exp 94 set and (b) to random pilot-sized subsamples of tasks
(each task is its own group in Exp 94). This shows how often the gate would have stopped a run on data where the Exp 94 selectors
rarely agreed with the RPS-best judge. It is a calibration of the gate, not a test of H4 on the Exp 98 sets.
Usage: gate_calibration_exp94.py EXP94_DIR OUT_JSON [--subsamples 20] [--size 250] [--workers 4]
"""
import argparse, gzip, json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp98_lib as L

JUDGES = ["meta-llama/Llama-3.1-8B-Instruct", "google/gemma-3-12b-it", "Qwen/Qwen2.5-7B-Instruct", "Qwen/Qwen2.5-1.5B-Instruct",
          "microsoft/Phi-3.5-mini-instruct", "mistralai/Mistral-7B-Instruct-v0.3", "google/gemma-3-27b-it"]
SETS94 = ["humicroedit", "sbic_offensive", "dynasent_r1", "dynasent_r2"]
D = {}


def load(d94):
    items = [json.loads(l) for l in gzip.open(d94 / "data_frozen/items.jsonl.gz", "rt") if l.strip()]
    fc = {}
    for j in JUDGES:
        f = d94 / "data_frozen/forecasts" / (j.replace("/", "__") + ".jsonl.gz")
        fc[j] = {r["id"]: r for r in (json.loads(l) for l in gzip.open(f, "rt") if l.strip())}
    for s in SETS94:
        ids = [it for it in items if it["set"] == s]
        C = np.array([it["counts"] for it in ids], float)
        Ps = []
        for j in JUDGES:
            p = np.array([fc[j][it["id"]]["p_raw"] for it in ids], float)
            if s.startswith("dynasent"):
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            Ps.append(L.floor_probs(p))
        D[s] = (np.stack(Ps, 1), C)


def job(a):
    s, size, rep = a
    P, C = D[s]
    N = len(C)
    if size is None:
        idx = np.arange(N)
    else:
        idx = np.sort(np.random.default_rng([20261298, rep, SETS94.index(s)]).choice(N, size=size, replace=False))
    r = L.dominance_gate(P[idx], C[idx], idx)
    return s, size, rep, r


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("exp94"); ap.add_argument("out")
    ap.add_argument("--subsamples", type=int, default=20); ap.add_argument("--size", type=int, default=250); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    load(Path(a.exp94))
    jobs = [(s, None, 0) for s in SETS94] + [(s, a.size, r) for s in SETS94 for r in range(a.subsamples)]
    with Pool(a.workers) as pool:
        res = pool.map(job, jobs, chunksize=1)
    out = {"full_sets": {}, "subsamples": {}, "judges": JUDGES, "subsample_size": a.size, "n_subsamples": a.subsamples}
    for s, size, rep, r in res:
        if size is None:
            out["full_sets"][s] = dict(n_tasks=len(D[s][1]), status=r["status"], top_judge=JUDGES[r["top_judge_index"]], top_joint_share=r["top_joint_share"],
                                       best_share_rps=max(r["best_share"]["rps"]), best_share_spearman=max(r["best_share"]["spearman"]), best_share_pearson=max(r["best_share"]["pearson"]))
        else:
            out["subsamples"].setdefault(s, []).append(dict(rep=rep, status=r["status"], top_judge=JUDGES[r["top_judge_index"]], top_joint_share=r["top_joint_share"]))
    out["summary"] = {s: dict(dominated=sum(x["status"] == "DOMINATED" for x in v), of=len(v), median_top_joint_share=float(np.median([x["top_joint_share"] for x in v])),
                              max_top_joint_share=float(max(x["top_joint_share"] for x in v))) for s, v in out["subsamples"].items()}
    Path(a.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(full=out["full_sets"], summary=out["summary"]), indent=1))
