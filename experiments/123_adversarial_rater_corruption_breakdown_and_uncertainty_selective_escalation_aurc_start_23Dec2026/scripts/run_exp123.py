#!/usr/bin/env python3
"""Exp 123: Crowd Validation Rater-Corruption Breakdown (123A) and Uncertainty-Gated Selective Human Escalation AURC (123B).

Evaluated across the 7 strictly distinct primary multi-rater corpora (4 open-weight + 3 multi-company frontier):
  - Exp 94: Humicroedit (K=4), SBIC (K=3), DynaSent R1 (K=3), DynaSent R2 (K=3)
  - Exp 112b: HelpSteer2 F6 (K=5)
  - Exp 113A: FRANK CNN/DM F6 (K=2)
  - Exp 117: HelpSteer3-Preference F6 (K=7)
"""
from __future__ import annotations

import json
import os
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

EXP123_DIR = Path(__file__).resolve().parents[1]
REPO = EXP123_DIR.parents[1]
RESULTS_DIR = EXP123_DIR / "results"

for sub in (
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts",
):
    sys.path.insert(0, str(REPO / sub))

import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402
import run_exp119_convex_stacking as E119  # noqa: E402

PRIMARY_7_NAMES = {
    "exp94_humicroedit",
    "exp94_sbic_offensive",
    "exp94_dynasent_r1",
    "exp94_dynasent_r2",
    "exp112b_helpsteer2_f6",
    "exp113a_frank_f6",
    "exp117_helpsteer3_f6",
}

CORRUPT_MODES = ("uniform_spammer", "midpoint_clicker", "contrarian_flip")
ETAS = (0.0, 0.10, 0.20, 0.30)
ESCALATION_ALPHAS = (0.0, 0.10, 0.20, 0.30, 0.40, 0.50)


def corrupt_votes(y: np.ndarray, K: int, eta: float, mode: str, rng: np.random.Generator) -> np.ndarray:
    if eta <= 0.0:
        return y.copy()
    out = y.copy()
    mask = rng.random(len(y)) < eta
    m_cnt = int(np.sum(mask))
    if m_cnt == 0:
        return out
    if mode == "uniform_spammer":
        out[mask] = rng.integers(0, K, size=m_cnt)
    elif mode == "midpoint_clicker":
        out[mask] = (K - 1) // 2
    elif mode == "contrarian_flip":
        out[mask] = (K - 1) - out[mask]
    else:
        raise ValueError(f"Unknown corruption mode: {mode}")
    return out


def self_uncertainty_vec(q: np.ndarray) -> np.ndarray:
    """Bayes self-expected ordinal nRPS uncertainty: mean_{c<K-1} F_c(q) (1 - F_c(q))."""
    fq = np.cumsum(q, axis=-1)[..., :-1]
    return np.mean(fq * (1.0 - fq), axis=-1)


def selective_portfolio_risks(
    rps_item: np.ndarray,
    oracle_item: np.ndarray,
    u_item: np.ndarray,
    alphas: tuple[float, ...] = ESCALATION_ALPHAS,
) -> tuple[dict[float, float], float]:
    """Escalate top floor(alpha * M) highest-uncertainty items to oracle human consensus p*_i."""
    M = len(rps_item)
    order = np.argsort(-u_item, kind="mergesort")
    r_ord = rps_item[order]
    o_ord = oracle_item[order]
    total_r = float(np.sum(rps_item))
    cum_saved = np.concatenate(([0.0], np.cumsum(r_ord - o_ord)))
    by_a = {}
    for a in alphas:
        k = int(np.floor(a * M))
        by_a[a] = float((total_r - cum_saved[k]) / float(M))
    aurc = float(np.mean(list(by_a.values())))
    return by_a, aurc


