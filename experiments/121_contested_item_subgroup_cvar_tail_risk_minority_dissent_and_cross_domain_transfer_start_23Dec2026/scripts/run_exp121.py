#!/usr/bin/env python3
"""Exp 121: Contested-Item Subgroup Regret, CVaR_0.20 Tail Risk, Minority-Dissent Brier, and OOD Transfer."""
from __future__ import annotations

import json
import math
import os
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

EXP121_DIR = Path(__file__).resolve().parents[1]
REPO = EXP121_DIR.parents[1]
RESULTS_DIR = EXP121_DIR / "results"

EXP116_SCRIPTS = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts"
EXP118_SCRIPTS = REPO / "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts"
sys.path.insert(0, str(EXP116_SCRIPTS))
sys.path.insert(0, str(EXP118_SCRIPTS))
import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402

PRIMARY_7_NAMES = {
    "exp94_humicroedit",
    "exp94_sbic_offensive",
    "exp94_dynasent_r1",
    "exp94_dynasent_r2",
    "exp112b_helpsteer2_f6",
    "exp113a_frank_f6",
    "exp117_helpsteer3_f6",
}

EVENT_CLASSES = {
    "exp94_humicroedit": [2, 3],       # funny
    "exp94_sbic_offensive": [1, 2],    # offensive / intent
    "exp94_dynasent_r1": [0, 2],       # non-neutral polarity
    "exp94_dynasent_r2": [0, 2],       # non-neutral polarity
    "exp112b_helpsteer2_f6": [0, 1],   # low helpfulness
    "exp113a_frank_f6": [0],           # non-factual
    "exp117_helpsteer3_f6": [0, 1, 2], # side-A preferred
}


def cvar_tail(losses: np.ndarray, alpha: float = 0.20) -> float:
    """Mean of the worst alpha fraction (upper tail) of per-item losses."""
    arr = np.sort(np.asarray(losses, dtype=np.float64))
    k = max(1, int(math.ceil(alpha * len(arr))))
    return float(np.mean(arr[-k:]))


def event_brier(q_ev: np.ndarray, h_ev: np.ndarray) -> float:
    """Expected binary Brier score for event probability q_ev vs empirical human fraction h_ev."""
    return float(np.mean(q_ev * q_ev - 2.0 * q_ev * h_ev + h_ev))


