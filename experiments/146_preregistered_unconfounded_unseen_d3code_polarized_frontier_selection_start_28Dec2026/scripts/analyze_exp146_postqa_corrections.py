#!/usr/bin/env python3
"""Post-QA Amendment 01 for Exp 146 (12-28-2026) — does NOT modify frozen analyze_exp146.py.

Addresses every verified finding from Round 22 opposite-family Codex QA (commit 8069494):
  - B1: Repairs the NumPy fancy-indexing axis bug in Policy 4 (60/40 split: gv_grid_sq[j60][:, fit_idx])
        and evaluates BOTH the original Exp 146 63-map grid and the exact Exp 145 63-map grid.
  - B2: Computes fixed-split item-clustered paired bootstrap 95% CIs (10,000 resamples on split 0's
        150 held-out test items) to clearly separate fixed-split inference from multi-split stability.
  - M1: Completes all 1,000 x 5 = 5,000 rater-disjoint draws and adds Pr+2p on 100 x 5 recalibration draws.
  - M2: Audits duplicate forecast rows (1,891 total lines across 1,800 pairs) and runs last-valid sensitivity.
  - M3: Reports exact nRPS vs MSE draw-level disagreement count out of 5,000 draws.
  - M4: Applies the actual Exp 116 locked 1-feature linear coefficients alongside direct 5-fold OOF.
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.stats import norm

EXP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP_DIR / "scripts"))
import analyze_exp146 as mod

RESULTS_OUT = EXP_DIR / "results/exp146_postqa_corrections.json"

# Exact Exp 145 63-map grid (from experiments/145_.../scripts/run_exp145.py)
EXP145_SLOPES = np.array([0.15, 0.35, 0.6, 1.0, 1.5, 2.2, 3.5], dtype=np.float64)
EXP145_SHIFTS = np.array([-2.0, -1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0], dtype=np.float64)
EXP145_GRID = [(float(a), float(d)) for a in EXP145_SLOPES for d in EXP145_SHIFTS]
assert len(EXP145_GRID) == 63


def load_forecasts(items: list[dict], prefer_last: bool = False) -> tuple[list[str], np.ndarray, dict]:
    judge_files = sorted((EXP_DIR / "forecasts").glob("*.jsonl"))
    usable, Q_list = [], []
    audit = {"total_jsonl_rows": 0, "per_judge_rows": {}, "per_judge_duplicates": {}, "per_judge_differing_duplicates": {}}
    N = len(items)
    for jf in judge_files:
        jname = jf.stem
        rows = [json.loads(line) for line in jf.read_text(encoding="utf-8").splitlines() if line.strip()]
        audit["total_jsonl_rows"] += len(rows)
        audit["per_judge_rows"][jname] = len(rows)
        by_id: dict[str, list[dict]] = collections.defaultdict(list)
        for r in rows:
            by_id[r["item_id"]].append(r)
        dups = sum(len(v) - 1 for v in by_id.values() if len(v) > 1)
        diff_dups = sum(1 for v in by_id.values() if len(v) > 1 and len({tuple(x["p"]) for x in v if x.get("valid")}) > 1)
        audit["per_judge_duplicates"][jname] = dups
        audit["per_judge_differing_duplicates"][jname] = diff_dups

        chosen: dict[str, dict] = {}
        for r in rows:
            iid = r["item_id"]
            if prefer_last:
                if r.get("valid") or iid not in chosen:
                    chosen[iid] = r
            else:
                if iid not in chosen or (r.get("valid") and not chosen[iid].get("valid")):
                    chosen[iid] = r
        mat = np.zeros((N, mod.K), dtype=np.float64)
        valid_cnt = 0
        for i, it in enumerate(items):
            rec = chosen.get(it["item_id"])
            if rec and rec.get("valid") and isinstance(rec.get("p"), list) and len(rec["p"]) == mod.K:
                valid_cnt += 1
                mat[i] = mod.floor_renorm(np.array(rec["p"], dtype=np.float64))
            else:
                mat[i] = np.full(mod.K, 1.0 / mod.K)
        if valid_cnt / float(N) >= 0.95:
            usable.append(jname)
            Q_list.append(mat)
    return usable, np.stack(Q_list, axis=0), audit


def run_margin_gate_corrected(Q: np.ndarray, H: np.ndarray, votes_list: list[np.ndarray], grid: list[tuple[float, float]], slopes: np.ndarray, shifts: np.ndarray) -> dict:
    J, N, K = Q.shape
    Z_all = mod.cdf_logits(Q)
    H_cdf = mod.cdf_from_pmf(H)
    u_all = mod.self_uncertainty_rps(H)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    z_bonf = float(norm.ppf(1.0 - 0.05 / J))

    grid_cdfs = np.empty((J, len(grid), N, K - 1), dtype=np.float64)
    for m_idx, (a_m, d_m) in enumerate(grid):
        grid_cdfs[:, m_idx] = np.maximum.accumulate(mod.sigmoid(a_m * Z_all + d_m), axis=-1)
    grid_item_loss = np.mean((grid_cdfs - H_cdf[None, None, :, :]) ** 2, axis=-1) + u_all[None, None, :]

    # Replay exact same split/draw RNG sequence for first 100 splits x 5 draws
    rng = np.random.default_rng(mod.SEED + 145)
    al_s, z_s, m_s, s60_s = [], [], [], []
    dep_z, dep_m, dep_60, bnd_h, bad_z, bad_m, bad_60 = [], [], [], [], [], [], []
    for _ in range(100):
        perm = rng.permutation(N)
        val_pool = perm[:150]
        tst_idx = perm[150:]
        H_t_cdf = H_cdf[tst_idx]
        u_t = u_all[tst_idx]
        da, dz, dm, d60 = [], [], [], []
        for _ in range(mod.N_DRAWS):
            vi = rng.choice(val_pool, size=100, replace=False)
            y_v = np.array([votes_list[i][rng.integers(0, len(votes_list[i]))] for i in vi], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            const_v = mod.floor_renorm(h_oh.mean(axis=0))
            const_t_loss = float(np.mean(np.mean((mod.cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t))

            gv_grid_sq = np.mean((grid_cdfs[:, :, vi, :] - g_v[None, None, :, :]) ** 2, axis=-1)  # (J, 63, 100)
            fids5 = np.arange(100) % 5
            oof_loss_j = np.zeros((J, 100), dtype=np.float64)
            oof_const = np.zeros(100, dtype=np.float64)
            for f in range(5):
                tr = fids5 != f
                va = ~tr
                best_m_j = np.argmin(np.mean(gv_grid_sq[:, :, tr], axis=-1), axis=1)
                for j in range(J):
                    oof_loss_j[j, va] = gv_grid_sq[j, best_m_j[j], va]
                c_tr = mod.floor_renorm(h_oh[tr].mean(axis=0))
                oof_const[va] = np.mean((mod.cdf_from_pmf(c_tr)[None, :] - g_v[va]) ** 2, axis=-1)
            j_win = int(np.argmin(np.mean(oof_loss_j, axis=1)))
            m_refit = int(np.argmin(np.mean(gv_grid_sq[j_win], axis=-1)))
            a_ref, d_ref = grid[m_refit]
            bnd_h.append(1.0 if (a_ref in (slopes[0], slopes[-1]) or d_ref in (shifts[0], shifts[-1])) else 0.0)
            l_win_t = float(np.mean(grid_item_loss[j_win, m_refit, tst_idx]))

            da.append(100.0 * (const_t_loss - l_win_t) / const_t_loss)
            diffs_oof = oof_const - oof_loss_j[j_win]
            mean_gain_oof = float(np.mean(diffs_oof))
            se_oof = float(np.std(diffs_oof, ddof=1) / math.sqrt(100.0))

            use_z = mean_gain_oof > 1e-12
            dep_z.append(1.0 if use_z else 0.0)
            if use_z:
                bad_z.append(1.0 if l_win_t > const_t_loss else 0.0)
            dz.append(100.0 * (const_t_loss - (l_win_t if use_z else const_t_loss)) / const_t_loss)

            use_m = mean_gain_oof > (z_bonf * se_oof)
            dep_m.append(1.0 if use_m else 0.0)
            if use_m:
                bad_m.append(1.0 if l_win_t > const_t_loss else 0.0)
            dm.append(100.0 * (const_t_loss - (l_win_t if use_m else const_t_loss)) / const_t_loss)

            # CORRECTED Policy 4 (60/40 split): use slice gv_grid_sq[j60][:, fit_idx] with shape (63, 60)!
            fit_idx = np.arange(60)
            acc_idx = np.arange(60, 100)
            fids60 = np.arange(60) % 5
            oof60 = np.zeros((J, 60), dtype=np.float64)
            for f in range(5):
                tr = fids60 != f
                va = ~tr
                bm60 = np.argmin(np.mean(gv_grid_sq[:, :, fit_idx[tr]], axis=-1), axis=1)
                for j in range(J):
                    oof60[j, va] = gv_grid_sq[j, bm60[j], fit_idx[va]]
            j60 = int(np.argmin(np.mean(oof60, axis=1)))
            sub_60 = gv_grid_sq[j60][:, fit_idx]
            assert sub_60.shape == (len(grid), 60), f"Bad shape {sub_60.shape}"
            m60 = int(np.argmin(np.mean(sub_60, axis=1)))
            c60 = mod.floor_renorm(h_oh[fit_idx].mean(axis=0))
            acc_j = float(np.mean(gv_grid_sq[j60, m60, acc_idx]))
            acc_c = float(np.mean((mod.cdf_from_pmf(c60)[None, :] - g_v[acc_idx]) ** 2))
            use_60 = acc_j < acc_c - 1e-12
            dep_60.append(1.0 if use_60 else 0.0)
            l60_t = float(np.mean(grid_item_loss[j60, m60, tst_idx]))
            if use_60:
                bad_60.append(1.0 if l60_t > const_t_loss else 0.0)
            d60.append(100.0 * (const_t_loss - (l60_t if use_60 else const_t_loss)) / const_t_loss)

        al_s.append(float(np.mean(da)))
        z_s.append(float(np.mean(dz)))
        m_s.append(float(np.mean(dm)))
        s60_s.append(float(np.mean(d60)))

    m_arr, z_arr, s60_arr = np.array(m_s), np.array(z_s), np.array(s60_s)
    return {
        "always_sp": mod.summarize_unconditional(al_s),
        "zero_margin_cv_sp": mod.summarize_unconditional(z_s),
        "cluster_se_margin_sp": mod.summarize_unconditional(m_s),
        "split_60_40_corrected_sp": mod.summarize_unconditional(s60_s),
        "margin_minus_zero_sp": mod.summarize_unconditional((m_arr - z_arr).tolist()),
        "margin_minus_60_40_corrected_sp": mod.summarize_unconditional((m_arr - s60_arr).tolist()),
        "deploy_frac_zero": float(np.mean(dep_z)),
        "deploy_frac_margin": float(np.mean(dep_m)),
        "deploy_frac_60_40_corrected": float(np.mean(dep_60)),
        "bad_deploy_frac_margin": float(np.mean(bad_m)) if bad_m else 0.0,
        "bad_deploy_frac_60_40": float(np.mean(bad_60)) if bad_60 else 0.0,
        "boundary_hit_frac_63map": float(np.mean(bnd_h)),
    }


def main() -> None:
    ratings = json.loads((EXP_DIR / "data/human_ratings.json").read_text(encoding="utf-8"))
    items = ratings["items"]
    N = len(items)
    votes_list = [np.array(it["votes_0to4"], dtype=np.int64) for it in items]
    raters_list = [it["rater_hashes"] for it in items]
    H = np.array([np.array(it["counts_0to4"], dtype=np.float64) / float(it["n_valid_votes"]) for it in items], dtype=np.float64)
    H_cdf = mod.cdf_from_pmf(H)
    u_all = mod.self_uncertainty_rps(H)
    vals = np.arange(mod.K, dtype=np.float64)
    cuts = np.arange(mod.K - 1, dtype=np.int64)[None, :]

    usable_first, Q_first, dup_audit = load_forecasts(items, prefer_last=False)
    usable_last, Q_last, _ = load_forecasts(items, prefer_last=True)
    assert usable_first == usable_last
    J = len(usable_first)

    # 1. Exact B1 corrections: both grids with fixed Policy 4 axis bug
    mg_orig_grid = run_margin_gate_corrected(Q_first, H, votes_list, mod.GRID_63, mod.SLOPES_145, mod.SHIFTS_63)
    mg_exp145_grid = run_margin_gate_corrected(Q_first, H, votes_list, EXP145_GRID, EXP145_SLOPES, EXP145_SHIFTS)

    # 2. Full 1,000 x 5 = 5,000 rater-disjoint draws + nRPS vs MSE draw-level disagreement count + fixed-split bootstrap
    Q_cdf = mod.cdf_from_pmf(Q_first)
    mu_Q = np.einsum("jnk,k->jn", Q_first, vals)
    judge_vote_loss = np.stack([mod.indiv_vote_nrps_from_hist(Q_first[j], H) for j in range(J)], axis=0)

    rng = np.random.default_rng(mod.SEED)
    rd5k_sp, rd5k_pe, rd5k_mse, rd5k_const = [], [], [], []
    rd5k_ret = []
    mse_disagree_draws = 0
    total_draws = 0
    fixed_split_boot = None

    for s_idx in range(mod.N_SPLITS):
        perm = rng.permutation(N)
        val_pool = perm[:150]
        tst_idx = perm[150:]
        H_t_cdf = H_cdf[tst_idx]
        u_t = u_all[tst_idx]
        ds, dp, dm, dc = [], [], [], []
        for draw_idx in range(mod.N_DRAWS):
            total_draws += 1
            vi = rng.choice(val_pool, size=100, replace=False)
            v_pos = np.array([rng.integers(0, len(votes_list[i])) for i in vi], dtype=np.int64)
            y_v = np.array([votes_list[vi[k]][v_pos[k]] for k in range(100)], dtype=np.int64)
            h_oh = np.eye(mod.K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)

            Q_v_cdf = Q_cdf[:, vi, :]
            mu_v = mu_Q[:, vi]
            const_v = mod.floor_renorm(h_oh.mean(axis=0))
            r_v = np.mean((Q_v_cdf - g_v[None, :, :]) ** 2, axis=(1, 2))
            sp_v = np.array([mod.safe_spearman(mu_v[j], y_f) for j in range(J)])
            pe_v = np.array([mod.safe_pearson(mu_v[j], y_f) for j in range(J)])
            mse_v = np.mean((mu_v - y_f[None, :]) ** 2, axis=1)

            j_pr = mod.pick_max(-r_v, rng)
            j_sp = mod.pick_max(sp_v, rng)
            j_pe = mod.pick_max(pe_v, rng)
            j_mse = mod.pick_max(-mse_v, rng)
            if j_pr != j_mse:
                mse_disagree_draws += 1

            # Fixed-split item-clustered bootstrap on split 0, draw 0 (10,000 resamples of 150 test items)
            if s_idx == 0 and draw_idx == 0:
                const_t_vec = np.mean((mod.cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t
                l_pr_v = judge_vote_loss[j_pr, tst_idx]
                l_sp_v = judge_vote_loss[j_sp, tst_idx]
                l_pe_v = judge_vote_loss[j_pe, tst_idx]
                l_mse_v = judge_vote_loss[j_mse, tst_idx]
                brng = np.random.default_rng(2026122899)
                B = 10000
                bidx = brng.integers(0, len(tst_idx), size=(B, len(tst_idx)))
                c_b = np.mean(const_t_vec[bidx], axis=1)
                pr_b = np.mean(l_pr_v[bidx], axis=1)
                fixed_split_boot = {"n_test_items": len(tst_idx), "bootstrap_B": B, "selected_judges": {
                    "proper": usable_first[j_pr], "spearman": usable_first[j_sp],
                    "pearson": usable_first[j_pe], "mse": usable_first[j_mse]}}
                for name, vec in (("vs_spearman_sp", l_sp_v), ("vs_pearson_sp", l_pe_v),
                                  ("vs_mse_sp", l_mse_v), ("vs_constant_sp", const_t_vec)):
                    arr_b = 100.0 * (np.mean(vec[bidx], axis=1) - pr_b) / c_b
                    pt = float(100.0 * (np.mean(vec) - np.mean(l_pr_v)) / np.mean(const_t_vec))
                    lo, hi = [float(x) for x in np.percentile(arr_b, [2.5, 97.5])]
                    p_two = min(1.0, 2.0 * min((float(np.sum(arr_b <= 0.0)) + 1.0) / (B + 1.0),
                                               (float(np.sum(arr_b >= 0.0)) + 1.0) / (B + 1.0)))
                    fixed_split_boot[name] = {"point": pt, "ci95_lo": lo, "ci95_hi": hi, "p_boot": p_two}

            val_raters = {raters_list[vi[k]][v_pos[k]] for k in range(100)}
            H_rd = np.zeros((len(tst_idx), mod.K), dtype=np.float64)
            kept_tot, all_tot = 0, 0
            for ti_pos, gi in enumerate(tst_idx.tolist()):
                r_arr = raters_list[gi]
                v_arr = votes_list[gi]
                all_tot += len(v_arr)
                keep_v = [v_arr[k] for k in range(len(v_arr)) if r_arr[k] not in val_raters]
                kept_tot += len(keep_v)
                for vv in keep_v:
                    H_rd[ti_pos, vv] += 1.0
                H_rd[ti_pos] /= float(len(keep_v))
            rd5k_ret.append(kept_tot / float(all_tot))
            rd_c = float(np.mean(mod.indiv_vote_nrps_from_hist(np.broadcast_to(const_v, (len(tst_idx), mod.K)), H_rd)))
            rd_pr = float(np.mean(mod.indiv_vote_nrps_from_hist(Q_first[j_pr, tst_idx], H_rd)))
            ds.append(100.0 * (float(np.mean(mod.indiv_vote_nrps_from_hist(Q_first[j_sp, tst_idx], H_rd))) - rd_pr) / rd_c)
            dp.append(100.0 * (float(np.mean(mod.indiv_vote_nrps_from_hist(Q_first[j_pe, tst_idx], H_rd))) - rd_pr) / rd_c)
            dm.append(100.0 * (float(np.mean(mod.indiv_vote_nrps_from_hist(Q_first[j_mse, tst_idx], H_rd))) - rd_pr) / rd_c)
            dc.append(100.0 * (rd_c - rd_pr) / rd_c)
        rd5k_sp.append(float(np.mean(ds)))
        rd5k_pe.append(float(np.mean(dp)))
        rd5k_mse.append(float(np.mean(dm)))
        rd5k_const.append(float(np.mean(dc)))

    s_rd = {
        "vs_spearman_sp": mod.summarize_unconditional(rd5k_sp),
        "vs_pearson_sp": mod.summarize_unconditional(rd5k_pe),
        "vs_mse_sp": mod.summarize_unconditional(rd5k_mse),
        "vs_constant_sp": mod.summarize_unconditional(rd5k_const),
    }
    ph = mod.holm_adjust([s_rd[k]["p_raw"] for k in ("vs_spearman_sp", "vs_pearson_sp", "vs_mse_sp", "vs_constant_sp")])
    for k, v in zip(("vs_spearman_sp", "vs_pearson_sp", "vs_mse_sp", "vs_constant_sp"), ph):
        s_rd[k]["p_holm"] = v
    s_rd["mean_test_votes_retained_frac"] = float(np.mean(rd5k_ret))
    s_rd["min_test_votes_retained_frac"] = float(np.min(rd5k_ret))

    # 3. Last-valid duplicate sensitivity (primary 4 contrasts over 1,000 x 5 draws)
    Q_last_cdf = mod.cdf_from_pmf(Q_last)
    mu_last = np.einsum("jnk,k->jn", Q_last, vals)
    loss_last = np.stack([mod.indiv_vote_nrps_from_hist(Q_last[j], H) for j in range(J)], axis=0)
    rng_l = np.random.default_rng(mod.SEED)
    lv_sp, lv_pe, lv_mse, lv_const = [], [], [], []
    for _ in range(mod.N_SPLITS):
        perm = rng_l.permutation(N)
        val_pool, tst_idx = perm[:150], perm[150:]
        H_t_cdf, u_t = H_cdf[tst_idx], u_all[tst_idx]
        ds, dp, dm, dc = [], [], [], []
        for _ in range(mod.N_DRAWS):
            vi = rng_l.choice(val_pool, size=100, replace=False)
            y_v = np.array([votes_list[i][rng_l.integers(0, len(votes_list[i]))] for i in vi], dtype=np.int64)
            h_oh = np.eye(mod.K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)
            const_v = mod.floor_renorm(h_oh.mean(axis=0))
            const_t_loss = float(np.mean(np.mean((mod.cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t))
            r_v = np.mean((Q_last_cdf[:, vi, :] - g_v[None, :, :]) ** 2, axis=(1, 2))
            sp_v = np.array([mod.safe_spearman(mu_last[j, vi], y_f) for j in range(J)])
            pe_v = np.array([mod.safe_pearson(mu_last[j, vi], y_f) for j in range(J)])
            mse_v = np.mean((mu_last[:, vi] - y_f[None, :]) ** 2, axis=1)
            l_pr = float(np.mean(loss_last[mod.pick_max(-r_v, rng_l), tst_idx]))
            ds.append(100.0 * (float(np.mean(loss_last[mod.pick_max(sp_v, rng_l), tst_idx])) - l_pr) / const_t_loss)
            dp.append(100.0 * (float(np.mean(loss_last[mod.pick_max(pe_v, rng_l), tst_idx])) - l_pr) / const_t_loss)
            dm.append(100.0 * (float(np.mean(loss_last[mod.pick_max(-mse_v, rng_l), tst_idx])) - l_pr) / const_t_loss)
            dc.append(100.0 * (const_t_loss - l_pr) / const_t_loss)
        lv_sp.append(float(np.mean(ds)))
        lv_pe.append(float(np.mean(dp)))
        lv_mse.append(float(np.mean(dm)))
        lv_const.append(float(np.mean(dc)))
    last_valid_sens = {
        "vs_spearman_sp": mod.summarize_unconditional(lv_sp),
        "vs_pearson_sp": mod.summarize_unconditional(lv_pe),
        "vs_mse_sp": mod.summarize_unconditional(lv_mse),
        "vs_constant_sp": mod.summarize_unconditional(lv_const),
    }

    # 4. Exact Exp 116 locked 1-feature linear model predictions (M4)
    e146 = json.loads((EXP_DIR / "results/exp146_results.json").read_text(encoding="utf-8"))
    locked = json.loads(mod.EXP116_LOCKED_PATH.read_text(encoding="utf-8"))
    oof_sp = e146["secondary_prospective_exp116"]["pool_avg_oof_sp"]
    oof_pe = e146["secondary_prospective_exp116"]["pool_avg_oof_pe"]
    tst_sp = e146["secondary_prospective_exp116"]["pool_avg_test_sp"]
    tst_pe = e146["secondary_prospective_exp116"]["pool_avg_test_pe"]
    m_sp = locked["vs_spearman"]["locked_model_1feat"]
    m_pe = locked["vs_pearson"]["locked_model_1feat"]
    pred_sp_1feat = m_sp["w_oof"] * oof_sp + m_sp["b"]
    pred_pe_1feat = m_pe["w_oof"] * oof_pe + m_pe["b"]

    # 5. Distinct raters & sharp-mean max perturbation check (m1, m2)
    distinct_raters = len({rh for it in items for rh in it["rater_hashes"]})
    human_means = H @ vals
    sharp_max_mean_err = float(np.max(np.abs((mod.sharp_mean_matched_pmf(human_means) @ vals) - human_means)))

    out = {
        "amendment": "Exp 146 Post-QA Amendment 01 (12-28-2026)",
        "frozen_primary_unchanged": True,
        "b1_margin_gate_corrected_orig_grid": mg_orig_grid,
        "b1_margin_gate_corrected_exact_exp145_grid": mg_exp145_grid,
        "b2_fixed_split0_item_bootstrap": fixed_split_boot,
        "m1_full_5000_rater_disjoint": s_rd,
        "m2_duplicate_forecast_audit": dup_audit,
        "m2_last_valid_sensitivity": last_valid_sens,
        "m3_nrps_vs_mse_disagreement_draws": mse_disagree_draws,
        "m3_total_draws": total_draws,
        "m3_nrps_vs_mse_disagreement_frac": mse_disagree_draws / float(total_draws),
        "m4_exp116_diagnostic_comparison": {
            "direct_oof_sp": oof_sp,
            "locked_1feat_pred_sp": pred_sp_1feat,
            "observed_test_sp": tst_sp,
            "direct_oof_regime_match_sp": bool((oof_sp > 1.0) == (tst_sp > 1.0)),
            "locked_1feat_regime_match_sp": bool((pred_sp_1feat > 1.0) == (tst_sp > 1.0)),
            "direct_oof_pe": oof_pe,
            "locked_1feat_pred_pe": pred_pe_1feat,
            "observed_test_pe": tst_pe,
            "direct_oof_regime_match_pe": bool((oof_pe > 1.0) == (tst_pe > 1.0)),
            "locked_1feat_regime_match_pe": bool((pred_pe_1feat > 1.0) == (tst_pe > 1.0)),
        },
        "m1_minor_distinct_raters_in_sample": distinct_raters,
        "m2_minor_sharp_floor_max_mean_err": sharp_max_mean_err,
    }
    RESULTS_OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "b1_orig_60_40": mg_orig_grid["split_60_40_corrected_sp"]["mean"],
        "b1_orig_margin_minus_60_40": mg_orig_grid["margin_minus_60_40_corrected_sp"],
        "b1_exp145_60_40": mg_exp145_grid["split_60_40_corrected_sp"]["mean"],
        "b1_exp145_margin": mg_exp145_grid["cluster_se_margin_sp"]["mean"],
        "b1_exp145_margin_minus_60_40": mg_exp145_grid["margin_minus_60_40_corrected_sp"],
        "m1_rd5k_const": s_rd["vs_constant_sp"],
        "m2_last_valid_const": last_valid_sens["vs_constant_sp"]["mean"],
        "m3_mse_disagree": f"{mse_disagree_draws}/{total_draws}",
        "m4_locked_1feat_sp_pe": [round(pred_sp_1feat, 4), round(pred_pe_1feat, 4)],
        "b2_fixed_split0_const": fixed_split_boot["vs_constant_sp"],
    }, indent=2))


if __name__ == "__main__":
    main()