def _eval_one_pool(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    Fq_all = np.cumsum(Q, axis=-1)[..., :-1]
    Fh_all = np.cumsum(H, axis=-1)[..., :-1]
    rps_single = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)  # (J, N)
    oracle_item_all = self_uncertainty_vec(H)  # E_{H_i}[nRPS(H_i, Y)] = mean_c F_c(H_i)(1 - F_c(H_i))
    u_single = np.stack([self_uncertainty_vec(Q[j]) for j in range(J)], axis=0)  # (J, N)

    def eval_mix_item_rps_and_u(w: np.ndarray, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        fmix = np.tensordot(w, Fq_all[:, idx, :], axes=([0], [0]))  # (M, K-1)
        fh = Fh_all[idx]
        rps_i = np.mean(fmix * fmix - 2.0 * fmix * fh + fh, axis=-1)
        u_i = np.mean(fmix * (1.0 - fmix), axis=-1)
        return rps_i, u_i

    seed = 202612300 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    # Part A accumulators: (mode, eta) -> metric -> list of rep means
    a_metrics = ("top1_pr_vs_sp", "top1_pr_vs_pe", "shrink_vs_sp")
    rep_a = {(m, e): {k: [] for k in a_metrics} for m in CORRUPT_MODES for e in ETAS}

    # Part B accumulators (clean validation labels)
    b_metrics = (
        "aurc_pr_vs_sp",
        "aurc_pr_vs_pe",
        "aurc_simplex_vs_sp",
        "esc20_pr_vs_sp",
        "esc20_pr_vs_pe",
        "esc20_simplex_vs_sp",
        "esc20_urps_vs_random_within_pr",
    )
    rep_b = {k: [] for k in b_metrics}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_a = {(m, e): {k: [] for k in a_metrics} for m in CORRUPT_MODES for e in ETAS}
        sp_b = {k: [] for k in b_metrics}

        for _ in range(splits):
            perm = list(rng.permutation(u_draw))
            half = len(perm) // 2
            val_cl, test_cl = perm[:half], perm[half:]
            assert not (set(val_cl) & set(test_cl))
            val_pool = np.array([i for c in val_cl for i in cl_to_idx[c]], dtype=np.int64)
            test_idx = np.concatenate([np.repeat(cl_to_idx[c], mult[c]) for c in test_cl])
            if len(val_pool) < 25:
                continue
            n_use = min(n_budget, len(val_pool))
            vi = rng.choice(val_pool, size=n_use, replace=False)
            assert not (set(clusters[vi].tolist()) & set(clusters[test_idx].tolist()))

            y_clean = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            Q_v = Q[:, vi, :]
            mu_v = mu_Q[:, vi]

            # Common clean test base-rate denominator across all eta (no denominator drift under corruption)
            base_test_p = E116.floor_renorm(H[test_idx].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_test_p, H[test_idx].shape), H[test_idx])))
            test_r_mean = rps_single[:, test_idx].mean(axis=1)
            oracle_t = oracle_item_all[test_idx]

            # Part B on clean validation labels
            h_clean_oh = np.eye(K, dtype=np.float64)[y_clean]
            y_clean_f = y_clean.astype(np.float64)
            r_clean = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_clean_oh))) for j in range(J)])
            sp_clean = np.array([E116.spearman_1d(mu_v[j], y_clean_f) for j in range(J)])
            pe_clean = np.array([E116.pearson_1d(mu_v[j], y_clean_f) for j in range(J)])
            j_pr0 = E116.pick_max(-r_clean, rng)
            j_sp0 = E116.pick_max(sp_clean, rng)
            j_pe0 = E116.pick_max(pe_clean, rng)
            w_qp0 = E119.solve_simplex_rps(Q_v, h_clean_oh)
            rps_qp0, u_qp0 = eval_mix_item_rps_and_u(w_qp0, test_idx)

            by_pr, aurc_pr = selective_portfolio_risks(rps_single[j_pr0, test_idx], oracle_t, u_single[j_pr0, test_idx])
            by_sp, aurc_sp = selective_portfolio_risks(rps_single[j_sp0, test_idx], oracle_t, u_single[j_sp0, test_idx])
            by_pe, aurc_pe = selective_portfolio_risks(rps_single[j_pe0, test_idx], oracle_t, u_single[j_pe0, test_idx])
            by_qp, aurc_qp = selective_portfolio_risks(rps_qp0, oracle_t, u_qp0)

            rand20_pr = float(0.80 * test_r_mean[j_pr0] + 0.20 * float(np.mean(oracle_t)))
            sp_b["aurc_pr_vs_sp"].append(100.0 * (aurc_sp - aurc_pr) / base_test_rps)
            sp_b["aurc_pr_vs_pe"].append(100.0 * (aurc_pe - aurc_pr) / base_test_rps)
            sp_b["aurc_simplex_vs_sp"].append(100.0 * (aurc_sp - aurc_qp) / base_test_rps)
            sp_b["esc20_pr_vs_sp"].append(100.0 * (by_sp[0.20] - by_pr[0.20]) / base_test_rps)
            sp_b["esc20_pr_vs_pe"].append(100.0 * (by_pe[0.20] - by_pr[0.20]) / base_test_rps)
            sp_b["esc20_simplex_vs_sp"].append(100.0 * (by_sp[0.20] - by_qp[0.20]) / base_test_rps)
            sp_b["esc20_urps_vs_random_within_pr"].append(100.0 * (rand20_pr - by_pr[0.20]) / base_test_rps)

            # Part A across corruption modes & rates
            gamma = min(0.5, 10.0 / float(n_use))
            for mode in CORRUPT_MODES:
                for eta in ETAS:
                    if eta == 0.0:
                        j_pr, j_sp, j_pe = j_pr0, j_sp0, j_pe0
                        w_qp = w_qp0
                    else:
                        y_c = corrupt_votes(y_clean, K, eta, mode, rng)
                        h_c_oh = np.eye(K, dtype=np.float64)[y_c]
                        y_c_f = y_c.astype(np.float64)
                        r_c = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_c_oh))) for j in range(J)])
                        sp_c = np.array([E116.spearman_1d(mu_v[j], y_c_f) for j in range(J)])
                        pe_c = np.array([E116.pearson_1d(mu_v[j], y_c_f) for j in range(J)])
                        j_pr = E116.pick_max(-r_c, rng)
                        j_sp = E116.pick_max(sp_c, rng)
                        j_pe = E116.pick_max(pe_c, rng)
                        w_qp = E119.solve_simplex_rps(Q_v, h_c_oh)
                    e1 = np.zeros(J, dtype=np.float64)
                    e1[j_pr] = 1.0
                    w_shr = (1.0 - gamma) * w_qp + gamma * e1
                    r_shr_i, _ = eval_mix_item_rps_and_u(w_shr, test_idx)
                    r_shr = float(np.mean(r_shr_i))

                    sp_a[(mode, eta)]["top1_pr_vs_sp"].append(100.0 * (test_r_mean[j_sp] - test_r_mean[j_pr]) / base_test_rps)
                    sp_a[(mode, eta)]["top1_pr_vs_pe"].append(100.0 * (test_r_mean[j_pe] - test_r_mean[j_pr]) / base_test_rps)
                    sp_a[(mode, eta)]["shrink_vs_sp"].append(100.0 * (test_r_mean[j_sp] - r_shr) / base_test_rps)

        if sp_b["aurc_pr_vs_sp"]:
            for k in b_metrics:
                rep_b[k].append(float(np.mean(sp_b[k])))
            for key in rep_a:
                for k in a_metrics:
                    rep_a[key][k].append(float(np.mean(sp_a[key][k])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "J": J,
        "N": N,
        "part_a": {
            mode: {f"{eta:.2f}": {k: E118._summ_reps(rep_a[(mode, eta)][k]) for k in a_metrics} for eta in ETAS}
            for mode in CORRUPT_MODES
        },
        "part_b": {k: E118._summ_reps(rep_b[k]) for k in b_metrics},
    }


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    all_pools = E118.load_all_local_pools_with_117()
    pools_by_name = {p["name"]: p for p in all_pools}
    primary7 = [pools_by_name[n] for n in sorted(PRIMARY_7_NAMES) if n in pools_by_name]

    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
        per_pool = list(ex.map(_eval_one_pool, [(ds, 100, 80, 5) for ds in primary7]))

    a_metrics = ("top1_pr_vs_sp", "top1_pr_vs_pe", "shrink_vs_sp")
    summary_a = {}
    for mode in CORRUPT_MODES:
        summary_a[mode] = {}
        for eta in ETAS:
            se = f"{eta:.2f}"
            summary_a[mode][se] = {}
            for k in a_metrics:
                means = [r["part_a"][mode][se][k]["mean"] for r in per_pool]
                fr = [r["part_a"][mode][se][k]["mean"] for r in per_pool if r["pool_type"] == "frontier"]
                summary_a[mode][se][k] = {
                    "mean": float(np.mean(means)),
                    "median": float(np.median(means)),
                    "frontier3_mean": float(np.mean(fr)),
                    "n_pos": int(sum(1 for x in means if x > 0.0)),
                    "n_ci_above_0": int(sum(1 for r in per_pool if r["part_a"][mode][se][k]["lo"] > 0.0)),
                    "n_ci_below_0": int(sum(1 for r in per_pool if r["part_a"][mode][se][k]["hi"] < 0.0)),
                }

    b_metrics = (
        "aurc_pr_vs_sp",
        "aurc_pr_vs_pe",
        "aurc_simplex_vs_sp",
        "esc20_pr_vs_sp",
        "esc20_pr_vs_pe",
        "esc20_simplex_vs_sp",
        "esc20_urps_vs_random_within_pr",
    )
    summary_b = {}
    for k in b_metrics:
        means = [r["part_b"][k]["mean"] for r in per_pool]
        fr = [r["part_b"][k]["mean"] for r in per_pool if r["pool_type"] == "frontier"]
        summary_b[k] = {
            "mean": float(np.mean(means)),
            "median": float(np.median(means)),
            "frontier3_mean": float(np.mean(fr)),
            "n_pos": int(sum(1 for x in means if x > 0.0)),
            "n_ci_above_0": int(sum(1 for r in per_pool if r["part_b"][k]["lo"] > 0.0)),
            "n_ci_below_0": int(sum(1 for r in per_pool if r["part_b"][k]["hi"] < 0.0)),
        }

    res = {
        "experiment": "123_adversarial_rater_corruption_breakdown_and_uncertainty_selective_escalation_aurc",
        "n_pools": len(per_pool),
        "n_budget": 100,
        "reps": 80,
        "splits": 5,
        "denominator": "clean_test_base_rate_nrps",
        "part_a_summary": summary_a,
        "part_b_summary": summary_b,
        "per_pool": per_pool,
    }
    out_p = RESULTS_DIR / "exp123_results.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print("=== EXP 123A: Crowd Rater-Corruption Breakdown (7 primary corpora, n=100, 80x5) ===")
    for mode in CORRUPT_MODES:
        print(f"  Mode: {mode}")
        for eta in ETAS:
            se = f"{eta:.2f}"
            vsp = summary_a[mode][se]["top1_pr_vs_sp"]
            vpe = summary_a[mode][se]["top1_pr_vs_pe"]
            vsh = summary_a[mode][se]["shrink_vs_sp"]
            print(f"    eta={se}: Pr-vs-Sp={vsp['mean']:+6.2f} (med={vsp['median']:+5.2f}, Fr3={vsp['frontier3_mean']:+5.2f}, pos={vsp['n_pos']}/7, CI<0={vsp['n_ci_below_0']}) | Pr-vs-Pe={vpe['mean']:+6.2f} (CI<0={vpe['n_ci_below_0']}) | Shrink-vs-Sp={vsh['mean']:+6.2f} (CI<0={vsh['n_ci_below_0']})")

    print("=== EXP 123B: Uncertainty-Gated Human Escalation / Selective AURC (7 primary corpora) ===")
    for k in b_metrics:
        v = summary_b[k]
        print(f"  {k:32s}: mean={v['mean']:+6.2f}, med={v['median']:+6.2f}, Fr3={v['frontier3_mean']:+5.2f}, pos={v['n_pos']}/7, CI>0={v['n_ci_above_0']}, CI<0={v['n_ci_below_0']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