def _eval_part_a_one(args: tuple[dict, int, int, int]) -> dict:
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

    unanimous_mask = np.max(H, axis=-1) > 1.0 - 1e-9
    contested_mask = ~unanimous_mask
    ev_cols = EVENT_CLASSES[ds["name"]]
    h_ev_all = H[:, ev_cols].sum(axis=-1)  # (N,)
    q_ev_all = Q[:, :, ev_cols].sum(axis=-1)  # (J, N)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)  # (J, N)
    seed = 202612100 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    keys = [
        "unanimous_sp", "unanimous_pe",
        "contested_sp", "contested_pe",
        "cvar20_sp", "cvar20_pe",
        "event_brier_sp", "event_brier_pe",
    ]
    rep_vals = {k: [] for k in keys}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_vals = {k: [] for k in keys}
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

            y_val = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_val_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)

            r_val = np.array([float(np.mean(E116.rps_vec(Q[j, vi], h_val_oh))) for j in range(J)])
            sp_val = np.array([E116.spearman_1d(mu_Q[j, vi], y_f) for j in range(J)])
            pe_val = np.array([E116.pearson_1d(mu_Q[j, vi], y_f) for j in range(J)])
            j_pr = E116.pick_max(-r_val, rng)
            j_sp = E116.pick_max(sp_val, rng)
            j_pe = E116.pick_max(pe_val, rng)

            base_p = E116.floor_renorm(H[val_pool].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))

            u_idx = test_idx[unanimous_mask[test_idx]]
            c_idx = test_idx[contested_mask[test_idx]]

            if len(u_idx) >= 5:
                ru = rps_all[:, u_idx].mean(axis=1)
                sp_vals["unanimous_sp"].append(100.0 * (ru[j_sp] - ru[j_pr]) / base_test_rps)
                sp_vals["unanimous_pe"].append(100.0 * (ru[j_pe] - ru[j_pr]) / base_test_rps)
            if len(c_idx) >= 5:
                rc = rps_all[:, c_idx].mean(axis=1)
                sp_vals["contested_sp"].append(100.0 * (rc[j_sp] - rc[j_pr]) / base_test_rps)
                sp_vals["contested_pe"].append(100.0 * (rc[j_pe] - rc[j_pr]) / base_test_rps)

            cv_pr = cvar_tail(rps_all[j_pr, test_idx], 0.20)
            cv_sp = cvar_tail(rps_all[j_sp, test_idx], 0.20)
            cv_pe = cvar_tail(rps_all[j_pe, test_idx], 0.20)
            sp_vals["cvar20_sp"].append(100.0 * (cv_sp - cv_pr) / base_test_rps)
            sp_vals["cvar20_pe"].append(100.0 * (cv_pe - cv_pr) / base_test_rps)

            base_ev = float(np.mean(h_ev_all[val_pool]))
            base_ev_brier = max(event_brier(np.full(len(test_idx), base_ev), h_ev_all[test_idx]), 1e-6)
            eb_pr = event_brier(q_ev_all[j_pr, test_idx], h_ev_all[test_idx])
            eb_sp = event_brier(q_ev_all[j_sp, test_idx], h_ev_all[test_idx])
            eb_pe = event_brier(q_ev_all[j_pe, test_idx], h_ev_all[test_idx])
            sp_vals["event_brier_sp"].append(100.0 * (eb_sp - eb_pr) / base_ev_brier)
            sp_vals["event_brier_pe"].append(100.0 * (eb_pe - eb_pr) / base_ev_brier)

        for k in keys:
            if sp_vals[k]:
                rep_vals[k].append(float(np.mean(sp_vals[k])))

    row = {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "N": N,
        "frac_contested": float(np.mean(contested_mask)),
    }
    for k in keys:
        row[k] = E118._summ_reps(rep_vals[k]) if rep_vals[k] else {"mean": math.nan, "sd": math.nan, "lo": math.nan, "hi": math.nan}
    return row


def _eval_ood_pair(
    name: str,
    Q_src: np.ndarray,
    H_src: np.ndarray,
    Q_tgt: np.ndarray,
    H_tgt: np.ndarray,
    K: int,
    n_budget: int = 100,
    reps: int = 80,
    splits: int = 5,
    seed: int = 202612150,
    c_src: np.ndarray | None = None,
    c_tgt: np.ndarray | None = None,
) -> dict:
    """Strictly zero-target-label OOD selection with outer cluster-bootstrap CIs (reps x splits)."""
    J, n_src, _ = Q_src.shape
    n_tgt = Q_tgt.shape[1]
    vals = np.arange(K, dtype=np.float64)
    mu_src_all = np.einsum("jnk,k->jn", Q_src, vals)
    rps_tgt_item = np.stack([E116.rps_vec(Q_tgt[j], H_tgt) for j in range(J)], axis=0)  # (J, n_tgt)

    c_src = np.arange(n_src, dtype=np.int64) if c_src is None else np.asarray(c_src)
    c_tgt = np.arange(n_tgt, dtype=np.int64) if c_tgt is None else np.asarray(c_tgt)
    u_src_c = np.unique(c_src)
    u_tgt_c = np.unique(c_tgt)
    src_c2i = {c: np.where(c_src == c)[0] for c in u_src_c}
    tgt_c2i = {c: np.where(c_tgt == c)[0] for c in u_tgt_c}

    rng = np.random.default_rng(seed)
    n_use = min(n_budget, n_src)
    rep_sp, rep_pe = [], []
    for _ in range(reps):
        boot_sc = rng.choice(u_src_c, size=len(u_src_c), replace=True)
        boot_tc = rng.choice(u_tgt_c, size=len(u_tgt_c), replace=True)
        s_idx = np.concatenate([src_c2i[c] for c in boot_sc])
        t_idx = np.concatenate([tgt_c2i[c] for c in boot_tc])

        rps_tgt_b = rps_tgt_item[:, t_idx].mean(axis=1)
        base_src_b = E116.floor_renorm(H_src[s_idx].mean(axis=0))
        base_tgt_rps_b = float(np.mean(E116.rps_vec(np.broadcast_to(base_src_b, H_tgt[t_idx].shape), H_tgt[t_idx])))

        n_draw = min(n_budget, len(s_idx))
        g_sp_s, g_pe_s = [], []
        for _ in range(splits):
            vi = s_idx[rng.choice(len(s_idx), size=n_draw, replace=False)]
            y_val = np.array([rng.choice(K, p=H_src[i]) for i in vi], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)
            r_val = np.array([float(np.mean(E116.rps_vec(Q_src[j, vi], h_oh))) for j in range(J)])
            sp_val = np.array([E116.spearman_1d(mu_src_all[j, vi], y_f) for j in range(J)])
            pe_val = np.array([E116.pearson_1d(mu_src_all[j, vi], y_f) for j in range(J)])
            j_pr = E116.pick_max(-r_val, rng)
            j_sp = E116.pick_max(sp_val, rng)
            j_pe = E116.pick_max(pe_val, rng)
            g_sp_s.append(100.0 * (rps_tgt_b[j_sp] - rps_tgt_b[j_pr]) / base_tgt_rps_b)
            g_pe_s.append(100.0 * (rps_tgt_b[j_pe] - rps_tgt_b[j_pr]) / base_tgt_rps_b)
        rep_sp.append(float(np.mean(g_sp_s)))
        rep_pe.append(float(np.mean(g_pe_s)))

    return {
        "transfer": name,
        "n_source": int(n_src),
        "n_target": int(n_tgt),
        "n_used": int(n_use),
        "reps": int(reps),
        "splits": int(splits),
        "vs_spearman_sp": E118._summ_reps(rep_sp),
        "vs_pearson_sp": E118._summ_reps(rep_pe),
    }


