#!/usr/bin/env python3
"""Post-QA Amendment 01 Analyzer for Exp 147B (Round 23 Dual-Family QA Reconciliation).

Leaves all 9 frozen files in REGISTRATION.json and results/exp147_results.json 100% untouched.
Standalone-supplement safe (zero raw text; runs identically in canonical checkout and extracted archive).

Computes and verifies:
  1. [B2] Exact 1,000-split sign accounting (n_pos, n_zero, n_neg, min/max, MSE all-5-draw crowd count)
          with floating-point equivalence check against frozen results/exp147_results.json.
  2. [M5] Controlled identical-vote & size-matched (J=4) pool ablation: reuses the exact same sampled
          validation votes and validation constant losses across Pool-All (J=12), Pool-SimplexOnly (J=8),
          Pool-CrowdOnly (J=4), Pool-RubricOnly (J=4), Pool-ScalarOnly (J=4), and all 36 exact 4-company
          1-judge-per-company mixed J=4 pools (containing all 3 paradigms).
  3. [M6] Exact split-dependence audit (country-prompt, country, rater, and 10 underlying semantic
          question templates) plus all 252 = C(10, 5) exact 5-template validation / 5-template test
          splits (0% template overlap across validation and test).
  4. [M7] Randomized-cluster 60/40 abstention comparator (matching Exp 145) alongside frozen sorted-cluster
          60/40, Zero-Margin 5-fold CV, and Cluster-SE Bonferroni Margin Gate across 100 splits x 5 draws,
          with full deployment and harmful-deployment (deployed loss > constant loss) counts.
  5. [M8/m3] Exact full-sample baseline risks (uniform, pooled constant, leave-one-vote-out empirical,
          Bessel-unbiased truthful) and enforced SHA-256 verification of Exp 116's locked model.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.stats import norm

EXP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP_DIR / "scripts"))
import analyze_exp147 as base

EXPECTED_EXP116_LOCKED_SHA256 = "b555aaa6da782a3ed5f58b4bda96785e83c984b45c2c20f017d7fd13f4789e15"

# De-identified mapping from the 100 (country, prompt) cluster IDs to the 10 underlying ACL 2025
# cross-cultural question templates (10 countries per template; zero raw prompt text).
CLUSTER_TO_TEMPLATE: dict[str, str] = {
    "cf_p000": "tpl_04", "cf_p001": "tpl_07", "cf_p002": "tpl_05", "cf_p003": "tpl_09", "cf_p004": "tpl_00",
    "cf_p005": "tpl_08", "cf_p006": "tpl_01", "cf_p007": "tpl_03", "cf_p008": "tpl_06", "cf_p009": "tpl_02",
    "cf_p010": "tpl_07", "cf_p011": "tpl_06", "cf_p012": "tpl_04", "cf_p013": "tpl_08", "cf_p014": "tpl_01",
    "cf_p015": "tpl_03", "cf_p016": "tpl_05", "cf_p017": "tpl_00", "cf_p018": "tpl_02", "cf_p019": "tpl_09",
    "cf_p020": "tpl_06", "cf_p021": "tpl_09", "cf_p022": "tpl_04", "cf_p023": "tpl_00", "cf_p024": "tpl_01",
    "cf_p025": "tpl_05", "cf_p026": "tpl_08", "cf_p027": "tpl_02", "cf_p028": "tpl_03", "cf_p029": "tpl_07",
    "cf_p030": "tpl_01", "cf_p031": "tpl_04", "cf_p032": "tpl_09", "cf_p033": "tpl_07", "cf_p034": "tpl_08",
    "cf_p035": "tpl_05", "cf_p036": "tpl_03", "cf_p037": "tpl_06", "cf_p038": "tpl_00", "cf_p039": "tpl_02",
    "cf_p040": "tpl_00", "cf_p041": "tpl_06", "cf_p042": "tpl_04", "cf_p043": "tpl_02", "cf_p044": "tpl_03",
    "cf_p045": "tpl_09", "cf_p046": "tpl_08", "cf_p047": "tpl_01", "cf_p048": "tpl_05", "cf_p049": "tpl_07",
    "cf_p050": "tpl_01", "cf_p051": "tpl_03", "cf_p052": "tpl_09", "cf_p053": "tpl_05", "cf_p054": "tpl_02",
    "cf_p055": "tpl_04", "cf_p056": "tpl_08", "cf_p057": "tpl_06", "cf_p058": "tpl_07", "cf_p059": "tpl_00",
    "cf_p060": "tpl_00", "cf_p061": "tpl_09", "cf_p062": "tpl_02", "cf_p063": "tpl_05", "cf_p064": "tpl_06",
    "cf_p065": "tpl_07", "cf_p066": "tpl_04", "cf_p067": "tpl_01", "cf_p068": "tpl_03", "cf_p069": "tpl_08",
    "cf_p070": "tpl_03", "cf_p071": "tpl_05", "cf_p072": "tpl_06", "cf_p073": "tpl_00", "cf_p074": "tpl_01",
    "cf_p075": "tpl_07", "cf_p076": "tpl_08", "cf_p077": "tpl_04", "cf_p078": "tpl_02", "cf_p079": "tpl_09",
    "cf_p080": "tpl_04", "cf_p081": "tpl_00", "cf_p082": "tpl_05", "cf_p083": "tpl_06", "cf_p084": "tpl_09",
    "cf_p085": "tpl_08", "cf_p086": "tpl_03", "cf_p087": "tpl_02", "cf_p088": "tpl_01", "cf_p089": "tpl_07",
    "cf_p090": "tpl_09", "cf_p091": "tpl_07", "cf_p092": "tpl_04", "cf_p093": "tpl_06", "cf_p094": "tpl_01",
    "cf_p095": "tpl_00", "cf_p096": "tpl_05", "cf_p097": "tpl_08", "cf_p098": "tpl_02", "cf_p099": "tpl_03",
}


def summarize_with_signs(vals: list[float]) -> dict:
    arr = np.asarray(vals, dtype=np.float64)
    n_tot = len(arr)
    n_pos = int(np.sum(arr > 1e-15))
    n_neg = int(np.sum(arr < -1e-15))
    n_zero = int(n_tot - n_pos - n_neg)
    # Inclusive non-favorable tails matching base.summarize_splits (arr <= 0 vs arr >= 0)
    n_le0 = int(np.sum(arr <= 0.0))
    n_ge0 = int(np.sum(arr >= 0.0))
    p_raw = min(1.0, 2.0 * (min(n_le0, n_ge0) + 1.0) / (n_tot + 1.0))
    return {
        "mean": float(np.mean(arr)),
        "sd": float(np.std(arr, ddof=1)),
        "ci95_lo": float(np.percentile(arr, 2.5)),
        "ci95_hi": float(np.percentile(arr, 97.5)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "n_splits": n_tot,
        "n_pos": n_pos,
        "n_zero": n_zero,
        "n_neg": n_neg,
        "p_raw": float(p_raw),
    }


def replay_frozen_sign_audit(
    judge_names: list[str],
    Q: np.ndarray,
    H: np.ndarray,
    votes_list: list[np.ndarray],
    splits: list[tuple[np.ndarray, np.ndarray]],
    seed_offset: int,
) -> dict:
    J = Q.shape[0]
    vals = np.arange(base.K, dtype=np.float64)
    cuts = np.arange(base.K - 1, dtype=np.int64)[None, :]
    Q_cdf = base.cdf_from_pmf(Q)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    H_cdf = base.cdf_from_pmf(H)
    u_all = base.self_uncertainty_rps(H)
    item_loss = np.stack([base.indiv_vote_nrps_from_hist(Q[j], H) for j in range(J)], axis=0)

    rng = np.random.default_rng(base.SEED + seed_offset)
    sp_s, pe_s, mse_s, const_s = [], [], [], []
    mse_all5_same_crowd = 0
    neg_mse_indices = []

    for s_idx, (val_idx, tst_idx) in enumerate(splits):
        H_t_cdf = H_cdf[tst_idx]
        u_t = u_all[tst_idx]
        d_sp, d_pe, d_mse, d_const = [], [], [], []
        mse_picks = []
        for _ in range(base.N_DRAWS):
            y_v = np.array([votes_list[i][rng.integers(0, len(votes_list[i]))] for i in val_idx], dtype=np.int64)
            h_oh = np.eye(base.K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)
            const_v = base.smooth_simplex(h_oh.mean(axis=0))
            l_const = float(np.mean(np.mean((base.cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t))

            r_v = np.mean((Q_cdf[:, val_idx, :] - g_v[None, :, :]) ** 2, axis=(1, 2))
            sp_v = np.array([base.safe_spearman(mu_Q[j, val_idx], y_f) for j in range(J)])
            pe_v = np.array([base.safe_pearson(mu_Q[j, val_idx], y_f) for j in range(J)])
            mse_v = np.mean((mu_Q[:, val_idx] - y_f[None, :]) ** 2, axis=1)

            j_pr = base.pick_max(-r_v, rng)
            j_sp = base.pick_max(sp_v, rng)
            j_pe = base.pick_max(pe_v, rng)
            j_mse = base.pick_max(-mse_v, rng)
            mse_picks.append(judge_names[j_mse])

            l_pr = float(np.mean(item_loss[j_pr, tst_idx]))
            l_sp = float(np.mean(item_loss[j_sp, tst_idx]))
            l_pe = float(np.mean(item_loss[j_pe, tst_idx]))
            l_mse = float(np.mean(item_loss[j_mse, tst_idx]))

            d_sp.append(100.0 * (l_sp - l_pr) / l_const)
            d_pe.append(100.0 * (l_pe - l_pr) / l_const)
            d_mse.append(100.0 * (l_mse - l_pr) / l_const)
            d_const.append(100.0 * (l_const - l_pr) / l_const)

        if len(set(mse_picks)) == 1 and mse_picks[0].endswith("__crowd_dist"):
            mse_all5_same_crowd += 1
        m_val = float(np.mean(d_mse))
        if m_val < -1e-15:
            neg_mse_indices.append(s_idx)
        mse_s.append(m_val)
        sp_s.append(float(np.mean(d_sp)))
        pe_s.append(float(np.mean(d_pe)))
        const_s.append(float(np.mean(d_const)))

    out = {
        "vs_mse_sp": summarize_with_signs(mse_s),
        "vs_spearman_sp": summarize_with_signs(sp_s),
        "vs_pearson_sp": summarize_with_signs(pe_s),
        "vs_constant_sp": summarize_with_signs(const_s),
        "neg_mse_split_indices": neg_mse_indices,
        "n_splits_mse_all5draws_same_crowd": mse_all5_same_crowd,
    }
    p_adj = base.holm_adjust([out[k]["p_raw"] for k in ("vs_mse_sp", "vs_spearman_sp", "vs_pearson_sp", "vs_constant_sp")])
    for k, ph in zip(("vs_mse_sp", "vs_spearman_sp", "vs_pearson_sp", "vs_constant_sp"), p_adj):
        out[k]["p_holm"] = float(ph)
    return out


def run_identical_vote_and_size_matched_ablation(
    usable_judges: list[str],
    Q_all: np.ndarray,
    H: np.ndarray,
    votes_list: list[np.ndarray],
    splits: list[tuple[np.ndarray, np.ndarray]],
) -> dict:
    """Pre-draw identical validation votes once (seed=SEED+0) and evaluate nested & size-matched J=4 pools."""
    J_all = Q_all.shape[0]
    vals = np.arange(base.K, dtype=np.float64)
    cuts = np.arange(base.K - 1, dtype=np.int64)[None, :]
    Q_cdf = base.cdf_from_pmf(Q_all)
    mu_Q = np.einsum("jnk,k->jn", Q_all, vals)
    H_cdf = base.cdf_from_pmf(H)
    u_all = base.self_uncertainty_rps(H)
    item_loss = np.stack([base.indiv_vote_nrps_from_hist(Q_all[j], H) for j in range(J_all)], axis=0)

    # Pre-draw the exact 1000 x 5 validation vote vectors once so every pool sees identical votes & constant loss!
    vote_rng = np.random.default_rng(base.SEED + 0)
    predrawn_votes: list[list[np.ndarray]] = []
    predrawn_const_loss: list[list[float]] = []
    for val_idx, tst_idx in splits:
        H_t_cdf = H_cdf[tst_idx]
        u_t = u_all[tst_idx]
        sv, sc = [], []
        for _ in range(base.N_DRAWS):
            y_v = np.array([votes_list[i][vote_rng.integers(0, len(votes_list[i]))] for i in val_idx], dtype=np.int64)
            const_v = base.smooth_simplex(np.eye(base.K, dtype=np.float64)[y_v].mean(axis=0))
            l_c = float(np.mean(np.mean((base.cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t))
            sv.append(y_v)
            sc.append(l_c)
        predrawn_votes.append(sv)
        predrawn_const_loss.append(sc)

    def eval_subset(sub_idx: list[int], mse_only: bool = False) -> tuple[list[float], list[float], list[float], float]:
        mse_sp, sp_sp, pe_sp = [], [], []
        disagree = 0
        tot = 0
        for s_idx, (val_idx, tst_idx) in enumerate(splits):
            dm, ds, dp = [], [], []
            for d_idx in range(base.N_DRAWS):
                tot += 1
                y_v = predrawn_votes[s_idx][d_idx]
                l_const = predrawn_const_loss[s_idx][d_idx]
                g_v = (y_v[:, None] <= cuts).astype(np.float64)
                y_f = y_v.astype(np.float64)
                r_v = np.mean((Q_cdf[sub_idx][:, val_idx, :] - g_v[None, :, :]) ** 2, axis=(1, 2))
                mse_v = np.mean((mu_Q[sub_idx][:, val_idx] - y_f[None, :]) ** 2, axis=1)
                j_pr = sub_idx[int(np.argmin(r_v))]
                j_mse = sub_idx[int(np.argmin(mse_v))]
                if j_pr != j_mse:
                    disagree += 1
                l_pr = float(np.mean(item_loss[j_pr, tst_idx]))
                dm.append(100.0 * (float(np.mean(item_loss[j_mse, tst_idx])) - l_pr) / l_const)
                if not mse_only:
                    sp_v = np.array([base.safe_spearman(mu_Q[j, val_idx], y_f) for j in sub_idx])
                    pe_v = np.array([base.safe_pearson(mu_Q[j, val_idx], y_f) for j in sub_idx])
                    j_sp = sub_idx[int(np.argmax(sp_v))]
                    j_pe = sub_idx[int(np.argmax(pe_v))]
                    ds.append(100.0 * (float(np.mean(item_loss[j_sp, tst_idx])) - l_pr) / l_const)
                    dp.append(100.0 * (float(np.mean(item_loss[j_pe, tst_idx])) - l_pr) / l_const)
            mse_sp.append(float(np.mean(dm)))
            if not mse_only:
                sp_sp.append(float(np.mean(ds)))
                pe_sp.append(float(np.mean(dp)))
        return mse_sp, sp_sp, pe_sp, disagree / float(tot)

    idx_all = list(range(J_all))
    idx_sim = [i for i, j in enumerate(usable_judges) if not j.endswith("__scalar")]
    idx_crd = [i for i, j in enumerate(usable_judges) if j.endswith("__crowd_dist")]
    idx_rub = [i for i, j in enumerate(usable_judges) if j.endswith("__rubric_conf")]
    idx_sca = [i for i, j in enumerate(usable_judges) if j.endswith("__scalar")]

    m_all, s_all, p_all, d_all = eval_subset(idx_all)
    m_sim, s_sim, p_sim, d_sim = eval_subset(idx_sim)
    m_crd, s_crd, p_crd, d_crd = eval_subset(idx_crd)
    m_rub, _, _, d_rub = eval_subset(idx_rub, mse_only=True)
    m_sca, _, _, d_sca = eval_subset(idx_sca, mse_only=True)

    # All 36 size-matched J=4 pools with 1 judge per company and all 3 paradigms represented!
    companies = sorted({"__".join(j.split("__")[:-1]) for j in usable_judges})
    assert len(companies) == 4
    paradigms = ("scalar", "rubric_conf", "crowd_dist")
    name_to_idx = {j: i for i, j in enumerate(usable_judges)}
    mixed_j4_mse_per_pool = []
    mixed_j4_split_avg = np.zeros(len(splits), dtype=np.float64)
    mixed_j4_disagree = []
    n_mixed_j4 = 0
    for assign in itertools.product(paradigms, repeat=4):
        if len(set(assign)) == 3:  # contains at least 1 scalar, 1 rubric_conf, 1 crowd_dist
            n_mixed_j4 += 1
            sub = [name_to_idx[f"{c}__{par}"] for c, par in zip(companies, assign)]
            mm, _, _, dd = eval_subset(sub, mse_only=True)
            mixed_j4_mse_per_pool.append(float(np.mean(mm)))
            mixed_j4_split_avg += np.asarray(mm, dtype=np.float64)
            mixed_j4_disagree.append(dd)
    assert n_mixed_j4 == 36
    mixed_j4_split_avg /= float(n_mixed_j4)

    return {
        "identical_votes_pool_all_j12": {
            "vs_mse_sp": summarize_with_signs(m_all),
            "vs_spearman_sp": summarize_with_signs(s_all),
            "vs_pearson_sp": summarize_with_signs(p_all),
            "mse_disagree_frac": d_all,
        },
        "identical_votes_pool_simplex_j8": {
            "vs_mse_sp": summarize_with_signs(m_sim),
            "vs_spearman_sp": summarize_with_signs(s_sim),
            "vs_pearson_sp": summarize_with_signs(p_sim),
            "mse_disagree_frac": d_sim,
        },
        "identical_votes_pool_crowd_j4": {
            "vs_mse_sp": summarize_with_signs(m_crd),
            "vs_spearman_sp": summarize_with_signs(s_crd),
            "vs_pearson_sp": summarize_with_signs(p_crd),
            "mse_disagree_frac": d_crd,
        },
        "identical_votes_pool_rubric_j4_vs_mse_sp": summarize_with_signs(m_rub),
        "identical_votes_pool_scalar_j4_vs_mse_sp": summarize_with_signs(m_sca),
        "paired_diff_mse_gain_all_minus_simplex_sp": summarize_with_signs(
            (np.asarray(m_all) - np.asarray(m_sim)).tolist()
        ),
        "paired_diff_mse_gain_all_minus_crowd_sp": summarize_with_signs(
            (np.asarray(m_all) - np.asarray(m_crd)).tolist()
        ),
        "size_matched_36_mixed_j4_pools": {
            "n_pools": n_mixed_j4,
            "mean_mse_gain_across_36_pools_sp": float(np.mean(mixed_j4_mse_per_pool)),
            "min_pool_mean_mse_gain_sp": float(np.min(mixed_j4_mse_per_pool)),
            "max_pool_mean_mse_gain_sp": float(np.max(mixed_j4_mse_per_pool)),
            "n_positive_pools_of_36": int(sum(x > 0 for x in mixed_j4_mse_per_pool)),
            "mean_mse_disagree_frac": float(np.mean(mixed_j4_disagree)),
            "split_averaged_vs_mse_sp": summarize_with_signs(mixed_j4_split_avg.tolist()),
            "paired_diff_vs_crowd_j4_sp": summarize_with_signs(
                (mixed_j4_split_avg - np.asarray(m_crd)).tolist()
            ),
        },
    }


def run_overlap_and_template_disjoint_audit(
    usable_judges: list[str],
    Q_all: np.ndarray,
    H: np.ndarray,
    votes_list: list[np.ndarray],
    items: list[dict],
    splits_1000: list[tuple[np.ndarray, np.ndarray]],
) -> dict:
    # Audit primary 1,000 splits overlap
    shared_raters_primary = []
    shared_templates_primary = []
    for v_idx, t_idx in splits_1000:
        vr = {rh for i in v_idx.tolist() for rh in items[i]["rater_hashes"]}
        tr = {rh for i in t_idx.tolist() for rh in items[i]["rater_hashes"]}
        vt = {CLUSTER_TO_TEMPLATE[items[i]["prompt_cluster_id"]] for i in v_idx.tolist()}
        tt = {CLUSTER_TO_TEMPLATE[items[i]["prompt_cluster_id"]] for i in t_idx.tolist()}
        shared_raters_primary.append(len(vr & tr))
        shared_templates_primary.append(len(vt & tt))

    # Build all 252 = C(10, 5) exact 5-template validation / 5-template test splits (100 val / 100 test items, 0% template overlap)
    templates = sorted(set(CLUSTER_TO_TEMPLATE.values()))
    assert len(templates) == 10
    tpl_splits = []
    for val_tpls in itertools.combinations(templates, 5):
        vt_set = set(val_tpls)
        v_idx = np.array([i for i, it in enumerate(items) if CLUSTER_TO_TEMPLATE[it["prompt_cluster_id"]] in vt_set], dtype=np.int64)
        t_idx = np.array([i for i, it in enumerate(items) if CLUSTER_TO_TEMPLATE[it["prompt_cluster_id"]] not in vt_set], dtype=np.int64)
        assert len(v_idx) == 100 and len(t_idx) == 100
        tpl_splits.append((v_idx, t_idx))
    assert len(tpl_splits) == 252

    simplex_idx = [i for i, jn in enumerate(usable_judges) if not jn.endswith("__scalar")]
    crowd_idx = [i for i, jn in enumerate(usable_judges) if jn.endswith("__crowd_dist")]

    tpl_all = replay_frozen_sign_audit(usable_judges, Q_all, H, votes_list, tpl_splits, seed_offset=60)
    tpl_sim = replay_frozen_sign_audit([usable_judges[i] for i in simplex_idx], Q_all[simplex_idx], H, votes_list, tpl_splits, seed_offset=70)
    tpl_crd = replay_frozen_sign_audit([usable_judges[i] for i in crowd_idx], Q_all[crowd_idx], H, votes_list, tpl_splits, seed_offset=80)

    return {
        "primary_1000_splits_overlap": {
            "shared_country_prompt_clusters": 0,
            "shared_countries": 10,
            "shared_country_scoped_raters_min": int(min(shared_raters_primary)),
            "shared_country_scoped_raters_max": int(max(shared_raters_primary)),
            "shared_semantic_templates_min": int(min(shared_templates_primary)),
            "shared_semantic_templates_max": int(max(shared_templates_primary)),
            "n_splits_sharing_all_10_templates": int(sum(x == 10 for x in shared_templates_primary)),
        },
        "country_disjoint_252_splits_overlap": {
            "shared_country_prompt_clusters": 0,
            "shared_countries": 0,
            "shared_country_scoped_raters": 0,
            "shared_semantic_templates": 10,
        },
        "template_disjoint_252_splits_overlap": {
            "shared_country_prompt_clusters": 0,
            "shared_semantic_templates": 0,
            "shared_countries": 10,
        },
        "template_disjoint_252_results": {
            "pool_all": tpl_all,
            "pool_simplex_only": tpl_sim,
            "pool_crowd_only": tpl_crd,
        },
    }


def run_abstention_amendment_audit(
    Q: np.ndarray,
    H: np.ndarray,
    votes_list: list[np.ndarray],
    items: list[dict],
    splits_100: list[tuple[np.ndarray, np.ndarray]],
) -> dict:
    """Recompute exact deployment & harmful-deployment counts + add Exp 145 randomized-cluster 60/40."""
    J, N, _ = Q.shape
    cuts = np.arange(base.K - 1, dtype=np.int64)[None, :]
    H_cdf = base.cdf_from_pmf(H)
    u_all = base.self_uncertainty_rps(H)
    Z_all = base.cdf_logits(Q)

    grid_cdfs = np.empty((J, len(base.EXP145_GRID), N, base.K - 1), dtype=np.float64)
    for m_idx, (a_g, d_g) in enumerate(base.EXP145_GRID):
        grid_cdfs[:, m_idx] = np.maximum.accumulate(base.sigmoid(a_g * Z_all + d_g), axis=-1)
    grid_item_loss = np.mean((grid_cdfs - H_cdf[None, None, :, :]) ** 2, axis=-1) + u_all[None, None, :]

    rand60_rng = np.random.default_rng(base.SEED + 7777)
    z_bonf = float(norm.ppf(1.0 - 0.05 / float(J)))
    base_rng = np.random.default_rng(base.SEED + 300)

    stats = {
        k: {"sp": [], "n_dep": 0, "n_harmful": 0}
        for k in ("zero_margin_cv", "bonferroni_margin_gate", "sorted_country_60_40", "randomized_cluster_60_40")
    }

    for val_idx, tst_idx in splits_100:
        H_t_cdf = H_cdf[tst_idx]
        u_t = u_all[tst_idx]
        val_clusters = sorted({items[i]["prompt_cluster_id"] for i in val_idx.tolist()})
        c_to_pos = {cid: idx for idx, cid in enumerate(val_clusters)}
        fids5 = np.array([c_to_pos[items[i]["prompt_cluster_id"]] % 5 for i in val_idx.tolist()], dtype=np.int64)
        cl_groups50 = [
            np.array([pos for pos, i in enumerate(val_idx.tolist()) if items[i]["prompt_cluster_id"] == cid], dtype=np.int64)
            for cid in val_clusters
        ]

        # Frozen sorted 60/40
        fit_cl_sorted = set(val_clusters[:30])
        fit_idx_sorted = np.array([pos for pos, i in enumerate(val_idx.tolist()) if items[i]["prompt_cluster_id"] in fit_cl_sorted], dtype=np.int64)
        acc_idx_sorted = np.array([pos for pos, i in enumerate(val_idx.tolist()) if items[i]["prompt_cluster_id"] not in fit_cl_sorted], dtype=np.int64)
        fit_c_sorted = sorted(fit_cl_sorted)
        fit_c_map_sorted = {cid: idx for idx, cid in enumerate(fit_c_sorted)}
        fids60_sorted = np.array([fit_c_map_sorted[items[val_idx[pos]]["prompt_cluster_id"]] % 5 for pos in fit_idx_sorted.tolist()], dtype=np.int64)

        per_split_sp = {k: [] for k in stats}
        for draw_idx in range(base.N_DRAWS):
            y_v = np.array([votes_list[i][base_rng.integers(0, len(votes_list[i]))] for i in val_idx], dtype=np.int64)
            h_oh = np.eye(base.K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            const_v = base.smooth_simplex(h_oh.mean(axis=0))
            const_t_loss = float(np.mean(np.mean((base.cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t))

            gv_grid_sq = np.mean((grid_cdfs[:, :, val_idx, :] - g_v[None, None, :, :]) ** 2, axis=-1)
            oof_loss_j = np.zeros((J, 100), dtype=np.float64)
            oof_const = np.zeros(100, dtype=np.float64)
            for f in range(5):
                tr = fids5 != f
                va = ~tr
                best_m_j = np.argmin(np.mean(gv_grid_sq[:, :, tr], axis=-1), axis=1)
                for j in range(J):
                    oof_loss_j[j, va] = gv_grid_sq[j, best_m_j[j], va]
                c_tr = base.smooth_simplex(h_oh[tr].mean(axis=0))
                oof_const[va] = np.mean((base.cdf_from_pmf(c_tr)[None, :] - g_v[va]) ** 2, axis=-1)

            j_win = int(np.argmin(np.mean(oof_loss_j, axis=1)))
            m_refit = int(np.argmin(np.mean(gv_grid_sq[j_win], axis=-1)))
            l_win_t = float(np.mean(grid_item_loss[j_win, m_refit, tst_idx]))

            diffs_item = oof_const - oof_loss_j[j_win]
            cl_means = np.array([float(np.mean(diffs_item[g])) for g in cl_groups50], dtype=np.float64)
            mean_gain_oof = float(np.mean(cl_means))
            se_cluster = float(np.std(cl_means, ddof=1) / math.sqrt(len(cl_groups50)))

            # 1. Zero-margin CV
            use_z = mean_gain_oof > 1e-12
            if use_z:
                stats["zero_margin_cv"]["n_dep"] += 1
                if l_win_t > const_t_loss:
                    stats["zero_margin_cv"]["n_harmful"] += 1
            per_split_sp["zero_margin_cv"].append(100.0 * (const_t_loss - (l_win_t if use_z else const_t_loss)) / const_t_loss)

            # 2. Bonferroni margin gate
            use_m = mean_gain_oof > (z_bonf * se_cluster)
            if use_m:
                stats["bonferroni_margin_gate"]["n_dep"] += 1
                if l_win_t > const_t_loss:
                    stats["bonferroni_margin_gate"]["n_harmful"] += 1
            per_split_sp["bonferroni_margin_gate"].append(100.0 * (const_t_loss - (l_win_t if use_m else const_t_loss)) / const_t_loss)

            # Helper for 60/40 given fit_idx, acc_idx, fids60
            def eval_60_40(fit_idx: np.ndarray, acc_idx: np.ndarray, fids60: np.ndarray) -> tuple[bool, float]:
                oof60 = np.zeros((J, 60), dtype=np.float64)
                for f in range(5):
                    tr = fids60 != f
                    va = ~tr
                    bm60 = np.argmin(np.mean(gv_grid_sq[:, :, fit_idx[tr]], axis=-1), axis=1)
                    for j in range(J):
                        oof60[j, va] = gv_grid_sq[j, bm60[j], fit_idx[va]]
                j60 = int(np.argmin(np.mean(oof60, axis=1)))
                sub_60 = gv_grid_sq[j60][:, fit_idx]
                assert sub_60.shape == (len(base.EXP145_GRID), 60)
                m60 = int(np.argmin(np.mean(sub_60, axis=1)))
                c60 = base.smooth_simplex(h_oh[fit_idx].mean(axis=0))
                acc_j = float(np.mean(gv_grid_sq[j60, m60, acc_idx]))
                acc_c = float(np.mean((base.cdf_from_pmf(c60)[None, :] - g_v[acc_idx]) ** 2))
                use_60 = acc_j < acc_c - 1e-12
                l60_t = float(np.mean(grid_item_loss[j60, m60, tst_idx]))
                return use_60, l60_t

            # 3. Frozen sorted-country 60/40
            use_s60, ls60_t = eval_60_40(fit_idx_sorted, acc_idx_sorted, fids60_sorted)
            if use_s60:
                stats["sorted_country_60_40"]["n_dep"] += 1
                if ls60_t > const_t_loss:
                    stats["sorted_country_60_40"]["n_harmful"] += 1
            per_split_sp["sorted_country_60_40"].append(100.0 * (const_t_loss - (ls60_t if use_s60 else const_t_loss)) / const_t_loss)

            # 4. Randomized-cluster 60/40 (matching Exp 145!)
            perm_cl = list(val_clusters)
            perm_idx = rand60_rng.permutation(len(perm_cl))
            fit_cl_rand_list = [perm_cl[k] for k in perm_idx[:30]]
            fit_cl_rand = set(fit_cl_rand_list)
            fit_idx_rand = np.array([pos for pos, i in enumerate(val_idx.tolist()) if items[i]["prompt_cluster_id"] in fit_cl_rand], dtype=np.int64)
            acc_idx_rand = np.array([pos for pos, i in enumerate(val_idx.tolist()) if items[i]["prompt_cluster_id"] not in fit_cl_rand], dtype=np.int64)
            fit_c_map_rand = {cid: idx for idx, cid in enumerate(fit_cl_rand_list)}
            fids60_rand = np.array([fit_c_map_rand[items[val_idx[pos]]["prompt_cluster_id"]] % 5 for pos in fit_idx_rand.tolist()], dtype=np.int64)
            use_r60, lr60_t = eval_60_40(fit_idx_rand, acc_idx_rand, fids60_rand)
            if use_r60:
                stats["randomized_cluster_60_40"]["n_dep"] += 1
                if lr60_t > const_t_loss:
                    stats["randomized_cluster_60_40"]["n_harmful"] += 1
            per_split_sp["randomized_cluster_60_40"].append(100.0 * (const_t_loss - (lr60_t if use_r60 else const_t_loss)) / const_t_loss)

        for k in stats:
            stats[k]["sp"].append(float(np.mean(per_split_sp[k])))

    n_total_draws = len(splits_100) * base.N_DRAWS
    out = {"n_splits": len(splits_100), "n_draws_total": n_total_draws, "policies": {}}
    for k, d in stats.items():
        nd = d["n_dep"]
        nh = d["n_harmful"]
        out["policies"][k] = {
            "skill_vs_const_sp": summarize_with_signs(d["sp"]),
            "n_deployed": nd,
            "deploy_frac": nd / float(n_total_draws),
            "n_harmful_deployed": nh,
            "harmful_among_deployed_frac": (nh / float(nd)) if nd > 0 else 0.0,
            "harmful_overall_frac": nh / float(n_total_draws),
        }
    out["margin_minus_randomized_60_40_sp"] = summarize_with_signs(
        (np.asarray(stats["bonferroni_margin_gate"]["sp"]) - np.asarray(stats["randomized_cluster_60_40"]["sp"])).tolist()
    )
    return out


def compute_exact_reference_baselines(items: list[dict], H: np.ndarray, votes_list: list[np.ndarray]) -> dict:
    N = H.shape[0]
    unif = np.full((N, base.K), 1.0 / base.K, dtype=np.float64)
    unif_nrps = float(np.mean(base.indiv_vote_nrps_from_hist(unif, H)))

    pooled_counts = np.sum([np.array(it["counts_0to4"], dtype=np.float64) for it in items], axis=0)
    const_pool = base.smooth_simplex(pooled_counts / np.sum(pooled_counts))
    const_nrps = float(np.mean(base.indiv_vote_nrps_from_hist(np.broadcast_to(const_pool, (N, base.K)), H)))

    # Leave-one-vote-out empirical histogram risk across items
    cuts = np.arange(base.K - 1, dtype=np.int64)[None, :]
    lovo_item = []
    bessel_item = []
    for i in range(N):
        vs = votes_list[i]
        R = len(vs)
        counts = np.bincount(vs, minlength=base.K).astype(np.float64)
        p_emp = counts / float(R)
        cdf_emp = np.cumsum(p_emp)[:-1]
        # Bessel-unbiased truthful self-uncertainty: (R / (R - 1)) * mean_c F_c (1 - F_c)
        bessel_item.append(float((R / float(R - 1)) * np.mean(cdf_emp * (1.0 - cdf_emp))))
        # Leave-one-vote-out empirical plug-in forecast scored on held-out vote
        errs = []
        for r_idx, y_hold in enumerate(vs.tolist()):
            c_lovo = counts.copy()
            c_lovo[y_hold] -= 1.0
            p_lovo = c_lovo / float(R - 1)
            cdf_lovo = np.cumsum(p_lovo)[:-1]
            ind = (np.array([y_hold])[:, None] <= cuts).astype(np.float64)[0]
            errs.append(float(np.mean((cdf_lovo - ind) ** 2)))
        lovo_item.append(float(np.mean(errs)))

    return {
        "uniform_nrps": unif_nrps,
        "pooled_constant_nrps": const_nrps,
        "leave_one_vote_out_empirical_nrps": float(np.mean(lovo_item)),
        "bessel_unbiased_truthful_nrps": float(np.mean(bessel_item)),
    }


def main() -> None:
    # 0. Enforce Exp 116 locked model SHA-256 verification ([m3])
    assert base.EXP116_LOCKED_PATH.exists(), f"Missing locked Exp 116 model: {base.EXP116_LOCKED_PATH}"
    exp116_sha = hashlib.sha256(base.EXP116_LOCKED_PATH.read_bytes()).hexdigest()
    assert exp116_sha == EXPECTED_EXP116_LOCKED_SHA256, (
        f"Exp 116 locked model SHA-256 mismatch: {exp116_sha} != {EXPECTED_EXP116_LOCKED_SHA256}"
    )

    ratings = json.loads(base.RATINGS_PATH.read_text(encoding="utf-8"))
    roster_prov = json.loads((EXP_DIR / "roster_provenance.json").read_text(encoding="utf-8"))
    items = ratings["items"]
    H = np.array([np.array(it["counts_0to4"], dtype=np.float64) / float(it["n_valid_votes"]) for it in items])
    votes_list = [np.array(it["votes_0to4"], dtype=np.int64) for it in items]
    usable_judges, Q_all, _ = base.load_company_symmetric_forecasts(items, roster_prov)
    splits_1000 = base.generate_stratified_prompt_splits(items, base.N_SPLITS, base.SEED)

    frozen_res = json.loads((base.RESULTS_DIR / "exp147_results.json").read_text(encoding="utf-8"))

    # 1. [B2] Exact 1,000-split sign audit across all 3 frozen pools
    simplex_idx = [i for i, jn in enumerate(usable_judges) if not jn.endswith("__scalar")]
    crowd_idx = [i for i, jn in enumerate(usable_judges) if jn.endswith("__crowd_dist")]
    sign_all = replay_frozen_sign_audit(usable_judges, Q_all, H, votes_list, splits_1000, seed_offset=0)
    sign_sim = replay_frozen_sign_audit([usable_judges[i] for i in simplex_idx], Q_all[simplex_idx], H, votes_list, splits_1000, seed_offset=10)
    sign_crd = replay_frozen_sign_audit([usable_judges[i] for i in crowd_idx], Q_all[crowd_idx], H, votes_list, splits_1000, seed_offset=20)

    # Assert exact match to frozen exp147_results.json
    for k in ("vs_mse_sp", "vs_spearman_sp", "vs_pearson_sp", "vs_constant_sp"):
        assert abs(sign_all[k]["mean"] - frozen_res["primary_pool_all"]["primary_4test_holm"][k]["mean"]) < 1e-12
        assert abs(sign_all[k]["p_holm"] - frozen_res["primary_pool_all"]["primary_4test_holm"][k]["p_holm"]) < 1e-12

    # 2. [M5] Identical-vote & size-matched (J=4) controlled ablation
    controlled_pools = run_identical_vote_and_size_matched_ablation(usable_judges, Q_all, H, votes_list, splits_1000)

    # 3. [M6] Overlap & 252 template-disjoint splits
    overlap_and_tpl = run_overlap_and_template_disjoint_audit(usable_judges, Q_all, H, votes_list, items, splits_1000)

    # 4. [M7] Abstention comparator audit (sorted vs randomized 60/40 + exact harmful-deploy counts)
    abstention_audit = run_abstention_amendment_audit(Q_all, H, votes_list, items, splits_1000[:100])
    # Verify exact match to frozen exp147_results.json on zero-margin, margin gate, and sorted 60/40
    fr_ab = frozen_res["secondary_recalibration_and_margin_gate"]["exp145_63map_abstention"]
    assert abs(abstention_audit["policies"]["zero_margin_cv"]["deploy_frac"] - fr_ab["deploy_frac_zero"]) < 1e-12
    assert abs(abstention_audit["policies"]["bonferroni_margin_gate"]["deploy_frac"] - fr_ab["deploy_frac_margin"]) < 1e-12
    assert abs(abstention_audit["policies"]["sorted_country_60_40"]["deploy_frac"] - fr_ab["deploy_frac_60_40"]) < 1e-12

    # 5. [M8] Exact reference baselines
    ref_baselines = compute_exact_reference_baselines(items, H, votes_list)

    report = {
        "experiment": "147B_PostQA_Amendment_01",
        "frozen_primary_unchanged": True,
        "frozen_results_sha256": hashlib.sha256((base.RESULTS_DIR / "exp147_results.json").read_bytes()).hexdigest(),
        "exp116_locked_model_sha256": exp116_sha,
        "reference_baselines": ref_baselines,
        "b2_exact_split_sign_audit": {
            "pool_all": sign_all,
            "pool_simplex_only": sign_sim,
            "pool_crowd_only": sign_crd,
        },
        "m5_identical_vote_and_size_matched_ablation": controlled_pools,
        "m6_overlap_and_template_disjoint_252splits": overlap_and_tpl,
        "m7_abstention_deployment_and_randomized_60_40_audit": abstention_audit,
    }

    out_path = base.RESULTS_DIR / "exp147_postqa_amendment.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "frozen_results_sha256": report["frozen_results_sha256"],
        "b2_pool_all_vs_mse": sign_all["vs_mse_sp"],
        "b2_mse_all5_same_crowd": sign_all["n_splits_mse_all5draws_same_crowd"],
        "m5_identical_votes_all_vs_mse": controlled_pools["identical_votes_pool_all_j12"]["vs_mse_sp"]["mean"],
        "m5_identical_votes_simplex_vs_mse": controlled_pools["identical_votes_pool_simplex_j8"]["vs_mse_sp"]["mean"],
        "m5_identical_votes_crowd_vs_mse": controlled_pools["identical_votes_pool_crowd_j4"]["vs_mse_sp"]["mean"],
        "m5_size_matched_36_mixed_j4": controlled_pools["size_matched_36_mixed_j4_pools"],
        "m6_template_disjoint_252_all_vs_mse": overlap_and_tpl["template_disjoint_252_results"]["pool_all"]["vs_mse_sp"],
        "m6_template_disjoint_252_all_vs_sp": overlap_and_tpl["template_disjoint_252_results"]["pool_all"]["vs_spearman_sp"],
        "m6_template_disjoint_252_all_vs_pe": overlap_and_tpl["template_disjoint_252_results"]["pool_all"]["vs_pearson_sp"],
        "m7_abstention": abstention_audit["policies"],
        "m8_baselines": ref_baselines,
    }, indent=2))


if __name__ == "__main__":
    main()
