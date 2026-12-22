#!/usr/bin/env python3
"""Exp 113A preregistered scorer: multi-company frontier judge selection on unseen FRANK CNN/DM.

Evaluates usable (>=95% valid) frontier judges on T=198 unseen FRANK CNN/DM analysis articles
(N=594 summaries, 3 systems/article, K=2: 0=not factual, 1=factual) using B=1,000 outer
article-cluster bootstrap replicates x 50 random article-disjoint splits (seed=202612113).
Computes:
  - Primary 2-test Holm family (n=100): as-is nRPS (= Brier) vs {Spearman, Pearson}
  - Pre-specified secondary H113-recal (2-test Holm): 1-parameter logit-intercept shift fitted on n=100 drawn votes
  - Pre-specified secondary leak-free val_skill > 0 (2-test Holm)
  - Budget sweep n in {25, 50, 100, 200}, CE (nats), TVD (x100)
  - Downstream decision regret: top1_article_acc (non-tied articles), pass_rate_mae, mean_fact_mae, aurc
  - Label sensitivities: ignore-GramE and unanimous
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import numpy as np
from scipy.stats import kendalltau, pearsonr, rankdata, spearmanr

EXP113_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = Path("/tmp/frank_raw_audit")
PROB_FLOOR = 1e-6
TIE_TOL = 1e-12
LOGIT_BOUND = 10.0
VALUES = np.array([0.0, 1.0], dtype=np.float64)
PRIMARY_SEED = 202612113
USABILITY_MIN_FRAC = 0.95
MARGIN_POINTS = 1.0

_G: dict = {}


def floor_renorm(p: np.ndarray, floor: float = PROB_FLOOR) -> np.ndarray:
    p = np.asarray(p, dtype=np.float64)
    p = np.clip(p, floor, None)
    return p / p.sum(axis=-1, keepdims=True)


def expected_rps_from_counts(p: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """For K=2, normalized RPS == Brier score on p_factual = p[..., 1]."""
    q = counts / counts.sum(axis=-1, keepdims=True)
    f = p[..., 0]
    g = q[..., 0]
    return f * f - 2.0 * f * g + g


def single_vote_rps(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    """For K=2, single-rating nRPS == (p_factual - y)^2."""
    return (p[..., 1] - y.astype(np.float64)) ** 2


def expected_ce_from_counts(p: np.ndarray, counts: np.ndarray) -> np.ndarray:
    q = counts / counts.sum(axis=-1, keepdims=True)
    pf = floor_renorm(p)
    return -np.sum(q * np.log(pf), axis=-1)


def tvd_from_counts(p: np.ndarray, counts: np.ndarray) -> np.ndarray:
    q = counts / counts.sum(axis=-1, keepdims=True)
    return 0.5 * np.sum(np.abs(p - q), axis=-1)


def fit_logit_shift(p_fact: np.ndarray, y: np.ndarray, iters: int = 50) -> np.ndarray:
    """1-parameter MLE logit-intercept shift per judge j on binary validation votes y (n,).
    p_fact has shape (J, n) in (0, 1). Returns delta (J,) in [-LOGIT_BOUND, LOGIT_BOUND].
    """
    z = np.log(p_fact) - np.log1p(-p_fact)
    lo = np.full(z.shape[0], -LOGIT_BOUND, dtype=np.float64)
    hi = np.full(z.shape[0], LOGIT_BOUND, dtype=np.float64)
    yv = np.asarray(y, dtype=np.float64)[None, :]
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        g = (1.0 / (1.0 + np.exp(-(z + mid[:, None]))) - yv).sum(axis=1)
        hi = np.where(g > 0, mid, hi)
        lo = np.where(g > 0, lo, mid)
    return 0.5 * (lo + hi)


def apply_logit_shift(P: np.ndarray, delta: np.ndarray) -> np.ndarray:
    """P: (J, N, 2), delta: (J,) -> shifted (J, N, 2) floored & renormalized."""
    p1 = np.clip(P[..., 1], PROB_FLOOR, 1.0 - PROB_FLOOR)
    z = np.log(p1) - np.log1p(-p1) + delta[:, None]
    q1 = 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))
    return floor_renorm(np.stack([1.0 - q1, q1], axis=-1))


def annotator_summary_votes(sent_anns: list[dict], ignore_grame: bool = False) -> list[int]:
    ok_tags = {"NoE", "GramE"} if ignore_grame else {"NoE"}
    keys = sorted({ak for sa in sent_anns if isinstance(sa, dict) for ak in sa.keys()})
    n_no, n_yes = 0, 0
    for ak in keys:
        has_err = False
        seen = False
        for sa in sent_anns:
            if not isinstance(sa, dict) or ak not in sa:
                continue
            seen = True
            labs = sa[ak] if isinstance(sa[ak], list) else [sa[ak]]
            if any(str(lab) not in ok_tags for lab in labs):
                has_err = True
        if seen:
            if has_err:
                n_no += 1
            else:
                n_yes += 1
    return [n_no, n_yes]


def load_human_counts(manifest: dict, ignore_grame: bool = False) -> np.ndarray:
    ann = json.loads((RAW_DIR / "human_annotations_sentence.json").read_text(encoding="utf-8"))
    by_tid: dict[str, list[dict]] = {}
    for r in ann:
        h = str(r.get("hash", ""))
        if len(h) != 40:
            continue
        sys_name = str(r.get("model_name", ""))
        summ = str(r.get("summary", ""))
        tid = "frk/" + hashlib.sha256(f"{h}|{sys_name}|{summ}".encode("utf-8")).hexdigest()[:16]
        by_tid[tid] = r["summary_sentences_annotations"]
    counts = []
    for t in manifest["tasks"]:
        sa = by_tid[t["task_id"]]
        counts.append(annotator_summary_votes(sa, ignore_grame=ignore_grame))
    return np.asarray(counts, dtype=np.float64)


def load_forecasts(manifest: dict, forecast_dir: Path, judge_names: list[str]) -> tuple[list[str], np.ndarray, dict]:
    task_ids = [t["task_id"] for t in manifest["tasks"]]
    N = len(task_ids)
    usability: dict[str, dict] = {}
    usable_names: list[str] = []
    mats: list[np.ndarray] = []

    for j in judge_names:
        fp = forecast_dir / f"{j}.jsonl"
        got: dict[str, list[float]] = {}
        if fp.exists():
            for line in fp.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                tid = str(r["task_id"])
                p = r["p"]
                if len(p) == 2 and all(math.isfinite(x) and x >= 0 for x in p) and sum(p) > 0:
                    s = sum(p)
                    got[tid] = [float(x) / s for x in p]
        valid = sum(1 for tid in task_ids if tid in got)
        frac = valid / N
        ok = frac >= USABILITY_MIN_FRAC
        usability[j] = {"valid": valid, "total": N, "frac": round(frac, 4), "usable": ok}
        if ok:
            usable_names.append(j)
            arr = np.zeros((N, 2), dtype=np.float64)
            for i, tid in enumerate(task_ids):
                arr[i] = got[tid] if tid in got else [0.5, 0.5]
            mats.append(floor_renorm(arr))

    assert len(usable_names) >= 4, f"Fewer than 4 usable judges: {usability}"
    companies = {j.split("__")[0] for j in usable_names}
    assert len(companies) >= 2, f"Fewer than 2 companies usable: {usable_names}"
    return usable_names, np.stack(mats, axis=0), usability


def _vec_pearson(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    yc = y - y.mean()
    yn = np.linalg.norm(yc)
    if yn <= 1e-15:
        return np.full(X.shape[0], -np.inf, dtype=np.float64)
    Xc = X - X.mean(axis=1, keepdims=True)
    xn = np.linalg.norm(Xc, axis=1)
    out = np.full(X.shape[0], -np.inf, dtype=np.float64)
    ok = xn > 1e-15
    out[ok] = (Xc[ok] @ yc) / (xn[ok] * yn)
    return out


def _vec_spearman(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    yr = rankdata(y)
    Xr = np.apply_along_axis(rankdata, 1, X)
    return _vec_pearson(Xr, yr)


def _pick_min(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.nanmin(vals)
    c = np.flatnonzero(np.abs(vals - m) <= TIE_TOL)
    return int(c[0]) if len(c) == 1 else int(rng.choice(c))


def _pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.nanmax(vals)
    c = np.flatnonzero(np.abs(vals - m) <= TIE_TOL)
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


def summarize_diffs(diffs: np.ndarray) -> dict[str, float]:
    d = np.asarray(diffs, dtype=np.float64)
    B = len(d)
    p_up = float(((d <= 0.0).sum() + 1) / (B + 1))
    p_dn = float(((d >= 0.0).sum() + 1) / (B + 1))
    p2 = min(1.0, 2.0 * min(p_up, p_dn))
    return {
        "mean": float(d.mean()),
        "lo": float(np.percentile(d, 2.5)),
        "hi": float(np.percentile(d, 97.5)),
        "p_two_sided": p2,
        "win_rate": float((d > 0.0).mean()),
    }


def compute_downstream_per_judge(P: np.ndarray, counts: np.ndarray, art_ids: np.ndarray) -> dict[str, np.ndarray]:
    """Precompute per-item/article downstream error metrics for each judge j (J,).
    - top1_article_acc: accuracy selecting highest-factuality summary among 3 per article (non-tied articles)
    - aurc: selective abstention AURC by confidence |p1 - 0.5| against binary majority human label
    """
    J, N, _ = P.shape
    q1 = counts[:, 1] / counts.sum(axis=1)
    p1 = P[:, :, 1]
    # Per-item absolute error for mean_fact and pass_rate (>=0.5) are computed per test split directly.
    return {"q1": q1, "p1": p1}


def eval_downstream_split(p1_sub: np.ndarray, q1_sub: np.ndarray, art_sub: np.ndarray, mult_map: dict | None = None) -> dict[str, np.ndarray]:
    """Compute downstream decision metrics on a held-out test set for all J judges simultaneously.
    Returns dict of arrays of shape (J,):
      top1_acc (higher better, weighted by article bootstrap multiplicity),
      pass_mae (lower better), mean_mae (lower better), aurc (lower better).
    """
    J, N = p1_sub.shape
    mean_mae = np.abs(p1_sub.mean(axis=1) - q1_sub.mean())
    pass_mae = np.abs((p1_sub >= 0.5).mean(axis=1) - (q1_sub >= 0.5).mean())
    uniq_arts = np.unique(art_sub)
    top1_hits = np.zeros(J, dtype=np.float64)
    total_w = 0.0
    for a in uniq_arts:
        idx = np.flatnonzero(art_sub == a)
        if len(idx) < 2:
            continue
        hq = q1_sub[idx]
        hmax = hq.max()
        if np.allclose(hq, hmax):
            continue
        w = float(mult_map[a]) if mult_map is not None and a in mult_map else 1.0
        total_w += w
        for j in range(J):
            jp = p1_sub[j, idx]
            jmax = jp.max()
            best = np.flatnonzero(np.abs(jp - jmax) <= TIE_TOL)
            top1_hits[j] += w * float(np.mean(np.abs(hq[best] - hmax) <= TIE_TOL))
    top1_acc = top1_hits / max(total_w, 1.0)
    # 4. Selective-abstention AURC (predict factual iff p1 >= 0.5; risk = |pred - q1|)
    aurc = np.zeros(J, dtype=np.float64)
    for j in range(J):
        conf = np.abs(p1_sub[j] - 0.5)
        order = np.argsort(-conf)
        err = np.abs((p1_sub[j, order] >= 0.5).astype(np.float64) - q1_sub[order])
        cum_risk = np.cumsum(err) / np.arange(1, N + 1, dtype=np.float64)
        aurc[j] = float(cum_risk.mean())
    return {"top1_acc": top1_acc, "pass_mae": pass_mae, "mean_mae": mean_mae, "aurc": aurc}


def compute_judge_panel(judge_names: list[str], P: np.ndarray, counts: np.ndarray) -> dict:
    q = counts / counts.sum(axis=1, keepdims=True)
    hm = q[:, 1]
    p_base = np.repeat(q.mean(axis=0, keepdims=True), len(counts), axis=0)
    p_unif = np.full_like(p_base, 0.5)
    base_rps = float(expected_rps_from_counts(p_base, counts).mean())
    unif_rps = float(expected_rps_from_counts(p_unif, counts).mean())
    panel = {}
    for j, name in enumerate(judge_names):
        pj = floor_renorm(P[j])
        nrps = float(expected_rps_from_counts(pj, counts).mean())
        ce = float(expected_ce_from_counts(pj, counts).mean())
        tvd = float(tvd_from_counts(pj, counts).mean())
        jm = pj[:, 1]
        panel[name] = {
            "nrps": nrps,
            "nrps_skill_sp": 100.0 * (1.0 - nrps / base_rps),
            "ce": ce,
            "tvd": tvd,
            "spearman": float(spearmanr(jm, hm).statistic),
            "pearson": float(pearsonr(jm, hm).statistic),
            "kendall_tau_b": float(kendalltau(jm, hm).statistic),
            "mae": float(np.mean(np.abs(jm - hm))),
            "mean_bias": float(np.mean(jm - hm)),
            "judge_mean": float(jm.mean()),
            "human_mean": float(hm.mean()),
        }
    panel["__in_sample_base_rate__"] = {
        "nrps": base_rps,
        "nrps_skill_sp": 0.0,
        "ce": float(expected_ce_from_counts(p_base, counts).mean()),
        "tvd": float(tvd_from_counts(p_base, counts).mean()),
    }
    panel["__uniform__"] = {
        "nrps": unif_rps,
        "nrps_skill_sp": 100.0 * (1.0 - unif_rps / base_rps),
        "ce": float(expected_ce_from_counts(p_unif, counts).mean()),
        "tvd": float(tvd_from_counts(p_unif, counts).mean()),
    }
    return panel


def dominance_gate(P: np.ndarray, counts: np.ndarray, groups: np.ndarray, draws: int = 2000, seed: int = 202612113) -> dict:
    J, N, _ = P.shape
    q = counts / counts.sum(axis=1, keepdims=True)
    hm = q[:, 1]
    xm = P[:, :, 1]
    risk = np.stack([expected_rps_from_counts(P[j], counts) for j in range(J)], axis=0)
    ug = np.unique(groups)
    gi = {g: np.flatnonzero(groups == g) for g in ug}
    rng = np.random.default_rng(seed)
    joint = np.zeros(J, dtype=np.float64)
    for _ in range(draws):
        pick = ug[rng.integers(0, len(ug), len(ug))]
        idx = np.concatenate([gi[g] for g in pick])
        br = _pick_min(risk[:, idx].mean(axis=1), rng)
        bs = _pick_max(_vec_spearman(xm[:, idx], hm[idx]), rng)
        bp = _pick_max(_vec_pearson(xm[:, idx], hm[idx]), rng)
        if br == bs == bp:
            joint[br] += 1
    share = joint / draws
    top = int(np.argmax(share))
    return {"top_judge_index": top, "top_joint_share": float(share[top]), "joint_share": share.tolist()}


def _init_worker(P, counts, groups, budgets, splits, seed, run_recal_downstream):
    _G["P"] = P
    _G["counts"] = counts
    _G["groups"] = groups
    _G["budgets"] = budgets
    _G["splits"] = splits
    _G["seed"] = seed
    _G["run_recal_downstream"] = run_recal_downstream
    J, N, _ = P.shape
    _G["rps_item"] = np.stack([expected_rps_from_counts(P[j], counts) for j in range(J)], axis=0)
    _G["ce_item"] = np.stack([expected_ce_from_counts(P[j], counts) for j in range(J)], axis=0)
    _G["tvd_item"] = np.stack([tvd_from_counts(P[j], counts) for j in range(J)], axis=0)
    _G["p1"] = P[:, :, 1]
    _G["q1"] = counts[:, 1] / counts.sum(axis=1)
    ug = np.unique(groups)
    _G["ug"] = ug
    _G["gi"] = {g: np.flatnonzero(groups == g) for g in ug}


def _rep_worker(rep: int) -> dict:
    P = _G["P"]
    counts = _G["counts"]
    ug = _G["ug"]
    gi = _G["gi"]
    rps_item = _G["rps_item"]
    ce_item = _G["ce_item"]
    tvd_item = _G["tvd_item"]
    p1 = _G["p1"]
    q1 = _G["q1"]
    budgets = _G["budgets"]
    splits = _G["splits"]
    J = P.shape[0]

    rng = np.random.default_rng(np.random.SeedSequence([_G["seed"], rep]))
    draw = ug[rng.integers(0, len(ug), len(ug))]
    mult: dict = {}
    for g in draw:
        mult[g] = mult.get(g, 0) + 1
    uniq = np.array(sorted(mult.keys()))

    out: dict = {b: {"as_is": [], "val_pos": [], "recal": [], "ce": [], "tvd": [], "ds": [], "fb": 0} for b in budgets}

    for _ in range(splits):
        perm = rng.permutation(uniq)
        half = len(perm) // 2
        val_g = perm[:half]
        tst_g = perm[half:]

        val_uniq = np.concatenate([gi[g] for g in val_g])
        tst_idx = np.concatenate([np.repeat(gi[g], mult[g]) for g in tst_g])
        tst_arts = np.concatenate([np.repeat(np.full(len(gi[g]), g), mult[g]) for g in tst_g])

        # Test human base rate for skill-point denominator
        q_tst = counts[tst_idx] / counts[tst_idx].sum(axis=1, keepdims=True)
        base_p = np.repeat(q_tst.mean(axis=0, keepdims=True), len(tst_idx), axis=0)
        base_rps = float(expected_rps_from_counts(base_p, counts[tst_idx]).mean())
        if base_rps <= 1e-12:
            continue

        tst_rps = rps_item[:, tst_idx].mean(axis=1)
        tst_ce = ce_item[:, tst_idx].mean(axis=1)
        tst_tvd = tvd_item[:, tst_idx].mean(axis=1)

        # Draw 1 random human vote per distinct validation summary (no duplicate validation items)
        y_all = (rng.random(len(val_uniq)) < q1[val_uniq]).astype(np.int64)
        v_perm = rng.permutation(len(val_uniq))

        ds_tst = eval_downstream_split(p1[:, tst_idx], q1[tst_idx], tst_arts, mult_map=mult) if _G["run_recal_downstream"] else None

        for b in budgets:
            nb = min(b, len(v_perm))
            sub = v_perm[:nb]
            vi = val_uniq[sub]
            yv = y_all[sub]

            v_rps = single_vote_rps(P[:, vi, :], yv[None, :]).mean(axis=1)
            v_sp = _vec_spearman(p1[:, vi], yv.astype(np.float64))
            v_pe = _vec_pearson(p1[:, vi], yv.astype(np.float64))

            jr = _pick_min(v_rps, rng)
            js = _pick_max(v_sp, rng)
            jp = _pick_max(v_pe, rng)

            out[b]["as_is"].append((100.0 * (tst_rps[js] - tst_rps[jr]) / base_rps, 100.0 * (tst_rps[jp] - tst_rps[jr]) / base_rps))
            out[b]["ce"].append((float(tst_ce[js] - tst_ce[jr]), float(tst_ce[jp] - tst_ce[jr])))
            out[b]["tvd"].append((100.0 * float(tst_tvd[js] - tst_tvd[jr]), 100.0 * float(tst_tvd[jp] - tst_tvd[jr])))

            # Leak-free val_skill > 0 filter (falls back to full usable pool if < 2 judges pass, matching Exp 112)
            p_vbase = float(yv.mean())
            v_base_rps = p_vbase * (1.0 - p_vbase)
            good = np.flatnonzero(v_rps < v_base_rps)
            if len(good) < 2:
                out[b]["fb"] += 1
                good = np.arange(J)
            jrf = int(good[_pick_min(v_rps[good], rng)])
            jsf = int(good[_pick_max(v_sp[good], rng)])
            jpf = int(good[_pick_max(v_pe[good], rng)])
            out[b]["val_pos"].append((100.0 * (tst_rps[jsf] - tst_rps[jrf]) / base_rps, 100.0 * (tst_rps[jpf] - tst_rps[jrf]) / base_rps))

            if _G["run_recal_downstream"] and b == 100:
                # 1-parameter logit-intercept recalibration on the SAME n=100 drawn binary votes
                delta = fit_logit_shift(p1[:, vi], yv)
                P_val_rc = apply_logit_shift(P[:, vi, :], delta)
                P_tst_rc = apply_logit_shift(P[:, tst_idx, :], delta)
                v_rps_rc = single_vote_rps(P_val_rc, yv[None, :]).mean(axis=1)
                v_sp_rc = _vec_spearman(P_val_rc[:, :, 1], yv.astype(np.float64))
                v_pe_rc = _vec_pearson(P_val_rc[:, :, 1], yv.astype(np.float64))
                jr_rc = _pick_min(v_rps_rc, rng)
                js_rc = _pick_max(v_sp_rc, rng)
                jp_rc = _pick_max(v_pe_rc, rng)
                tst_rps_rc = np.array([expected_rps_from_counts(P_tst_rc[j], counts[tst_idx]).mean() for j in range(J)])
                out[b]["recal"].append(
                    (100.0 * (tst_rps_rc[js_rc] - tst_rps_rc[jr_rc]) / base_rps, 100.0 * (tst_rps_rc[jp_rc] - tst_rps_rc[jr_rc]) / base_rps)
                )
                # Downstream differences (positive = nRPS better than comparator)
                out[b]["ds"].append(
                    (
                        float(ds_tst["top1_acc"][jr] - ds_tst["top1_acc"][js]),
                        float(ds_tst["top1_acc"][jr] - ds_tst["top1_acc"][jp]),
                        float(ds_tst["pass_mae"][js] - ds_tst["pass_mae"][jr]),
                        float(ds_tst["pass_mae"][jp] - ds_tst["pass_mae"][jr]),
                        float(ds_tst["mean_mae"][js] - ds_tst["mean_mae"][jr]),
                        float(ds_tst["mean_mae"][jp] - ds_tst["mean_mae"][jr]),
                        float(ds_tst["aurc"][js] - ds_tst["aurc"][jr]),
                        float(ds_tst["aurc"][jp] - ds_tst["aurc"][jr]),
                    )
                )

    res: dict = {}
    for b in budgets:
        d = out[b]
        res[b] = {
            "as_is": np.mean(d["as_is"], axis=0) if d["as_is"] else np.array([np.nan, np.nan]),
            "val_pos": np.mean(d["val_pos"], axis=0) if d["val_pos"] else np.array([np.nan, np.nan]),
            "ce": np.mean(d["ce"], axis=0) if d["ce"] else np.array([np.nan, np.nan]),
            "tvd": np.mean(d["tvd"], axis=0) if d["tvd"] else np.array([np.nan, np.nan]),
            "recal": np.mean(d["recal"], axis=0) if d["recal"] else None,
            "ds": np.mean(d["ds"], axis=0) if d["ds"] else None,
            "fb": d["fb"] / max(len(d["as_is"]), 1),
        }
    return res


def run_bootstrap(P: np.ndarray, counts: np.ndarray, groups: np.ndarray, budgets: list[int], reps: int, splits: int, seed: int, workers: int, run_recal_downstream: bool = True) -> dict:
    with mp.Pool(workers, initializer=_init_worker, initargs=(P, counts, groups, budgets, splits, seed, run_recal_downstream)) as pool:
        rep_out = pool.map(_rep_worker, range(reps))

    summary: dict = {"primary_as_is": {}, "val_filtered_above_base": {}}
    for b in budgets:
        ai = np.stack([r[b]["as_is"] for r in rep_out], axis=0)
        vp = np.stack([r[b]["val_pos"] for r in rep_out], axis=0)
        ce = np.stack([r[b]["ce"] for r in rep_out], axis=0)
        tv = np.stack([r[b]["tvd"] for r in rep_out], axis=0)
        fb = float(np.mean([r[b]["fb"] for r in rep_out]))

        s_sp = summarize_diffs(ai[:, 0])
        s_pe = summarize_diffs(ai[:, 1])
        ph = holm([s_sp["p_two_sided"], s_pe["p_two_sided"]])
        s_sp["p_holm"], s_pe["p_holm"] = ph[0], ph[1]

        sv_sp = summarize_diffs(vp[:, 0])
        sv_pe = summarize_diffs(vp[:, 1])
        phv = holm([sv_sp["p_two_sided"], sv_pe["p_two_sided"]])
        sv_sp["p_holm"], sv_pe["p_holm"] = phv[0], phv[1]

        summary["primary_as_is"][str(b)] = {
            "vs_spearman_nrps_sp": s_sp,
            "vs_pearson_nrps_sp": s_pe,
            "vs_spearman_ce_nats": summarize_diffs(ce[:, 0]),
            "vs_pearson_ce_nats": summarize_diffs(ce[:, 1]),
            "vs_spearman_tvd_x100": summarize_diffs(tv[:, 0]),
            "vs_pearson_tvd_x100": summarize_diffs(tv[:, 1]),
        }
        summary["val_filtered_above_base"][str(b)] = {
            "vs_spearman_nrps_sp": sv_sp,
            "vs_pearson_nrps_sp": sv_pe,
            "fallback_rate": fb,
        }

        if run_recal_downstream and b == 100:
            rc = np.stack([r[b]["recal"] for r in rep_out], axis=0)
            sr_sp = summarize_diffs(rc[:, 0])
            sr_pe = summarize_diffs(rc[:, 1])
            phr = holm([sr_sp["p_two_sided"], sr_pe["p_two_sided"]])
            sr_sp["p_holm"], sr_pe["p_holm"] = phr[0], phr[1]
            summary["secondary_recal_n100"] = {
                "vs_spearman_nrps_sp": sr_sp,
                "vs_pearson_nrps_sp": sr_pe,
            }
            ds = np.stack([r[b]["ds"] for r in rep_out], axis=0)
            ds_names = [
                ("top1_article_acc", 0, 1),
                ("pass_rate_mae", 2, 3),
                ("mean_fact_mae", 4, 5),
                ("aurc", 6, 7),
            ]
            summary["secondary_downstream_n100"] = {}
            for name, i_sp, i_pe in ds_names:
                d_sp = summarize_diffs(ds[:, i_sp])
                d_pe = summarize_diffs(ds[:, i_pe])
                phd = holm([d_sp["p_two_sided"], d_pe["p_two_sided"]])
                d_sp["p_holm"], d_pe["p_holm"] = phd[0], phd[1]
                summary["secondary_downstream_n100"][name] = {"vs_spearman": d_sp, "vs_pearson": d_pe}

    # Primary confirmatory verdict (2-test Holm at n=100)
    p100 = summary["primary_as_is"]["100"]
    sp100, pe100 = p100["vs_spearman_nrps_sp"], p100["vs_pearson_nrps_sp"]
    if (sp100["p_holm"] < 0.05 and sp100["mean"] < 0) or (pe100["p_holm"] < 0.05 and pe100["mean"] < 0) or sp100["hi"] < MARGIN_POINTS or pe100["hi"] < MARGIN_POINTS:
        verdict = "REFUTED"
    elif sp100["p_holm"] < 0.05 and pe100["p_holm"] < 0.05 and sp100["mean"] > 0 and pe100["mean"] > 0:
        verdict = "CONFIRMED"
    else:
        verdict = "INCONCLUSIVE"
    summary["headline_verdict_n100"] = verdict
    return summary


REQUIRED_FROZEN_FILES = (
    "PROTOCOL.md",
    "manifest/exp113_sample_manifest.json",
    "scripts/build_manifest_exp113.py",
    "scripts/elicit_frontier_exp113.py",
    "scripts/run_exp113.py",
)


def verify_freeze(exp_dir: Path = EXP113_DIR) -> dict:
    import subprocess

    rp = exp_dir / "REGISTRATION.json"
    if not rp.exists():
        raise SystemExit(f"REFUSED: {rp} missing; freeze Exp 113A before running confirmatory stage")
    reg = json.loads(rp.read_text(encoding="utf-8"))
    rc = str(reg.get("registration_commit", ""))
    if len(rc) != 40 or any(c not in "0123456789abcdef" for c in rc.lower()):
        raise SystemExit(f"REFUSED: non-frozen registration_commit={rc!r}")
    r_git = subprocess.run(["git", "-C", str(exp_dir.parents[1]), "cat-file", "-e", f"{rc}^{{commit}}"], capture_output=True)
    if r_git.returncode != 0:
        raise SystemExit(f"REFUSED: registration_commit {rc} not found in git history")
    fmap = reg.get("files_sha256")
    if not isinstance(fmap, dict) or not set(REQUIRED_FROZEN_FILES).issubset(set(fmap.keys())):
        raise SystemExit(f"REFUSED: REGISTRATION.json missing required frozen files: {set(REQUIRED_FROZEN_FILES) - set(fmap or {})}")
    for rel, want in fmap.items():
        p = exp_dir / rel
        if not p.exists():
            raise SystemExit(f"REFUSED: frozen file missing: {rel}")
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h != want:
            raise SystemExit(f"REFUSED: frozen file hash mismatch for {rel}: got {h[:12]} want {str(want)[:12]}")
    return reg


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", default=str(EXP113_DIR / "manifest/exp113_sample_manifest.json"))
    ap.add_argument("--forecasts", default=str(EXP113_DIR / "forecasts"))
    ap.add_argument("--out", default=str(EXP113_DIR / "results"))
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--splits", type=int, default=50)
    ap.add_argument("--seed", type=int, default=PRIMARY_SEED)
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--exploratory-no-freeze", action="store_true")
    args = ap.parse_args()

    if not args.exploratory_no_freeze:
        verify_freeze(EXP113_DIR)
        if args.reps != 1000 or args.splits != 50 or args.seed != PRIMARY_SEED:
            raise SystemExit("REFUSED: confirmatory run must use registered reps=1000, splits=50, seed=202612113")

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    all_judges = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-opus-5-5",
        "anthropic__claude-sonnet-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    usable, P, usability = load_forecasts(manifest, Path(args.forecasts), all_judges)
    groups = np.array([t["article_hash"] for t in manifest["tasks"]])
    counts = load_human_counts(manifest, ignore_grame=False)
    counts_ig = load_human_counts(manifest, ignore_grame=True)

    panel = compute_judge_panel(usable, P, counts)
    dom = dominance_gate(P, counts, groups, seed=args.seed)
    dom["top_judge"] = usable[dom["top_judge_index"]]

    main_res = run_bootstrap(P, counts, groups, [25, 50, 100, 200], args.reps, args.splits, args.seed, args.workers, True)
    ig_res = run_bootstrap(P, counts_ig, groups, [100], args.reps, args.splits, args.seed + 1, args.workers, False)

    # Unanimous-items sensitivity
    unam_mask = (counts[:, 0] == 0) | (counts[:, 1] == 0)
    unam_res = run_bootstrap(P[:, unam_mask, :], counts[unam_mask], groups[unam_mask], [100], args.reps, args.splits, args.seed + 2, args.workers, False)

    out_payload = {
        "schema_version": "exp113a-results-v1",
        "dataset": "artidoro/frank_cnndm_unseen_analysis",
        "n_articles": int(len(np.unique(groups))),
        "n_tasks": int(len(groups)),
        "total_human_votes": int(counts.sum()),
        "usability": usability,
        "usable_judges": usable,
        "dominance_gate": dom,
        "judge_panel": panel,
        "headline_verdict_n100": main_res["headline_verdict_n100"],
        "primary_as_is": main_res["primary_as_is"],
        "val_filtered_above_base": main_res["val_filtered_above_base"],
        "secondary_recal_n100": main_res["secondary_recal_n100"],
        "secondary_downstream_n100": main_res["secondary_downstream_n100"],
        "secondary_ignore_grame_n100": ig_res["primary_as_is"]["100"],
        "secondary_unanimous_n100": {
            "n_items": int(unam_mask.sum()),
            "results": unam_res["primary_as_is"]["100"],
        },
    }
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "exp113a_results.json").write_text(json.dumps(out_payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "verdict": out_payload["headline_verdict_n100"],
        "usable_judges": usable,
        "dominance": dom["top_joint_share"],
        "primary_n100": out_payload["primary_as_is"]["100"],
        "recal_n100": out_payload["secondary_recal_n100"],
        "val_pos_n100": out_payload["val_filtered_above_base"]["100"],
        "downstream_n100": out_payload["secondary_downstream_n100"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