def run_part_b_ood(pools_by_name: dict[str, dict]) -> list[dict]:
    out = []
    # 1. DynaSent R1 <-> R2 (same 7 OW judges, completely distinct rounds)
    r1, r2 = pools_by_name["exp94_dynasent_r1"], pools_by_name["exp94_dynasent_r2"]
    out.append(_eval_ood_pair("DynaSent OW7: R1 -> R2 (adversarial)", r1["Q"], r1["H"], r2["Q"], r2["H"], 3, seed=202612151, c_src=r1["clusters"], c_tgt=r2["clusters"]))
    out.append(_eval_ood_pair("DynaSent OW7: R2 -> R1 (natural)", r2["Q"], r2["H"], r1["Q"], r1["H"], 3, seed=202612152, c_src=r2["clusters"], c_tgt=r1["clusters"]))

    # 2. HelpSteer3-Preference: leave-one-domain-out & position-swap transfer
    hs3 = pools_by_name["exp117_helpsteer3_f6"]
    m117 = json.loads(
        (REPO / "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/manifest/exp117_sample_manifest.json")
        .read_text(encoding="utf-8")
    )
    domains = np.array([str(t.get("domain", "unknown")) for t in m117["tasks"]])
    swaps = np.array([bool(t.get("swap", False)) for t in m117["tasks"]])
    c117 = np.asarray(hs3["clusters"])
    for idx_d, dom in enumerate(sorted(set(domains.tolist()))):
        tm = domains == dom
        sm = ~tm
        if int(np.sum(tm)) >= 30 and int(np.sum(sm)) >= 100:
            out.append(_eval_ood_pair(
                f"HelpSteer3 F6: leave-{dom}-out",
                hs3["Q"][:, sm, :], hs3["H"][sm],
                hs3["Q"][:, tm, :], hs3["H"][tm],
                7, seed=202612160 + idx_d, c_src=c117[sm], c_tgt=c117[tm],
            ))
    out.append(_eval_ood_pair(
        "HelpSteer3 F6: swap=False -> swap=True",
        hs3["Q"][:, ~swaps, :], hs3["H"][~swaps],
        hs3["Q"][:, swaps, :], hs3["H"][swaps],
        7, seed=202612170, c_src=c117[~swaps], c_tgt=c117[swaps],
    ))
    out.append(_eval_ood_pair(
        "HelpSteer3 F6: swap=True -> swap=False",
        hs3["Q"][:, swaps, :], hs3["H"][swaps],
        hs3["Q"][:, ~swaps, :], hs3["H"][~swaps],
        7, seed=202612171, c_src=c117[swaps], c_tgt=c117[~swaps],
    ))
    return out


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    all_pools = E118.load_all_local_pools_with_117()
    pools_by_name = {p["name"]: p for p in all_pools}
    primary7 = [pools_by_name[n] for n in sorted(PRIMARY_7_NAMES) if n in pools_by_name]

    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
        part_a = list(ex.map(_eval_part_a_one, [(ds, 100, 80, 5) for ds in primary7]))

    part_b = run_part_b_ood(pools_by_name)

    keys = [
        "unanimous_sp", "unanimous_pe",
        "contested_sp", "contested_pe",
        "cvar20_sp", "cvar20_pe",
        "event_brier_sp", "event_brier_pe",
    ]
    summary_a = {}
    for k in keys:
        vals = [r[k]["mean"] for r in part_a if math.isfinite(r[k]["mean"])]
        summary_a[k] = {
            "n_pools": len(vals),
            "mean": float(np.mean(vals)),
            "median": float(np.median(vals)),
            "n_pos": int(sum(1 for x in vals if x > 0.0)),
            "n_ci_above_0": int(sum(1 for r in part_a if math.isfinite(r[k]["lo"]) and r[k]["lo"] > 0.0)),
            "n_ci_below_0": int(sum(1 for r in part_a if math.isfinite(r[k]["hi"]) and r[k]["hi"] < 0.0)),
        }

    summary_b = {
        "n_transfers": len(part_b),
        "sp_mean": float(np.mean([r["vs_spearman_sp"]["mean"] for r in part_b])),
        "pe_mean": float(np.mean([r["vs_pearson_sp"]["mean"] for r in part_b])),
        "sp_n_pos": int(sum(1 for r in part_b if r["vs_spearman_sp"]["mean"] > 0.0)),
        "pe_n_pos": int(sum(1 for r in part_b if r["vs_pearson_sp"]["mean"] > 0.0)),
        "sp_n_ci_below_0": int(sum(1 for r in part_b if r["vs_spearman_sp"]["hi"] < 0.0)),
        "pe_n_ci_below_0": int(sum(1 for r in part_b if r["vs_pearson_sp"]["hi"] < 0.0)),
    }

    res = {
        "experiment": "121_contested_item_subgroup_cvar_tail_risk_minority_dissent_and_cross_domain_transfer",
        "part_a_summary": summary_a,
        "part_a_per_pool": part_a,
        "part_b_summary": summary_b,
        "part_b_transfers": part_b,
    }
    out_p = RESULTS_DIR / "exp121_results.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print("=== EXP 121 PART A: Contested vs Unanimous, CVaR_0.20 Tail, & Minority-Dissent Brier (7 multi-rater pools) ===")
    for k, v in summary_a.items():
        print(f"  {k:16s}: mean={v['mean']:+6.2f} sp, med={v['median']:+6.2f}, pos={v['n_pos']}/{v['n_pools']}, CI>0={v['n_ci_above_0']}, CI<0={v['n_ci_below_0']}")
    print("=== EXP 121 PART B: Zero-Target-Label OOD Domain/System/Swap Selection Transfer ===")
    print(f"  Overall ({summary_b['n_transfers']} transfers): Sp mean={summary_b['sp_mean']:+.2f} ({summary_b['sp_n_pos']}/{summary_b['n_transfers']} pos, {summary_b['sp_n_ci_below_0']} CI<0) | Pe mean={summary_b['pe_mean']:+.2f} ({summary_b['pe_n_pos']}/{summary_b['n_transfers']} pos, {summary_b['pe_n_ci_below_0']} CI<0)")
    for r in part_b:
        print(f"  {r['transfer']:50s}: Sp={r['vs_spearman_sp']['mean']:+6.2f} [{r['vs_spearman_sp']['lo']:+5.2f},{r['vs_spearman_sp']['hi']:+5.2f}] | Pe={r['vs_pearson_sp']['mean']:+6.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
