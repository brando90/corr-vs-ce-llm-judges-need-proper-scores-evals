#!/usr/bin/env python3
"""Exp 145B: Multi-Split Unconditional Evaluation of Margin-Corrected Constant Abstention
vs. Zero-Margin Same-Vote CV Gate (Exp 137/139) and Sample-Split 60/40 Gate (Exp 141).

Fixes three Round 20 defects simultaneously:
  1. Unconditional multi-split inference (100 independent outer cluster-disjoint splits x 5 draws = 500 draws/panel,
     capturing both validation-selection variance and test-cluster variance).
  2. Wide, non-saturating 63-map 2-parameter cumulative-logit calibration grid (slopes 0.15..3.5, shifts -2.0..+2.0).
  3. Cluster-SE Bonferroni margin-corrected same-vote CV gate (uses all n=100 votes while controlling winner's curse).
"""
from __future__ import annotations

import collections
import csv
import importlib.util
import json
import math
from pathlib import Path
import sys
import zlib
import numpy as np
from scipy.stats import norm

EXP_DIR = Path(__file__).resolve().parents[1]
REPO = EXP_DIR.parents[1]
RESULTS_DIR = EXP_DIR / "results"
EXP144_DIR = REPO / "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026"

N_SPLITS = 100
N_DRAWS = 5
BUDGET = 100
EPS = 1e-6
SLOPES = np.array([0.15, 0.35, 0.6, 1.0, 1.5, 2.2, 3.5], dtype=np.float64)
SHIFTS = np.array([-2.0, -1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0], dtype=np.float64)
GRID_PAIRS = [(float(a), float(d)) for a in SLOPES for d in SHIFTS]  # 63 maps
N_MAPS = len(GRID_PAIRS)
BOUNDARY_MAP_IDX = {
    idx for idx, (a, d) in enumerate(GRID_PAIRS)
    if a in (SLOPES[0], SLOPES[-1]) or d in (SHIFTS[0], SHIFTS[-1])
}


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def floor_renorm(p: np.ndarray) -> np.ndarray:
    q = np.maximum(np.asarray(p, dtype=np.float64), EPS)
    return q / np.sum(q, axis=-1, keepdims=True)


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def precompute_grid_cdfs(Q: np.ndarray) -> np.ndarray:
    """Q: (J, N, K) -> F_grid: (J, N, M, K-1) monotone CDFs across all 63 maps."""
    cdf = np.clip(np.cumsum(Q, axis=-1)[..., :-1], 1e-6, 1.0 - 1e-6)
    z = np.log(cdf / (1.0 - cdf))  # (J, N, K-1)
    a_arr = np.array([p[0] for p in GRID_PAIRS], dtype=np.float64)[None, None, :, None]
    d_arr = np.array([p[1] for p in GRID_PAIRS], dtype=np.float64)[None, None, :, None]
    F = sigmoid(a_arr * z[:, :, None, :] + d_arr)  # (J, N, M, K-1)
    if F.shape[-1] > 1:
        F = np.maximum.accumulate(F, axis=-1)
    return F


def nrps_from_cdf_vs_H(F_cdf: np.ndarray, H_cdf: np.ndarray) -> np.ndarray:
    """F_cdf: (..., K-1), H_cdf: (..., K-1) -> mean squared CDF diff."""
    return np.mean((F_cdf - H_cdf) ** 2, axis=-1)


def summarize(arr: list[float]) -> dict:
    a = np.asarray(arr, dtype=np.float64)
    n = len(a)
    mean = float(np.mean(a))
    sd = float(np.std(a, ddof=1)) if n > 1 else 0.0
    lo, hi = [float(x) for x in np.percentile(a, [2.5, 97.5])]
    p_pos = (float(np.sum(a <= 0.0)) + 1.0) / (n + 1.0)
    p_neg = (float(np.sum(a >= 0.0)) + 1.0) / (n + 1.0)
    return {"mean": mean, "sd": sd, "ci_lo": lo, "ci_hi": hi, "p_raw": min(1.0, 2.0 * min(p_pos, p_neg))}


