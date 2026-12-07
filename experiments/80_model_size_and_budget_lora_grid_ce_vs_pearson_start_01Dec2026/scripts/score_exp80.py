#!/usr/bin/env python3
"""Experiment 80 scoring: calibration on cal_pool, held-out proper scores, crossed (draw x test_group) bootstrap, Holm families.

Scores (PROTOCOL.md Section 4; src/judge_scores/judge_scores/core.py): every forecast is floored q <- (1 - K*1e-6) q + 1e-6
(core.py line 26) and scored against each held-out item's full human rating histogram p_hat by the unbiased per-sample
expected score: Brier sum_r (q_r^2 - 2 q_r p_r) + 1 (core.py line 67), CE -sum_r p_r log q_r, nRPS (RPS / (K - 1)),
and TVD 0.5 sum_r |q_r - p_r| (a sparse-histogram diagnostic, not a proper score). Experiment 29's histogram-MSE Brier
(calibrate_and_score_exp29.py line 67) and its np.clip CE floor (line 59) are NOT used.

Calibration (`scalar_cal`, `logit_cal`) is Experiment 29's family and 4-fold lambda cross-validation, imported from
calibrate_and_score_exp29.py; the only change is that a calibrator whose L-BFGS-B gradient norm stays >= 1e-6 is kept and
flagged instead of aborting the run (Experiment 29 asserted), so no setting is dropped.

Statistics (PROTOCOL.md Section 5; resolved details in ANALYSIS_CLARIFICATIONS.md): crossed ratio cluster bootstrap
(B = 4,000; SeedSequence([20261201, 80, suite_id])); two-sided p = (r + 1)/(B + 1) with r = #{b : |D*_b - D| >= |D|};
percentile 95% intervals; Holm inside each family F1 (raw), F2 (logit_cal), F3 (log-size slopes), F4 (E2 pairing).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares, minimize

EXP_DIR = Path(__file__).resolve().parent.parent
REPO = EXP_DIR.parent.parent
sys.path.insert(0, str(REPO / "src" / "judge_scores"))
from judge_scores import core  # noqa: E402

EXP29_DIR = next((REPO / "experiments").glob("29_four_objectives_lora_*"))
_spec = importlib.util.spec_from_file_location("c29", EXP29_DIR / "scripts" / "calibrate_and_score_exp29.py")
c29 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c29)

BUNDLE_PATH = Path("/lfs/skampere1/0/brando9/exp80_cache/exp29_bundle.json")
PRED_DIR = EXP_DIR / "results" / "predictions"
OUT = EXP_DIR / "results"
N_BOOT = 4000
DRAWS = (0, 1, 2, 3, 4)
BUDGETS = (16, 64, 256, 1024)
SUITES = ("chaos3", "alpha2", "dices3", "hs2")
SUITE_ID = {"chaos3": 0, "alpha2": 1, "dices3": 2, "hs2": 3, "chaos3_snli": 4, "chaos3_mnli": 5}
PRIMARY = {"chaos3": "brier", "alpha2": "brier", "dices3": "nrps", "hs2": "nrps"}
QWEN = ("qwen3_0p6b", "qwen3_1p7b", "qwen3_4b", "qwen3_8b", "qwen3_14b")
LLAMA = ("llama32_3b", "llama31_8b")
MAIN_MODELS = QWEN + LLAMA
SENS_MODELS = ("qwen3_4b_gen",)
METRICS = ("nrps", "ce", "tvd", "brier")
DIAGS = ("spearman", "pearson", "ind_accuracy", "top1_agreement", "mean_bias")
CAL_GTOL = 1e-6


# ------------------------------------------------------------------------------------------------- scoring primitives
def item_losses(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    """[N, 4] per-item nRPS, CE, TVD, Brier of floored forecasts q against human distributions h."""
    qf = core.floor_probs(q)
    return np.stack([
        core.scores_vs_distribution(qf, h, "nrps"),
        core.scores_vs_distribution(qf, h, "ce"),
        0.5 * np.abs(qf - h).sum(1),
        core.scores_vs_distribution(qf, h, "brier"),
    ], axis=1)


def diagnostics(q: np.ndarray, h: np.ndarray) -> dict[str, float]:
    qf = core.floor_probs(q)
    d = c29.compute_diagnostics(qf, h)
    return {"spearman": d["spearman"], "pearson": d["pearson"], "ind_accuracy": d["map_accuracy"],
            "top1_agreement": d["modal_agreement"], "mean_bias": d["mean_bias"]}


# ------------------------------------------------------------------------------------- calibration (Experiment 29 maps)
def fit_cal_single(ell, m_std, p_cal, lam, use_logits):
    """calibrate_and_score_exp29.fit_calibrator_single without the gradient-norm assert (returns the norm instead)."""
    n_cat = p_cal.shape[1]
    prior = (p_cal.sum(axis=0) + 0.5) / (len(p_cal) + 0.5 * n_cat)
    a0 = np.log(prior) - np.mean(np.log(prior))
    u_pos = c29.u_pos_for_k(n_cat)
    theta0 = np.concatenate([a0[: n_cat - 1], np.zeros(3 if use_logits else 2)])
    if use_logits:
        theta0[n_cat - 1] = 1.0
    res = minimize(lambda th: c29._cal_loss_and_grad(th, ell, m_std, p_cal, a0, u_pos, lam, use_logits), theta0, jac=True,
                   method="L-BFGS-B", options={"ftol": 1e-15, "gtol": 1e-12, "maxiter": 600})
    return res.x, float(np.linalg.norm(res.jac, ord=np.inf))


def fit_and_apply_cv(q_cal, p_cal, q_eval, use_logits):
    """calibrate_and_score_exp29.fit_and_apply_cv (identical lambda grid, folds and RPS fold criterion), non-aborting."""
    n_items, n_cat = q_cal.shape
    grid = np.arange(n_cat, dtype=np.float64)
    ell_all = c29.centered_log_probs(q_cal) if use_logits else None
    m_all = q_cal @ grid
    fold_ids = np.arange(n_items) % 4
    cv, worst = {}, 0.0
    for lam in c29.LAMBDA_GRID:
        fs = []
        for f in range(4):
            tr, va = fold_ids != f, fold_ids == f
            mu_f, sd_f = float(m_all[tr].mean()), float(m_all[tr].std())
            th, g = fit_cal_single(ell_all[tr] if ell_all is not None else None, (m_all[tr] - mu_f) / (sd_f + 1e-6), p_cal[tr], lam, use_logits)
            worst = max(worst, g)
            fs.append(float(c29.rps_per_item(c29.apply_calibrator(th, q_cal[va], mu_f, sd_f, use_logits), p_cal[va]).mean()))
        cv[lam] = float(np.mean(fs))
    best = min(cv.values())
    lam_star = max(l for l, v in cv.items() if v <= best + 1e-12)
    mu, sd = float(m_all.mean()), float(m_all.std())
    th, g = fit_cal_single(ell_all, (m_all - mu) / (sd + 1e-6), p_cal, lam_star, use_logits)
    return c29.apply_calibrator(th, q_eval, mu, sd, use_logits), {"selected_lambda": lam_star, "grad_inf_norm": g,
                                                                    "cv_fold_max_grad_inf_norm": worst, "converged": bool(g < CAL_GTOL)}


# ------------------------------------------------------------------------------------------------------- ground truth
def suite_gt(suite: dict) -> dict:
    test_ids = [int(i) for i in suite["splits"]["test_ids"]]
    counts = np.stack([np.asarray(suite["items"][i]["counts"], dtype=np.float64) for i in test_ids])
    gk = [suite["items"][i]["group_key"] for i in test_ids]
    _, g_inv = np.unique(gk, return_inverse=True)
    sub = np.array([suite["items"][i].get("subset", "") for i in test_ids])
    return {"K": int(suite["K"]), "test_ids": test_ids, "counts": counts, "h": counts / counts.sum(1, keepdims=True),
            "g_inv": g_inv, "subset": sub}


def lovo_floor(counts: np.ndarray, rule: str) -> np.ndarray:
    """Per-item LOVO floor (Experiment 79 PROTOCOL Section 4.1 item 1): hold out each vote, +0.5-smoothed forecast."""
    n, k = counts.shape
    out = np.zeros(n)
    for i in range(n):
        c, m = counts[i], counts[i].sum()
        tot = 0.0
        for r in range(k):
            if c[r] == 0:
                continue
            rem = c.copy()
            rem[r] -= 1
            q = (rem + 0.5) / (m - 1 + 0.5 * k)
            obs = np.zeros(k)
            obs[r] = 1.0
            if rule == "ce":
                s = -np.log(q[r])
            elif rule == "tvd":
                s = 0.5 * np.abs(q - obs).sum()
            else:
                s = core.scores_vs_distribution(q[None], obs[None], rule)[0]
            tot += c[r] * s
        out[i] = tot / m
    return out


def ustat_floor(counts: np.ndarray, rule: str) -> np.ndarray:
    """Per-item unbiased U-statistic Bayes floor (Experiment 79 PROTOCOL Section 4.1 item 2) for Brier and nRPS."""
    m = counts.sum(1)
    p = counts / m[:, None]
    if rule == "brier":
        return m / (m - 1) * (1.0 - (p * p).sum(1))
    f = np.cumsum(p, 1)[:, :-1]
    return m / (m - 1) * (f * (1 - f)).mean(1)


# ----------------------------------------------------------------------------------------------- per (model, suite) job
def emp_targets(sname, ds, ids, k):
    out = np.zeros((len(ids), k))
    for j, iid in enumerate(ids):
        v = ds["sampled_vote_pairs"][str(iid)][0] if sname == "hs2" else ds["sampled_votes_5"][str(iid)][0]
        out[j, int(v)] = 1.0
    return out


def score_model_suite(args) -> dict:
    model_key, sname = args
    bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
    suite = bundle["suites"][sname]
    gt = suite_gt(suite)
    k, h = gt["K"], gt["h"]
    npz_path = PRED_DIR / f"{model_key}__{sname}.npz"
    prov = json.loads((PRED_DIR / f"{model_key}__{sname}_provenance.json").read_text(encoding="utf-8"))
    z = np.load(npz_path)
    objs = prov["objectives"]
    base_all = z["base_probs"].astype(np.float64)
    out = {"model_key": model_key, "suite": sname, "losses": {}, "diag": {}, "cal_logs": [], "missing": []}
    for b in BUDGETS:
        n_ca = b // 4
        for d in DRAWS:
            ds = suite["draws"][d]
            ca_ids = ds["cal_order"][:n_ca]
            p_ca = emp_targets(sname, ds, ca_ids, k)
            p_tr = emp_targets(sname, ds, ds["train_order"][: b // 2], k)
            tr_hist = (p_tr.sum(0) + 0.5) / (p_tr.sum() + 0.5 * k)
            fc = {"uniform": np.full_like(h, 1.0 / k), "training_histogram": np.broadcast_to(tr_hist, h.shape).copy(),
                  "base_raw": base_all[gt["test_ids"]]}
            for use_log, reg in ((False, "scalar_cal"), (True, "logit_cal")):
                fc[f"base_{reg}"], meta = fit_and_apply_cv(base_all[ca_ids], p_ca, fc["base_raw"], use_log)
                out["cal_logs"].append({"model_key": model_key, "suite": sname, "b_total": b, "draw_id": d, "method": f"base_{reg}", **meta})
            for obj in objs:
                key = f"draw{d}_d1_B{b}_{obj}"
                if f"{key}_test" not in z.files:
                    out["missing"].append(key)
                    continue
                q_cal, q_test = z[f"{key}_cal"].astype(np.float64), z[f"{key}_test"].astype(np.float64)
                q_test = q_test / q_test.sum(1, keepdims=True)
                fc[f"{obj}_raw"] = q_test
                for use_log, reg in ((False, "scalar_cal"), (True, "logit_cal")):
                    fc[f"{obj}_{reg}"], meta = fit_and_apply_cv(q_cal, p_ca, q_test, use_log)
                    out["cal_logs"].append({"model_key": model_key, "suite": sname, "b_total": b, "draw_id": d, "method": f"{obj}_{reg}", **meta})
                if f"{key}_rpssel_test" in z.files:
                    qr = z[f"{key}_rpssel_test"].astype(np.float64)
                    fc[f"{obj}_raw_rpssel"] = qr / qr.sum(1, keepdims=True)
            for m, q in fc.items():
                out["losses"][(b, d, m)] = item_losses(q, h).astype(np.float64)
                out["diag"][(b, d, m)] = diagnostics(q, h)
    out["npz_sha256"] = hashlib.sha256(npz_path.read_bytes()).hexdigest()
    out["draws_done"] = prov["draws_done"]
    out["provenance"] = {k2: v for k2, v in prov.items() if k2 != "runs"}
    out["runs"] = [{k2: v for k2, v in r.items() if k2 != "all_candidates"} for r in prov["runs"]]
    return out


# ------------------------------------------------------------------------------------------------------------ bootstrap
class Boot:
    """Crossed (draw x test_group) ratio cluster bootstrap weights for one held-out panel."""

    def __init__(self, g_inv: np.ndarray, suite_id: int, n_draws: int = len(DRAWS)):
        rng = np.random.default_rng(np.random.SeedSequence([20261201, 80, suite_id]))
        self.g_inv = g_inv
        self.n_groups = int(g_inv.max()) + 1
        self.g_sizes = np.bincount(g_inv, minlength=self.n_groups).astype(np.float64)
        self.gc = rng.multinomial(self.n_groups, np.full(self.n_groups, 1.0 / self.n_groups), size=N_BOOT).astype(np.float64)
        self.dw = rng.multinomial(n_draws, np.full(n_draws, 1.0 / n_draws), size=N_BOOT) / n_draws
        self.denom = self.gc @ self.g_sizes

    def group_sums(self, per_item_by_draw: np.ndarray) -> np.ndarray:
        """[D, N] -> [D, G]."""
        out = np.zeros((per_item_by_draw.shape[0], self.n_groups))
        for d in range(per_item_by_draw.shape[0]):
            out[d] = np.bincount(self.g_inv, weights=per_item_by_draw[d], minlength=self.n_groups)
        return out

    def stat(self, per_item_by_draw: np.ndarray) -> tuple[float, np.ndarray]:
        """Item-equal mean over draws: point and B bootstrap replicates."""
        gs = self.group_sums(per_item_by_draw)
        point = float(gs.sum(1).mean() / self.g_sizes.sum())
        boots = np.einsum("bd,dg,bg->b", self.dw, gs, self.gc) / self.denom
        return point, boots

    def stat_items(self, per_item: np.ndarray) -> tuple[float, np.ndarray]:
        """Item-equal mean of a draw-free per-item quantity (for example a human floor): groups resampled only."""
        gs = np.bincount(self.g_inv, weights=per_item, minlength=self.n_groups)
        return float(gs.sum() / self.g_sizes.sum()), (self.gc @ gs) / self.denom


def labels_used(meth: str, b: int) -> int:
    """Human ratings a method consumed: trained raw judges use train + val (3B/4); calibrated maps add cal_pool (B)."""
    if meth == "uniform" or meth == "base_raw":
        return 0
    if meth == "training_histogram":
        return b // 2
    if meth.startswith("base_"):
        return b // 4
    return b if meth.endswith("_cal") else 3 * b // 4


def p_two_sided(point: float, boots: np.ndarray) -> float:
    r = int(np.sum(np.abs(boots - point) >= abs(point)))
    return (r + 1) / (len(boots) + 1)


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvals[idx]))
        adj[idx] = running
    return adj.tolist()


# ---------------------------------------------------------------------------------------------------- scaling surfaces
def fit_surface(n: np.ndarray, p: np.ndarray, y_excess: np.ndarray) -> dict:
    """Fit y = c + aN N^-bN + aP P^-bP (c, aN, aP >= 0; bN, bP in [0, 3]) by multi-start bounded least squares."""
    best = None
    for bn0 in (0.2, 0.6, 1.2):
        for bp0 in (0.2, 0.6, 1.2):
            x0 = np.array([max(float(y_excess.min()), 0.0) * 0.5, 0.1, bn0, 0.01, bp0])

            def res(x):
                return x[0] + x[1] * n ** (-x[2]) + x[3] * p ** (-x[4]) - y_excess

            r = least_squares(res, x0, bounds=([0, 0, 0, 0, 0], [np.inf, np.inf, 3.0, np.inf, 3.0]), method="trf", max_nfev=4000)
            if best is None or r.cost < best.cost:
                best = r
    c, an, bn, ap, bp = best.x
    resid = best.fun
    rmse = float(np.sqrt(np.mean(resid ** 2)))
    tiny = 1e-9
    return {"c_inf": float(c), "a_N": float(an), "beta_N": float(bn), "a_P": float(ap), "beta_P": float(bp),
            "beta_N_eff": float(bn if an > tiny else 0.0), "beta_P_eff": float(bp if ap > tiny else 0.0),
            "rmse": rmse, "rel_rmse_excess": rmse / max(float(np.mean(y_excess)), 1e-12)}


def monotone_violations(grid: np.ndarray) -> dict:
    """grid[size_idx (P ascending), budget_idx (N ascending)] of point risks: count increases along P and along N."""
    vp = int(np.sum(np.diff(grid, axis=0) > 0))
    vn = int(np.sum(np.diff(grid, axis=1) > 0))
    return {"increases_along_P": vp, "increases_along_N": vn, "monotone": bool(vp == 0 and vn == 0)}


def _surface_boot_worker(args):
    n, p, ys = args
    return [fit_surface(n, p, y) for y in ys]


# ----------------------------------------------------------------------------------------------------------------- main
def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out-tag", default="")
    a = ap.parse_args()
    t0 = time.time()
    out_dir = OUT / ("scored" + a.out_tag)
    out_dir.mkdir(parents=True, exist_ok=True)
    bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
    jobs = [(m, s) for m in MAIN_MODELS + SENS_MODELS for s in SUITES
            if (PRED_DIR / f"{m}__{s}.npz").exists() and (m in MAIN_MODELS or s == "dices3")]
    expected = [(m, s) for m in MAIN_MODELS for s in SUITES] + [("qwen3_4b_gen", "dices3")]
    missing_jobs = [j for j in expected if j not in jobs]
    if missing_jobs and not a.allow_missing:
        raise SystemExit(f"missing predictions for {missing_jobs}")
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(score_model_suite, jobs))
    R = {(r["model_key"], r["suite"]): r for r in res}
    print(f"scored {len(R)} (model, suite) jobs in {time.time() - t0:.0f}s", flush=True)

    # ---- panels: the 4 suites plus the chaos3 SNLI / MNLI-m halves (descriptive)
    panels = {}
    for s in SUITES:
        gt = suite_gt(bundle["suites"][s])
        panels[s] = {"suite": s, "mask": np.ones(len(gt["test_ids"]), bool), "gt": gt}
    gt3 = panels["chaos3"]["gt"]
    for sub in ("snli", "mnli"):
        panels[f"chaos3_{sub}"] = {"suite": "chaos3", "mask": gt3["subset"] == sub, "gt": gt3}
    boots = {}
    for pn, pv in panels.items():
        g = pv["gt"]["g_inv"][pv["mask"]]
        _, g = np.unique(g, return_inverse=True)
        boots[pn] = Boot(g, SUITE_ID[pn])

    def per_item(model, pn, b, method, metric_idx):
        """[D, N_panel] per-item losses for the draws present, or None."""
        r = R.get((model, panels[pn]["suite"]))
        if r is None:
            return None
        rows = []
        for d in DRAWS:
            x = r["losses"].get((b, d, method))
            if x is None:
                return None
            rows.append(x[panels[pn]["mask"], metric_idx])
        return np.stack(rows)

    # ---- human floors
    floors = {}
    for pn, pv in panels.items():
        cnt = pv["gt"]["counts"][pv["mask"]]
        floors[pn] = {f"lovo_{m}": float(lovo_floor(cnt, m).mean()) for m in METRICS}
        floors[pn].update({f"ustat_{m}": float(ustat_floor(cnt, m).mean()) for m in ("brier", "nrps")})
        floors[pn]["n_test_items"] = int(pv["mask"].sum())
        floors[pn]["n_test_groups"] = boots[pn].n_groups
        floors[pn]["n_votes"] = int(cnt.sum())
    (out_dir / "human_floors.json").write_text(json.dumps(floors, indent=2) + "\n", encoding="utf-8")

    # ---- score table: every (model, panel, budget, method) with metrics, draw sd, diagnostics, CI on primary
    score_rows = []
    all_methods = sorted({m for r in R.values() for (_, _, m) in r["losses"]})
    for (model, s), r in sorted(R.items()):
        for pn in [p for p in panels if panels[p]["suite"] == s]:
            prim = PRIMARY[s]
            for b in BUDGETS:
                for meth in all_methods:
                    if (b, 0, meth) not in r["losses"]:
                        continue
                    row = {"model_key": model, "panel": pn, "b_total": b, "n_train": b // 2, "n_val": b // 4, "n_cal": b // 4,
                           "labels_used": labels_used(meth, b),
                           "method": meth, "n_draws": sum((b, d, meth) in r["losses"] for d in DRAWS)}
                    for mi, met in enumerate(METRICS):
                        x = per_item(model, pn, b, meth, mi)
                        dm = x.mean(1)
                        row[met], row[f"{met}_draw_sd"] = float(dm.mean()), float(dm.std(ddof=1))
                        if met == prim:
                            pt, bt = boots[pn].stat(x)
                            row["primary_metric"], row["primary_lo95"], row["primary_hi95"] = prim, float(np.quantile(bt, 0.025)), float(np.quantile(bt, 0.975))
                    if pn == s:
                        for dk in DIAGS:
                            vals = [r["diag"][(b, d, meth)][dk] for d in DRAWS]
                            fin = [v for v in vals if np.isfinite(v)]
                            row[dk] = float(np.mean(fin)) if fin else float("nan")
                            row[f"{dk}_n_undefined_draws"] = len(vals) - len(fin)
                    score_rows.append(row)
    write_csv(out_dir / "scores.csv", score_rows)

    # ---- paired contrasts (comparator minus target; positive = target better) and Holm families
    def contrast(model, pn, b, target, comp, metric, b_comp=None):
        mi = METRICS.index(metric)
        xt = per_item(model, pn, b, target, mi)
        xc = per_item(model, pn, b if b_comp is None else b_comp, comp, mi)
        if xt is None or xc is None:
            return None
        pt, bt = boots[pn].stat(xc - xt)
        return {"model_key": model, "panel": pn, "b_total": b, "target": target, "comparator": comp, "metric": metric,
                "diff_comparator_minus_target": pt, "lo95": float(np.quantile(bt, 0.025)), "hi95": float(np.quantile(bt, 0.975)),
                "p_two_sided": p_two_sided(pt, bt), "boot_sd": float(bt.std(ddof=1))}

    fam_specs = {"F1": ("ce_raw", "pearson_raw"), "F2": ("ce_logit_cal", "pearson_logit_cal"), "F4": ("ce_raw", "pearson_logit_cal")}
    fam_rows = []
    for fam, (tgt, cmp_) in fam_specs.items():
        rows = []
        for model in MAIN_MODELS:
            for s in SUITES:
                for b in BUDGETS:
                    c = contrast(model, s, b, tgt, cmp_, PRIMARY[s])
                    if c is None:
                        rows.append({"family": fam, "model_key": model, "panel": s, "b_total": b, "target": tgt, "comparator": cmp_,
                                     "metric": PRIMARY[s], "status": "missing"})
                    else:
                        rows.append({"family": fam, **c, "status": "ok"})
        ok = [r for r in rows if r["status"] == "ok"]
        adj = holm([r["p_two_sided"] for r in ok]) if ok else []
        for r, pa in zip(ok, adj):
            r["p_holm"] = pa
            r["beats"] = bool(r["diff_comparator_minus_target"] > 0 and pa < 0.05 and r["lo95"] > 0)
            r["comparator_beats"] = bool(r["diff_comparator_minus_target"] < 0 and pa < 0.05 and r["hi95"] < 0)
        fam_rows.extend(rows)

    # ---- F3 slopes: Delta(P, B) = S(pearson_X) - S(ce_X) on log10 P_exact over the 5 Qwen3 sizes, pooled B in {64,256,1024}
    p_exact = {m: R[(m, "chaos3")]["provenance"]["p_exact"] for m in MAIN_MODELS if (m, "chaos3") in R}
    slope_rows = []
    for regime in ("raw", "logit_cal"):
        for s in SUITES:
            mi = METRICS.index(PRIMARY[s])
            xs, pts, bts = [], [], []
            okq = all((m, s) in R for m in QWEN)
            if not okq:
                slope_rows.append({"family": "F3", "suite": s, "regime": regime, "status": "missing"})
                continue
            per_budget = {}
            for b in (64, 256, 1024):
                for m in QWEN:
                    diff = per_item(m, s, b, f"pearson_{regime}", mi) - per_item(m, s, b, f"ce_{regime}", mi)
                    pt, bt = boots[s].stat(diff)
                    xs.append(np.log10(p_exact[m]))
                    pts.append(pt)
                    bts.append(bt)
                    per_budget.setdefault(b, []).append((np.log10(p_exact[m]), pt, bt))
            X = np.asarray(xs)
            Xc = X - X.mean()
            w = Xc / (Xc @ Xc)
            slope = float(w @ np.asarray(pts))
            sb = np.asarray(bts).T @ w
            row = {"family": "F3", "suite": s, "regime": regime, "slope_per_decade": slope, "lo95": float(np.quantile(sb, 0.025)),
                   "hi95": float(np.quantile(sb, 0.975)), "p_two_sided": p_two_sided(slope, sb), "status": "ok"}
            for b, lst in per_budget.items():
                xb = np.array([u[0] for u in lst])
                xbc = xb - xb.mean()
                wb = xbc / (xbc @ xbc)
                sl = float(wb @ np.array([u[1] for u in lst]))
                sbb = np.asarray([u[2] for u in lst]).T @ wb
                row[f"slope_B{b}_descriptive"], row[f"slope_B{b}_lo95"], row[f"slope_B{b}_hi95"] = sl, float(np.quantile(sbb, 0.025)), float(np.quantile(sbb, 0.975))
            slope_rows.append(row)
    ok = [r for r in slope_rows if r["status"] == "ok"]
    for r, pa in zip(ok, holm([r["p_two_sided"] for r in ok]) if ok else []):
        r["p_holm"] = pa
        r["significant"] = bool(pa < 0.05 and (r["lo95"] > 0 or r["hi95"] < 0))
    write_csv(out_dir / "holm_families_F1_F2_F4.csv", fam_rows)
    write_csv(out_dir / "holm_family_F3_slopes.csv", slope_rows)

    # ---- descriptive contrasts on all metrics and on the SNLI / MNLI-m halves (outside Holm families)
    desc = []
    for model in MAIN_MODELS + SENS_MODELS:
        for pn, pv in panels.items():
            if (model, pv["suite"]) not in R:
                continue
            for b in BUDGETS:
                for tgt, cmp_ in (("ce_raw", "pearson_raw"), ("ce_scalar_cal", "pearson_scalar_cal"), ("ce_logit_cal", "pearson_logit_cal"),
                                  ("ce_raw", "pearson_logit_cal"), ("rps_raw", "pearson_raw"), ("rps_logit_cal", "pearson_logit_cal"),
                                  ("ce_raw", "base_logit_cal"), ("pearson_logit_cal", "pearson_raw")):
                    for met in METRICS:
                        c = contrast(model, pn, b, tgt, cmp_, met)
                        if c is not None:
                            desc.append(c)
    write_csv(out_dir / "contrasts_descriptive.csv", desc)

    # ---- scaling surfaces (H80-3) on the 20-point Qwen3 surface, floor = LOVO (primary for H80-3) and U-statistic (sensitivity)
    surf_rows = []
    if all((m, s) in R for m in QWEN for s in SUITES):
        n_arr = np.array([b for _ in QWEN for b in BUDGETS], dtype=float)
        p_arr = np.array([p_exact[m] / 1e9 for m in QWEN for _ in BUDGETS])
        jobs_b = []
        meta = []
        for s in SUITES:
            mi = METRICS.index(PRIMARY[s])
            cnt = panels[s]["gt"]["counts"]
            fl_items = {"lovo": lovo_floor(cnt, PRIMARY[s]), "ustat": ustat_floor(cnt, PRIMARY[s])}
            bo = boots[s]
            for meth in ("ce_raw", "ce_logit_cal", "pearson_raw", "pearson_logit_cal"):
                pts, bts = [], []
                for m in QWEN:
                    for b in BUDGETS:
                        pt, bt = bo.stat(per_item(m, s, b, meth, mi))
                        pts.append(pt)
                        bts.append(bt)
                pts, bts = np.array(pts), np.array(bts)
                grid = pts.reshape(len(QWEN), len(BUDGETS))
                for fl_name, fl_it in fl_items.items():
                    fpt, fbt = bo.stat_items(fl_it)
                    fit = fit_surface(n_arr, p_arr, pts - fpt)
                    surf_rows.append({"suite": s, "method": meth, "floor": fl_name, "floor_value": fpt, **fit,
                                      "rel_rmse_total": fit["rmse"] / float(pts.mean()), **monotone_violations(grid)})
                    ys = (bts - fbt[None, :]).T
                    for chunk in np.array_split(ys, 64):
                        jobs_b.append((n_arr, p_arr, chunk))
                        meta.append(len(surf_rows) - 1)
        with ProcessPoolExecutor(a.workers) as ex:
            fits_b = list(ex.map(_surface_boot_worker, jobs_b))
        agg: dict[int, list] = {}
        for idx, fl in zip(meta, fits_b):
            agg.setdefault(idx, []).extend(fl)
        for idx, fl in agg.items():
            for key in ("beta_N_eff", "beta_P_eff", "rel_rmse_excess", "c_inf"):
                v = np.array([f[key] for f in fl])
                surf_rows[idx][f"{key}_lo95"], surf_rows[idx][f"{key}_hi95"] = float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))
            surf_rows[idx]["n_boot_fits"] = len(fl)
    write_csv(out_dir / "scaling_surfaces.csv", surf_rows)

    # ---- calibration and training logs
    cal_logs = [c for r in R.values() for c in r["cal_logs"]]
    write_csv(out_dir / "calibration_logs.csv", cal_logs)
    run_rows = [rr for r in R.values() for rr in r["runs"]]
    write_csv(out_dir / "training_runs.csv", run_rows)
    meta_out = {
        "n_boot": N_BOOT, "bootstrap_seed": "SeedSequence([20261201, 80, suite_id])", "suite_ids": SUITE_ID,
        "p_value": "(r + 1)/(B + 1), r = #{b: |D*_b - D| >= |D|}", "jobs_scored": [f"{m}__{s}" for m, s in jobs],
        "jobs_missing": [f"{m}__{s}" for m, s in missing_jobs],
        "npz_sha256": {f"{m}__{s}": R[(m, s)]["npz_sha256"] for m, s in jobs},
        "draws_done": {f"{m}__{s}": R[(m, s)]["draws_done"] for m, s in jobs},
        "missing_prediction_keys": {f"{m}__{s}": R[(m, s)]["missing"] for m, s in jobs if R[(m, s)]["missing"]},
        "p_exact": p_exact, "p_lora": {f"{m}__{s}": R[(m, s)]["provenance"]["p_lora_trainable"] for m, s in jobs},
        "calibrators_not_converged": sum(not c["converged"] for c in cal_logs), "calibrators_total": len(cal_logs),
        "total_undefined_pearson_batches": {f"{m}__{s}": R[(m, s)]["provenance"]["total_undefined_pearson_batches"] for m, s in jobs},
        "zero_weight_delta_runs": {f"{m}__{s}": R[(m, s)]["provenance"]["n_zero_weight_delta_runs"] for m, s in jobs},
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    (out_dir / "scoring_meta.json").write_text(json.dumps(meta_out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in meta_out.items() if k not in ("npz_sha256",)}, indent=1))


if __name__ == "__main__":
    main()
