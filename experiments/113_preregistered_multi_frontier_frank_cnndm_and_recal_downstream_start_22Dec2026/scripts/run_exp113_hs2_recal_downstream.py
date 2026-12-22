#!/usr/bin/env python3
"""Exp 113B (POST HOC COMPANION AUDIT): Calibration-controlled ordinal logit-shift recalibration
and downstream decision regret on frozen Exp 112 (Frontier-5) and Exp 112b (Frontier-6) HelpSteer2.

Explicitly POST HOC — reads frozen Exp 112/112b forecasts read-only without modifying them.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

REPO = Path(__file__).resolve().parents[3]
EXP112_DIR = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026"
EXP113_DIR = Path(__file__).resolve().parents[1]
PROB_FLOOR = 1e-6
TIE_TOL = 1e-12
VALUES = np.arange(5, dtype=np.float64)
SEED = 202612114

_G: dict = {}


def floor_renorm(p: np.ndarray, floor: float = PROB_FLOOR) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=np.float64), floor, None)
    return p / p.sum(axis=-1, keepdims=True)


def expected_rps_from_counts(p: np.ndarray, counts: np.ndarray) -> np.ndarray:
    q = counts / counts.sum(axis=-1, keepdims=True)
    Fp = np.cumsum(p, axis=-1)[..., :-1]
    Fq = np.cumsum(q, axis=-1)[..., :-1]
    return (Fp * Fp - 2.0 * Fp * Fq + Fq).mean(axis=-1)


def single_vote_rps(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    Fp = np.cumsum(p, axis=-1)[..., :-1]
    ind = (y[..., None] <= np.arange(4)).astype(np.float64)
    return np.mean((Fp - ind) ** 2, axis=-1)


def fit_ordinal_logit_shift(P_val: np.ndarray, y_val: np.ndarray, bound: float = 5.0, iters: int = 40) -> np.ndarray:
    """1-parameter exponential tilting q_{j,k} proportional to p_{j,k} * exp(delta_j * k)
    matching validation expected grade to mean(y_val) by bisection (strictly monotone in delta_j).
    P_val: (J, n, 5), y_val: (n,) in 0..4. Returns delta (J,).
    """
    logp = np.log(floor_renorm(P_val))
    target = float(np.mean(y_val))
    J = P_val.shape[0]
    lo = np.full(J, -bound, dtype=np.float64)
    hi = np.full(J, bound, dtype=np.float64)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        logits = logp + mid[:, None, None] * VALUES[None, None, :]
        logits = logits - logits.max(axis=-1, keepdims=True)
        w = np.exp(logits)
        q = w / w.sum(axis=-1, keepdims=True)
        mean_q = (q @ VALUES).mean(axis=1)
        hi = np.where(mean_q > target, mid, hi)
        lo = np.where(mean_q > target, lo, mid)
    return 0.5 * (lo + hi)


def apply_ordinal_logit_shift(P: np.ndarray, delta: np.ndarray) -> np.ndarray:
    logp = np.log(floor_renorm(P))
    logits = logp + delta[:, None, None] * VALUES[None, None, :]
    logits = logits - logits.max(axis=-1, keepdims=True)
    w = np.exp(logits)
    return floor_renorm(w / w.sum(axis=-1, keepdims=True))


def _vec_pearson(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    yc = y - y.mean()
    yn = np.linalg.norm(yc)
    if yn <= 1e-15:
        return np.full(X.shape[0], -np.inf)
    Xc = X - X.mean(axis=1, keepdims=True)
    xn = np.linalg.norm(Xc, axis=1)
    out = np.full(X.shape[0], -np.inf)
    ok = xn > 1e-15
    out[ok] = (Xc[ok] @ yc) / (xn[ok] * yn)
    return out


def _vec_spearman(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    return _vec_pearson(np.apply_along_axis(rankdata, 1, X), rankdata(y))


def _pick_min(v: np.ndarray, rng: np.random.Generator) -> int:
    m = np.nanmin(v)
    c = np.flatnonzero(np.abs(v - m) <= TIE_TOL)
    return int(c[0]) if len(c) == 1 else int(rng.choice(c))


def _pick_max(v: np.ndarray, rng: np.random.Generator) -> int:
    m = np.nanmax(v)
    c = np.flatnonzero(np.abs(v - m) <= TIE_TOL)
    return int(c[0]) if len(c) == 1 else int(rng.choice(c))


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = [0.0] * m
    run = 0.0
    for k, idx in enumerate(order):
        run = max(run, min(1.0, (m - k) * float(pvals[idx])))
        adj[idx] = run
    return adj


def summarize(d: np.ndarray) -> dict[str, float]:
    B = len(d)
    p_up = float(((d <= 0.0).sum() + 1) / (B + 1))
    p_dn = float(((d >= 0.0).sum() + 1) / (B + 1))
    return {
        "mean": float(d.mean()),
        "lo": float(np.percentile(d, 2.5)),
        "hi": float(np.percentile(d, 97.5)),
        "p_two_sided": min(1.0, 2.0 * min(p_up, p_dn)),
        "win_rate": float((d > 0.0).mean()),
    }


def eval_hs2_downstream(P_tst: np.ndarray, counts_tst: np.ndarray, prompts_tst: np.ndarray) -> dict[str, np.ndarray]:
    J = P_tst.shape[0]
    q = counts_tst / counts_tst.sum(axis=1, keepdims=True)
    hm = q @ VALUES
    jm = P_tst @ VALUES
    mean_mae = np.abs(jm.mean(axis=1) - hm.mean())
    p_ge3 = P_tst[:, :, 3:].sum(axis=-1)
    q_ge3 = q[:, 3:].sum(axis=-1)
    pass_mae = np.abs(p_ge3.mean(axis=1) - q_ge3.mean())

    hits = np.zeros(J, dtype=np.float64)
    n_pairs = 0
    for pid in np.unique(prompts_tst):
        idx = np.flatnonzero(prompts_tst == pid)
        if len(idx) < 2:
            continue
        hq = hm[idx]
        hmax = hq.max()
        if np.allclose(hq, hmax):
            continue
        n_pairs += 1
        for j in range(J):
            jv = jm[j, idx]
            jmax = jv.max()
            best = np.flatnonzero(np.abs(jv - jmax) <= TIE_TOL)
            hits[j] += np.mean(np.abs(hq[best] - hmax) <= TIE_TOL)
    return {"pair_acc": hits / max(n_pairs, 1), "mean_mae": mean_mae, "pass_ge3_mae": pass_mae}


def _init(P, counts, groups, splits, seed):
    _G["P"], _G["counts"], _G["groups"], _G["splits"], _G["seed"] = P, counts, groups, splits, seed
    _G["q"] = counts / counts.sum(axis=1, keepdims=True)
    _G["jm"] = P @ VALUES
    ug = np.unique(groups)
    _G["ug"] = ug
    _G["gi"] = {g: np.flatnonzero(groups == g) for g in ug}


def _rep(rep: int) -> np.ndarray:
    P, counts, q, jm, ug, gi = _G["P"], _G["counts"], _G["q"], _G["jm"], _G["ug"], _G["gi"]
    J = P.shape[0]
    rng = np.random.default_rng(np.random.SeedSequence([_G["seed"], rep]))
    draw = ug[rng.integers(0, len(ug), len(ug))]
    mult: dict = {}
    for g in draw:
        mult[g] = mult.get(g, 0) + 1
    uniq = np.array(sorted(mult.keys()))

    rows = []
    for _ in range(_G["splits"]):
        perm = rng.permutation(uniq)
        half = len(perm) // 2
        val_idx = np.concatenate([np.repeat(gi[g], mult[g]) for g in perm[:half]])
        tst_idx = np.concatenate([np.repeat(gi[g], mult[g]) for g in perm[half:]])
        tst_g = np.concatenate([np.repeat(np.full(len(gi[g]), g), mult[g]) for g in perm[half:]])

        q_tst = q[tst_idx]
        base_p = np.repeat(q_tst.mean(axis=0, keepdims=True), len(tst_idx), axis=0)
        base_rps = float(expected_rps_from_counts(base_p, counts[tst_idx]).mean())
        if base_rps <= 1e-12:
            continue

        # Draw single vote per val item and subsample n=100
        sub = rng.permutation(len(val_idx))[: min(100, len(val_idx))]
        vi = val_idx[sub]
        cdf = np.cumsum(q[vi], axis=1)
        u = rng.random(len(vi))[:, None]
        yv = np.argmax(u <= cdf, axis=1)

        # As-is picks
        v_rps = single_vote_rps(P[:, vi, :], yv[None, :]).mean(axis=1)
        v_sp = _vec_spearman(jm[:, vi], yv.astype(np.float64))
        v_pe = _vec_pearson(jm[:, vi], yv.astype(np.float64))
        jr, js, jp = _pick_min(v_rps, rng), _pick_max(v_sp, rng), _pick_max(v_pe, rng)

        # Ordinal logit-shift recalibration
        delta = fit_ordinal_logit_shift(P[:, vi, :], yv)
        Pv_rc = apply_ordinal_logit_shift(P[:, vi, :], delta)
        Pt_rc = apply_ordinal_logit_shift(P[:, tst_idx, :], delta)
        v_rps_rc = single_vote_rps(Pv_rc, yv[None, :]).mean(axis=1)
        v_sp_rc = _vec_spearman(Pv_rc @ VALUES, yv.astype(np.float64))
        v_pe_rc = _vec_pearson(Pv_rc @ VALUES, yv.astype(np.float64))
        jr_rc, js_rc, jp_rc = _pick_min(v_rps_rc, rng), _pick_max(v_sp_rc, rng), _pick_max(v_pe_rc, rng)
        t_rps_rc = np.array([expected_rps_from_counts(Pt_rc[j], counts[tst_idx]).mean() for j in range(J)])

        # Downstream on as-is picks
        ds = eval_hs2_downstream(P[:, tst_idx, :], counts[tst_idx], tst_g)
        rows.append([
            100.0 * (t_rps_rc[js_rc] - t_rps_rc[jr_rc]) / base_rps,
            100.0 * (t_rps_rc[jp_rc] - t_rps_rc[jr_rc]) / base_rps,
            float(ds["pair_acc"][jr] - ds["pair_acc"][js]),
            float(ds["pair_acc"][jr] - ds["pair_acc"][jp]),
            float(ds["mean_mae"][js] - ds["mean_mae"][jr]),
            float(ds["mean_mae"][jp] - ds["mean_mae"][jr]),
            float(ds["pass_ge3_mae"][js] - ds["pass_ge3_mae"][jr]),
            float(ds["pass_ge3_mae"][jp] - ds["pass_ge3_mae"][jr]),
        ])
    return np.mean(rows, axis=0)


def load_hs2_pool(manifest: dict, forecast_paths: dict[str, Path], judges: list[str]) -> np.ndarray:
    tids = [t["task_id"] for t in manifest["tasks"]]
    mats = []
    for j in judges:
        got = {}
        for line in forecast_paths[j].read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                got[str(r["task_id"])] = r["p"]
        arr = np.array([got.get(tid, [0.2] * 5) for tid in tids], dtype=np.float64)
        mats.append(floor_renorm(arr))
    return np.stack(mats, axis=0)


def run_pool(name: str, P: np.ndarray, counts: np.ndarray, groups: np.ndarray, reps: int, splits: int, seed: int, workers: int) -> dict:
    with mp.Pool(workers, initializer=_init, initargs=(P, counts, groups, splits, seed)) as pool:
        arr = np.stack(pool.map(_rep, range(reps)), axis=0)
    names = [
        ("recal_nrps_sp", 0, 1),
        ("pairwise_choice_acc", 2, 3),
        ("mean_grade_mae", 4, 5),
        ("pass_rate_ge3_mae", 6, 7),
    ]
    out = {"pool": name, "n_judges": int(P.shape[0])}
    for key, i_sp, i_pe in names:
        sp = summarize(arr[:, i_sp])
        pe = summarize(arr[:, i_pe])
        ph = holm([sp["p_two_sided"], pe["p_two_sided"]])
        sp["p_holm"], pe["p_holm"] = ph[0], ph[1]
        out[key] = {"vs_spearman": sp, "vs_pearson": pe}
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--splits", type=int, default=50)
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--out", default=str(EXP113_DIR / "results/exp113b_hs2_recal_downstream.json"))
    args = ap.parse_args()

    manifest = json.loads((EXP112_DIR / "manifest/exp112_sample_manifest.json").read_text(encoding="utf-8"))
    counts = np.asarray([t["counts"] for t in manifest["tasks"]], dtype=np.float64)
    groups = np.asarray([t["group_id"] for t in manifest["tasks"]])

    f5 = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-sonnet-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    f6 = f5 + ["anthropic__claude-opus-5-5"]

    f5_paths = {j: EXP112_DIR / "forecasts" / f"{j}.jsonl" for j in f5}
    f6_paths = dict(f5_paths)
    f6_paths["anthropic__claude-opus-5-5"] = EXP112_DIR / "exp112b_frontier6_sensitivity/anthropic__claude-opus-5-5_complete.jsonl"

    P5 = load_hs2_pool(manifest, f5_paths, f5)
    P6 = load_hs2_pool(manifest, f6_paths, f6)

    res = {
        "schema_version": "exp113b-posthoc-hs2-v1",
        "status": "POST_HOC_COMPANION_AUDIT",
        "dataset": "nvidia/HelpSteer2 (frozen Exp 112/112b forecasts, untouched)",
        "frontier5": run_pool("Frontier-5", P5, counts, groups, args.reps, args.splits, SEED, args.workers),
        "frontier6": run_pool("Frontier-6", P6, counts, groups, args.reps, args.splits, SEED + 1, args.workers),
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