def load_hanna_panel() -> dict | None:
    ratings_path = EXP144_DIR / "data/human_ratings.json"
    fc_dir = EXP144_DIR / "forecasts"
    if not ratings_path.exists() or not fc_dir.exists():
        return None
    jfiles = sorted(fc_dir.glob("*.jsonl"))
    if len(jfiles) < 4:
        return None
    ratings = json.loads(ratings_path.read_text(encoding="utf-8"))
    items = ratings["items"]
    N = len(items)
    K = 5
    H = np.zeros((N, K), dtype=np.float64)
    for i, it in enumerate(items):
        for v in it["relevance_votes_0to4"]:
            H[i, v] += 1.0 / 3.0
    Q_list = []
    for jf in jfiles:
        latest = {}
        for line in jf.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("valid") and isinstance(r.get("p"), list) and len(r["p"]) == K:
                    latest[r["item_id"]] = r["p"]
        if len(latest) < int(0.95 * N):
            continue
        mat = np.array([floor_renorm(latest.get(it["item_id"], [0.2] * K)) for it in items], dtype=np.float64)
        Q_list.append(mat)
    if len(Q_list) < 4:
        return None
    return {
        "name": "exp144_hanna_frontier6",
        "family": "HANNA",
        "Q": np.stack(Q_list, axis=0),
        "H": H,
        "K": K,
        "clusters": np.array([it["prompt_id"] for it in items], dtype=object),
    }


def eval_panel(ds: dict) -> dict:
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = collections.defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    F_grid = precompute_grid_cdfs(Q)  # (J, N, M, K-1)
    H_cdf_all = np.cumsum(H, axis=-1)[:, :-1]  # (N, K-1)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    z_crit = float(norm.ppf(1.0 - 0.05 / J))  # Bonferroni one-sided 5% over J judges

    seed = 202612271 + (zlib.crc32(ds["name"].encode("utf-8")) % 100000)
    rng = np.random.default_rng(seed)

    # Track split means for unconditional uncertainty
    split_const = []
    split_always = []
    split_zero_gate = []
    split_margin_gate = []
    split_split6040 = []
    split_skill_always = []
    split_skill_zero = []
    split_skill_margin = []
    split_skill_6040 = []
    split_margin_minus_zero = []
    split_margin_minus_6040 = []

    deploy_zero = 0
    bad_deploy_zero = 0
    deploy_margin = 0
    bad_deploy_margin = 0
    deploy_6040 = 0
    bad_deploy_6040 = 0
    boundary_hits = 0
    total_draws = 0
    g_val_list = []

    for _s in range(N_SPLITS):
        perm = rng.permutation(len(uniq_cl))
        half = len(uniq_cl) // 2
        val_cl = [uniq_cl[k] for k in perm[:half]]
        tst_cl = [uniq_cl[k] for k in perm[half:]]
        val_pool = [i for c in val_cl for i in cl_to_idx[c]]
        tst_idx = np.array([i for c in tst_cl for i in cl_to_idx[c]], dtype=np.int64)
        if len(val_pool) < BUDGET or len(tst_idx) < 20:
            continue
        assert not (set(clusters[val_pool].tolist()) & set(clusters[tst_idx].tolist()))

        H_cdf_t = H_cdf_all[tst_idx]  # (Nt, K-1)
        # Exact individual-vote nRPS = D_CDF(F, H) + U_RPS(H)
        u_rps_t_mean = float(np.mean(H_cdf_t * (1.0 - H_cdf_t)))
        F_t = F_grid[:, tst_idx, :, :]  # (J, Nt, M, K-1)
        # Precompute individual-vote test nRPS for every (judge, map) on this split: (J, M)
        test_loss_jm = np.mean((F_t - H_cdf_t[None, :, None, :]) ** 2, axis=(1, 3)) + u_rps_t_mean

        d_c, d_a, d_z, d_m, d_60 = [], [], [], [], []
        ds_a, ds_z, ds_m, ds_60, dmz, dm6 = [], [], [], [], [], []

        for _d in range(N_DRAWS):
            total_draws += 1
            vi = rng.choice(val_pool, size=BUDGET, replace=False)
            cl_v = clusters[vi]
            y_v = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)  # (n, K-1)

            const_v = floor_renorm(h_oh.mean(axis=0))
            const_cdf_v = np.cumsum(const_v)[:-1]
            l_const_t = float(np.mean((const_cdf_v[None, :] - H_cdf_t) ** 2)) + u_rps_t_mean

            # Cluster-grouped 5-fold inner CV on the n=100 validation items
            u_vcl = list(dict.fromkeys(cl_v.tolist()))
            cl_cnt = collections.Counter(cl_v.tolist())
            ord_cl = sorted(u_vcl, key=lambda c: (-cl_cnt[c], str(c)))
            n_f = min(5, len(ord_cl))
            loads = [0] * n_f
            c2f = {}
            for c in ord_cl:
                f = int(np.argmin(loads))
                c2f[c] = f
                loads[f] += cl_cnt[c]
            fids = np.array([c2f[c] for c in cl_v.tolist()])

            F_v = F_grid[:, vi, :, :]  # (J, n, M, K-1)
            loss_jn_m = np.mean((F_v - g_v[None, :, None, :]) ** 2, axis=-1)  # (J, n, M)

            oof_judge_loss = np.zeros((J, BUDGET), dtype=np.float64)
            oof_const_loss = np.zeros(BUDGET, dtype=np.float64)
            for f in range(n_f):
                tr = fids != f
                va = ~tr
                best_m = np.argmin(np.sum(loss_jn_m[:, tr, :], axis=1), axis=-1)  # (J,)
                for j in range(J):
                    oof_judge_loss[j, va] = loss_jn_m[j, va, best_m[j]]
                c_tr = floor_renorm(h_oh[tr].mean(axis=0))
                c_tr_cdf = np.cumsum(c_tr)[:-1]
                oof_const_loss[va] = np.mean((c_tr_cdf[None, :] - g_v[va]) ** 2, axis=-1)

            mean_oof_j = np.mean(oof_judge_loss, axis=1)
            j_star = int(np.argmin(mean_oof_j))
            m_refit = int(np.argmin(np.sum(loss_jn_m[j_star], axis=0)))
            if m_refit in BOUNDARY_MAP_IDX:
                boundary_hits += 1
            l_always_t = float(test_loss_jm[j_star, m_refit])

            # Diff per validation item: positive favors judge over constant
            diff_i = oof_const_loss - oof_judge_loss[j_star]
            mean_diff = float(np.mean(diff_i))

            # Cluster-level SE of diff_i across u_vcl
            cl_means = [float(np.mean(diff_i[cl_v == c])) for c in u_vcl]
            G_val = len(cl_means)
            g_val_list.append(G_val)
            se_cl = float(np.std(cl_means, ddof=1) / math.sqrt(G_val)) if G_val > 1 else 0.0

            # Policy 2: Zero-margin same-vote CV gate (Exp 137/139)
            keep_zero = mean_diff > 1e-12
            l_zero_t = l_always_t if keep_zero else l_const_t
            if keep_zero:
                deploy_zero += 1
                if l_always_t > l_const_t:
                    bad_deploy_zero += 1

            # Policy 3: Cluster-SE Bonferroni margin-corrected same-vote CV gate (Exp 145)
            keep_margin = mean_diff > z_crit * se_cl
            l_margin_t = l_always_t if keep_margin else l_const_t
            if keep_margin:
                deploy_margin += 1
                if l_always_t > l_const_t:
                    bad_deploy_margin += 1

            # Policy 4: Sample-split 60/40 acceptance gate (Exp 141)
            # Group-disjoint ~60/40 split of val clusters
            c_perm = rng.permutation(len(u_vcl))
            acc_n = 0
            fit_set = set()
            for idx_c in c_perm:
                c = u_vcl[idx_c]
                if acc_n < 60:
                    fit_set.add(c)
                    acc_n += cl_cnt[c]
            fit_mask = np.array([c in fit_set for c in cl_v.tolist()])
            acc_mask = ~fit_mask
            if np.sum(fit_mask) >= 20 and np.sum(acc_mask) >= 10:
                # Genuine cluster-grouped 5-fold inner CV on fit_mask to pick judge, then refit on fit_mask
                fit_cl_v = cl_v[fit_mask]
                u_fcl = list(dict.fromkeys(fit_cl_v.tolist()))
                fcl_cnt = collections.Counter(fit_cl_v.tolist())
                ord_fcl = sorted(u_fcl, key=lambda c: (-fcl_cnt[c], str(c)))
                nf60 = min(5, len(ord_fcl))
                fl60 = [0] * nf60
                fc2f = {}
                for c in ord_fcl:
                    ff = int(np.argmin(fl60))
                    fc2f[c] = ff
                    fl60[ff] += fcl_cnt[c]
                fids60 = np.array([fc2f[c] for c in fit_cl_v.tolist()])
                loss_fit = loss_jn_m[:, fit_mask, :]
                oof60 = np.zeros((J, int(np.sum(fit_mask))), dtype=np.float64)
                for ff in range(nf60):
                    tr60 = fids60 != ff
                    va60 = ~tr60
                    bm60 = np.argmin(np.sum(loss_fit[:, tr60, :], axis=1), axis=-1)
                    for j in range(J):
                        oof60[j, va60] = loss_fit[j, va60, bm60[j]]
                j60 = int(np.argmin(np.mean(oof60, axis=1)))
                m60 = int(np.argmin(np.sum(loss_fit[j60], axis=0)))
                c60 = floor_renorm(h_oh[fit_mask].mean(axis=0))
                c60_cdf = np.cumsum(c60)[:-1]
                acc_j_loss = float(np.mean(loss_jn_m[j60, acc_mask, m60]))
                acc_c_loss = float(np.mean((c60_cdf[None, :] - g_v[acc_mask]) ** 2))
                keep_60 = acc_j_loss < acc_c_loss - 1e-12
                l_60_judge = float(test_loss_jm[j60, m60])
                l_60_t = l_60_judge if keep_60 else l_const_t
                if keep_60:
                    deploy_6040 += 1
                    if l_60_judge > l_const_t:
                        bad_deploy_6040 += 1
            else:
                l_60_t = l_const_t

            d_c.append(l_const_t)
            d_a.append(l_always_t)
            d_z.append(l_zero_t)
            d_m.append(l_margin_t)
            d_60.append(l_60_t)
            ds_a.append(100.0 * (l_const_t - l_always_t) / l_const_t)
            ds_z.append(100.0 * (l_const_t - l_zero_t) / l_const_t)
            ds_m.append(100.0 * (l_const_t - l_margin_t) / l_const_t)
            ds_60.append(100.0 * (l_const_t - l_60_t) / l_const_t)
            dmz.append(100.0 * (l_zero_t - l_margin_t) / l_const_t)
            dm6.append(100.0 * (l_60_t - l_margin_t) / l_const_t)

        split_const.append(float(np.mean(d_c)))
        split_always.append(float(np.mean(d_a)))
        split_zero_gate.append(float(np.mean(d_z)))
        split_margin_gate.append(float(np.mean(d_m)))
        split_split6040.append(float(np.mean(d_60)))
        split_skill_always.append(float(np.mean(ds_a)))
        split_skill_zero.append(float(np.mean(ds_z)))
        split_skill_margin.append(float(np.mean(ds_m)))
        split_skill_6040.append(float(np.mean(ds_60)))
        split_margin_minus_zero.append(float(np.mean(dmz)))
        split_margin_minus_6040.append(float(np.mean(dm6)))

    return {
        "panel": ds["name"],
        "family": ds["family"],
        "J": J,
        "N": N,
        "K": K,
        "n_clusters": len(uniq_cl),
        "mean_G_val": float(np.mean(g_val_list)) if g_val_list else 0.0,
        "n_splits_used": len(split_const),
        "z_crit": z_crit,
        "mean_const_nrps": float(np.mean(split_const)),
        "mean_always_nrps": float(np.mean(split_always)),
        "mean_zero_gate_nrps": float(np.mean(split_zero_gate)),
        "mean_margin_gate_nrps": float(np.mean(split_margin_gate)),
        "mean_split6040_nrps": float(np.mean(split_split6040)),
        "skill_vs_const_always": summarize(split_skill_always),
        "skill_vs_const_zero_gate": summarize(split_skill_zero),
        "skill_vs_const_margin_gate": summarize(split_skill_margin),
        "skill_vs_const_split6040": summarize(split_skill_6040),
        "margin_minus_zero_gate_sp": summarize(split_margin_minus_zero),
        "margin_minus_split6040_sp": summarize(split_margin_minus_6040),
        "deploy_rate_zero": deploy_zero / float(total_draws),
        "bad_deploy_frac_of_deployed_zero": (bad_deploy_zero / float(deploy_zero)) if deploy_zero else 0.0,
        "deploy_rate_margin": deploy_margin / float(total_draws),
        "bad_deploy_frac_of_deployed_margin": (bad_deploy_margin / float(deploy_margin)) if deploy_margin else 0.0,
        "deploy_rate_6040": deploy_6040 / float(total_draws),
        "bad_deploy_frac_of_deployed_6040": (bad_deploy_6040 / float(deploy_6040)) if deploy_6040 else 0.0,
        "boundary_hit_rate_63map": boundary_hits / float(total_draws),
    }


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    E118 = _load_mod(
        "exp118_run",
        REPO / "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts/run_exp118.py",
    )
    pools = E118.load_all_local_pools_with_117()
    # Select representative multi-vote panels spanning weak OW + strong frontier + unseen HANNA
    target_names = [
        "exp94_humicroedit",
        "exp94_sbic_offensive",
        "exp94_dynasent_r1",
        "exp94_dynasent_r2",
        "exp112b_helpsteer2_f6",
        "exp113a_frank_f6",
        "exp117_helpsteer3_f6",
    ]
    selected = [p for p in pools if p["name"] in target_names]
    # Replace Humicroedit's item-level IDs with its 1,031 original source headlines (matching Exp 132A/137)
    E132A = _load_mod(
        "exp132_run_a",
        REPO / "experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/run_a.py",
    )
    c_hum, q_hum, g_hum, _meta_hum = E132A.load_data()
    assert len(np.unique(g_hum)) == 1031
    h_hum = c_hum / np.sum(c_hum, axis=-1, keepdims=True)
    for idx_s, p in enumerate(selected):
        if p["name"] == "exp94_humicroedit":
            selected[idx_s] = {
                "name": "exp94_humicroedit",
                "family": p["family"],
                "Q": np.transpose(q_hum, (1, 0, 2)),  # (J, N, K)
                "H": h_hum,
                "K": h_hum.shape[1],
                "clusters": np.asarray(g_hum, dtype=object),
            }
    hanna = load_hanna_panel()
    if hanna is not None:
        selected.append(hanna)

    rows = []
    for ds in selected:
        print(f"[Exp145B] Evaluating {ds['name']} (J={ds['Q'].shape[0]}, N={ds['Q'].shape[1]}, K={ds['K']})...", flush=True)
        res = eval_panel(ds)
        rows.append(res)
        print(
            f"  always={res['skill_vs_const_always']['mean']:+.2f} "
            f"zero={res['skill_vs_const_zero_gate']['mean']:+.2f} (dep={res['deploy_rate_zero']:.2f}, bad={res['bad_deploy_frac_of_deployed_zero']:.2f}) "
            f"margin={res['skill_vs_const_margin_gate']['mean']:+.2f} (dep={res['deploy_rate_margin']:.2f}, bad={res['bad_deploy_frac_of_deployed_margin']:.2f}) "
            f"6040={res['skill_vs_const_split6040']['mean']:+.2f} "
            f"bnd={res['boundary_hit_rate_63map']:.2f}",
            flush=True,
        )

    agg = {
        "n_panels": len(rows),
        "mean_skill_always": float(np.mean([r["skill_vs_const_always"]["mean"] for r in rows])),
        "mean_skill_zero_gate": float(np.mean([r["skill_vs_const_zero_gate"]["mean"] for r in rows])),
        "mean_skill_margin_gate": float(np.mean([r["skill_vs_const_margin_gate"]["mean"] for r in rows])),
        "mean_skill_split6040": float(np.mean([r["skill_vs_const_split6040"]["mean"] for r in rows])),
        "mean_margin_minus_zero_sp": float(np.mean([r["margin_minus_zero_gate_sp"]["mean"] for r in rows])),
        "mean_margin_minus_6040_sp": float(np.mean([r["margin_minus_split6040_sp"]["mean"] for r in rows])),
        "n_panels_margin_ci_lt0_vs_zero": sum(1 for r in rows if r["margin_minus_zero_gate_sp"]["ci_hi"] < 0.0),
        "n_panels_margin_ci_lt0_vs_6040": sum(1 for r in rows if r["margin_minus_split6040_sp"]["ci_hi"] < 0.0),
        "n_panels_margin_ci_lt0_vs_const": sum(1 for r in rows if r["skill_vs_const_margin_gate"]["ci_hi"] < 0.0),
        "mean_boundary_hit_rate_63map": float(np.mean([r["boundary_hit_rate_63map"] for r in rows])),
    }
    summary = {
        "experiment": "Exp 145B",
        "n_splits": N_SPLITS,
        "n_draws_per_split": N_DRAWS,
        "budget": BUDGET,
        "n_calibration_maps": N_MAPS,
        "aggregate": agg,
        "panels": rows,
    }
    (RESULTS_DIR / "exp145_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    with (RESULTS_DIR / "exp145_per_panel.csv").open("w", newline="", encoding="utf-8") as f:
        fields = [
            "panel", "family", "J", "N", "K", "n_clusters",
            "skill_always", "skill_zero", "skill_margin", "skill_6040",
            "margin_minus_zero", "margin_minus_6040",
            "deploy_zero", "bad_dep_zero", "deploy_margin", "bad_dep_margin",
            "deploy_6040", "bad_dep_6040", "boundary_hit_rate_63map",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({
                "panel": r["panel"], "family": r["family"], "J": r["J"], "N": r["N"], "K": r["K"], "n_clusters": r["n_clusters"],
                "skill_always": round(r["skill_vs_const_always"]["mean"], 4),
                "skill_zero": round(r["skill_vs_const_zero_gate"]["mean"], 4),
                "skill_margin": round(r["skill_vs_const_margin_gate"]["mean"], 4),
                "skill_6040": round(r["skill_vs_const_split6040"]["mean"], 4),
                "margin_minus_zero": round(r["margin_minus_zero_gate_sp"]["mean"], 4),
                "margin_minus_6040": round(r["margin_minus_split6040_sp"]["mean"], 4),
                "deploy_zero": round(r["deploy_rate_zero"], 4),
                "bad_dep_zero": round(r["bad_deploy_frac_of_deployed_zero"], 4),
                "deploy_margin": round(r["deploy_rate_margin"], 4),
                "bad_dep_margin": round(r["bad_deploy_frac_of_deployed_margin"], 4),
                "deploy_6040": round(r["deploy_rate_6040"], 4),
                "bad_dep_6040": round(r["bad_deploy_frac_of_deployed_6040"], 4),
                "boundary_hit_rate_63map": round(r["boundary_hit_rate_63map"], 4),
            })

    print("=== AGGREGATE ===")
    print(json.dumps(agg, indent=2))


if __name__ == "__main__":
    main()
