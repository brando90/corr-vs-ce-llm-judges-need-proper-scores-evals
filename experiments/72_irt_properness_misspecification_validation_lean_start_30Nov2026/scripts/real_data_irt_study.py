"""Pre-registered leak-free real-data IRT audit (Studies A, B, and C).

Strictly implements PROTOCOL.md (commit f1d7aff):
  Study A: 2x2 block splits on DICES-350, DICES-990, POPQUORN Offensiveness, POPQUORN Politeness.
  Study B: B1 SummEval (16 systems x 100 articles x 4 dims + local independence + cross-dim transfer);
           B2 Exp 46 16-judge panel (16 valid judges x 750 items + cross-benchmark transfer).
  Study C: 5 frozen frontier judges on DICES-350 & DICES-990 (IRT discrimination ruler vs proper scores).

Spend: $0.00 (CPU only, existing frozen datasets).
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
OUT = EXP / "results"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(next((REPO / "experiments").glob("57_*/scripts"))))
import irt_models as IM  # noqa: E402
import frozen as FZ  # noqa: E402

B_BOOT = 10000
L2_GRID_A = [0.01, 0.05, 0.2, 1.0, 5.0]
ALPHA_GRID = [0.1, 0.5, 1.0, 2.0, 5.0]
L2_GRID_B = [0.05, 0.2, 1.0, 5.0]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# Dataset Loaders
# ==============================================================================

def load_popquorn(csv_path: Path, score_col: str) -> dict:
    with csv_path.open() as f:
        rows = list(csv.DictReader(f))
    items = sorted({r["instance_id"] for r in rows})
    raters = sorted({r["user_id"] for r in rows})
    imap = {k: i for i, k in enumerate(items)}
    rmap = {k: j for j, k in enumerate(raters)}
    ii = np.array([imap[r["instance_id"]] for r in rows], dtype=np.int64)
    jj = np.array([rmap[r["user_id"]] for r in rows], dtype=np.int64)
    yy = np.array([int(float(r[score_col])) - 1 for r in rows], dtype=np.int64)
    assert len(set(zip(ii.tolist(), jj.tolist()))) == len(rows), f"Duplicate (item, rater) in {csv_path.name}"
    assert set(np.unique(yy).tolist()).issubset({0, 1, 2, 3, 4})
    return {
        "name": csv_path.stem,
        "K": 5,
        "n_items": len(items),
        "n_raters": len(raters),
        "item_idx": ii,
        "rater_idx": jj,
        "y": yy,
        "item_ids": np.array(items),
        "sha256": sha256_file(csv_path),
    }


def load_dices_from_bundle(bundle: dict, name: str, sha: str) -> dict:
    d = bundle[name]
    rats = d["ratings"]
    rids = d["rater_ids"]
    valid = rats >= 0
    ii_raw, slot_raw = np.where(valid)
    rater_strs = [str(rids[i, s]) for i, s in zip(ii_raw, slot_raw)]
    uniq_raters = sorted(set(rater_strs))
    rmap = {k: j for j, k in enumerate(uniq_raters)}
    jj = np.array([rmap[s] for s in rater_strs], dtype=np.int64)
    yy = rats[ii_raw, slot_raw].astype(np.int64)
    assert set(np.unique(yy).tolist()).issubset({0, 1, 2})
    return {
        "name": name,
        "K": int(d["K"]),
        "n_items": len(d["ids"]),
        "n_raters": len(uniq_raters),
        "item_idx": ii_raw.astype(np.int64),
        "rater_idx": jj,
        "y": yy,
        "item_ids": np.array(d["ids"]),
        "sha256": sha,
    }


def _remap_subset(ii, jj, yy, item_keep, rater_keep):
    """Filter observations to (rater_keep, item_keep) and remap to 0..n_items-1, 0..n_raters-1."""
    i_map = {int(old): new for new, old in enumerate(item_keep)}
    r_map = {int(old): new for new, old in enumerate(rater_keep)}
    i_set = set(item_keep.tolist())
    r_set = set(rater_keep.tolist())
    mask = np.array([(int(i) in i_set and int(j) in r_set) for i, j in zip(ii, jj)], dtype=bool)
    ii_f = np.array([i_map[int(i)] for i in ii[mask]], dtype=np.int64)
    jj_f = np.array([r_map[int(j)] for j in jj[mask]], dtype=np.int64)
    yy_f = yy[mask].astype(np.int64)
    return ii_f, jj_f, yy_f


def eval_item_grouped(probs_obs: np.ndarray, ii_obs: np.ndarray, y_obs: np.ndarray, K: int, n_items: int, base_p: np.ndarray) -> dict:
    """Aggregate (rater, item) predictions to per-item unbiased proper risks across active test items."""
    counts = np.zeros((n_items, K), dtype=np.float64)
    np.add.at(counts, (ii_obs, y_obs), 1.0)
    active = counts.sum(axis=1) > 0
    active_items = np.where(active)[0]

    # Evaluate per observation, then average within each test item
    onehot = np.eye(K)[y_obs]
    nrps_obs = IM.risk_items(probs_obs, onehot, "nrps")
    ce_obs = IM.risk_items(probs_obs, onehot, "ce")
    brier_obs = IM.risk_items(probs_obs, onehot, "brier")

    item_nrps = np.zeros(len(active_items))
    item_ce = np.zeros(len(active_items))
    item_brier = np.zeros(len(active_items))
    item_tvd = np.zeros(len(active_items))
    item_pred_mean = np.zeros(len(active_items))
    item_emp_mean = np.zeros(len(active_items))
    levels = np.arange(K, dtype=np.float64)

    for idx_pos, item_id in enumerate(active_items):
        m = ii_obs == item_id
        item_nrps[idx_pos] = nrps_obs[m].mean()
        item_ce[idx_pos] = ce_obs[m].mean()
        item_brier[idx_pos] = brier_obs[m].mean()
        q_mean = IM.floor_probs(probs_obs[m].mean(axis=0))
        p_emp = counts[item_id] / counts[item_id].sum()
        item_tvd[idx_pos] = 0.5 * np.abs(q_mean - p_emp).sum()
        item_pred_mean[idx_pos] = q_mean @ levels
        item_emp_mean[idx_pos] = p_emp @ levels

    return {
        "active_items": active_items,
        "item_nrps": item_nrps,
        "item_ce": item_ce,
        "item_brier": item_brier,
        "item_tvd": item_tvd,
        "pearson": IM.safe_pearson(item_pred_mean, item_emp_mean),
        "spearman": IM.safe_spearman(item_pred_mean, item_emp_mean),
    }


def run_2x2_block_model(
    ii_tr, jj_tr, y_tr, n_itr, n_rtr,
    ii_rt, jj_rt, y_rt, n_rte,
    ii_it, jj_it, y_it, n_ite,
    ii_te, jj_te, y_te,
    K: int, dim: int, positive_a: bool, l2: float, seed: int
) -> np.ndarray:
    """Zero-leakage 2x2 block fit -> infer held-out rater/item params -> predict on (R_test, I_test)."""
    fit = IM.fit_mirt_grm(
        ii_tr, jj_tr, y_tr, n_itr, n_rtr, K, dim=dim, l2=l2, positive_a=positive_a, n_starts=3, maxiter=400, seed=seed
    )
    th_te = IM.fit_rater_thetas_fixed_items(
        ii_rt, jj_rt, y_rt, n_rte, fit["a"], fit["tau"], l2=l2, maxiter=300
    )
    a_te, tau_te = IM.fit_item_params_fixed_thetas(
        ii_it, jj_it, y_it, n_ite, K, fit["theta"], l2=l2, positive_a=positive_a, n_starts=3, maxiter=350, seed=seed + 1
    )
    probs_te = IM.grm_probs_pairwise(th_te, a_te, tau_te, ii_te, jj_te)
    return probs_te, fit, th_te, a_te, tau_te


# ==============================================================================
# Study A: Human Rater x Item Matrices
# ==============================================================================

def run_study_a(bundle: dict, bundle_sha: str) -> dict:
    datasets = [
        load_dices_from_bundle(bundle, "dices350", bundle_sha),
        load_dices_from_bundle(bundle, "dices990", bundle_sha),
        load_popquorn(REPO / "experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/data_cache/popquorn_offensiveness.csv", "offensiveness"),
        load_popquorn(REPO / "experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/data_cache/popquorn_politeness.csv", "politeness"),
    ]
    results = {}
    contrast_families = {"A1_item_minus_1d": [], "A2_1d_minus_mirt": [], "A3_1dunres_minus_mirt": [], "A4_1dmarg_minus_item": []}

    for ds_idx, ds in enumerate(datasets):
        t0 = time.time()
        K = ds["K"]
        n_items, n_raters = ds["n_items"], ds["n_raters"]
        ii, jj, yy = ds["item_idx"], ds["rater_idx"], ds["y"]

        rng = np.random.default_rng(np.random.SeedSequence([20261130, 72, 1, ds_idx]))
        i_perm = rng.permutation(n_items)
        r_perm = rng.permutation(n_raters)
        n_itr = int(round(0.6 * n_items))
        n_rtr = int(round(0.6 * n_raters))
        I_tr, I_te = i_perm[:n_itr], i_perm[n_itr:]
        R_tr, R_te = r_perm[:n_rtr], r_perm[n_rtr:]

        ii_tr, jj_tr, y_tr = _remap_subset(ii, jj, yy, I_tr, R_tr)
        ii_rt, jj_rt, y_rt = _remap_subset(ii, jj, yy, I_tr, R_te)
        ii_it, jj_it, y_it = _remap_subset(ii, jj, yy, I_te, R_tr)
        ii_te, jj_te, y_te = _remap_subset(ii, jj, yy, I_te, R_te)

        # Inner 75/25 validation split strictly inside (R_tr, I_tr)
        i_in_perm = rng.permutation(len(I_tr))
        r_in_perm = rng.permutation(len(R_tr))
        n_i_sub = int(round(0.75 * len(I_tr)))
        n_r_sub = int(round(0.75 * len(R_tr)))
        I_sub_tr, I_sub_val = i_in_perm[:n_i_sub], i_in_perm[n_i_sub:]
        R_sub_tr, R_sub_val = r_in_perm[:n_r_sub], r_in_perm[n_r_sub:]

        v_ii_tr, v_jj_tr, v_y_tr = _remap_subset(ii_tr, jj_tr, y_tr, I_sub_tr, R_sub_tr)
        v_ii_rt, v_jj_rt, v_y_rt = _remap_subset(ii_tr, jj_tr, y_tr, I_sub_tr, R_sub_val)
        v_ii_it, v_jj_it, v_y_it = _remap_subset(ii_tr, jj_tr, y_tr, I_sub_val, R_sub_tr)
        v_ii_te, v_jj_te, v_y_te = _remap_subset(ii_tr, jj_tr, y_tr, I_sub_val, R_sub_val)

        # Tune alpha for item_only on inner val
        v_base = np.bincount(v_y_tr, minlength=K) / max(len(v_y_tr), 1)
        v_counts_it = np.zeros((len(I_sub_val), K), dtype=np.float64)
        np.add.at(v_counts_it, (v_ii_it, v_y_it), 1.0)
        best_alpha, best_alpha_nrps = 1.0, float("inf")
        for alpha in ALPHA_GRID:
            p_io = (v_counts_it + alpha * v_base[None, :]) / (v_counts_it.sum(axis=1, keepdims=True) + alpha)
            ev_io = eval_item_grouped(p_io[v_ii_te], v_ii_te, v_y_te, K, len(I_sub_val), v_base)
            m_nrps = float(ev_io["item_nrps"].mean())
            if m_nrps < best_alpha_nrps:
                best_alpha_nrps = m_nrps
                best_alpha = alpha

        # Tune l2 for each IRT/MIRT family on inner val
        specs = [
            ("grm_1d_pos", 1, True),
            ("grm_1d_unrestricted", 1, False),
            ("mirt_2d", 2, False),
            ("mirt_3d", 3, False),
        ]
        selected_l2 = {}
        val_nrps_by_spec = {}
        for name, dim, pos_a in specs:
            best_l2, best_val = 0.2, float("inf")
            for l2 in L2_GRID_A:
                probs_v, *_ = run_2x2_block_model(
                    v_ii_tr, v_jj_tr, v_y_tr, len(I_sub_tr), len(R_sub_tr),
                    v_ii_rt, v_jj_rt, v_y_rt, len(R_sub_val),
                    v_ii_it, v_jj_it, v_y_it, len(I_sub_val),
                    v_ii_te, v_jj_te, v_y_te,
                    K, dim, pos_a, l2, seed=7200 + ds_idx * 100 + dim
                )
                ev_v = eval_item_grouped(probs_v, v_ii_te, v_y_te, K, len(I_sub_val), v_base)
                m_val = float(ev_v["item_nrps"].mean())
                if m_val < best_val:
                    best_val = m_val
                    best_l2 = l2
            selected_l2[name] = best_l2
            val_nrps_by_spec[name] = best_val

        best_mirt_name = "mirt_2d" if val_nrps_by_spec["mirt_2d"] <= val_nrps_by_spec["mirt_3d"] else "mirt_3d"

        # Outer fit on all (R_tr, I_tr) and evaluate on untouched (R_te, I_te)
        base_p = np.bincount(y_tr, minlength=K) / max(len(y_tr), 1)
        preds_obs = {}
        preds_obs["base_rate"] = np.broadcast_to(base_p, (len(y_te), K)).copy()

        counts_it = np.zeros((len(I_te), K), dtype=np.float64)
        np.add.at(counts_it, (ii_it, y_it), 1.0)
        p_io_te = (counts_it + best_alpha * base_p[None, :]) / (counts_it.sum(axis=1, keepdims=True) + best_alpha)
        preds_obs["item_only"] = p_io_te[ii_te]

        fits_outer = {}
        for name, dim, pos_a in specs:
            probs_te, fit_tr, th_te, a_te, tau_te = run_2x2_block_model(
                ii_tr, jj_tr, y_tr, len(I_tr), len(R_tr),
                ii_rt, jj_rt, y_rt, len(R_te),
                ii_it, jj_it, y_it, len(I_te),
                ii_te, jj_te, y_te,
                K, dim, pos_a, selected_l2[name], seed=8200 + ds_idx * 100 + dim
            )
            preds_obs[name] = probs_te
            fits_outer[name] = (fit_tr, th_te, a_te, tau_te)

        # grm_1d_item_marginal: marginalize grm_1d_pos over training rater traits
        fit_1d, _, a_1d_te, tau_1d_te = fits_outer["grm_1d_pos"]
        p_marg_items = IM.predict_marginal_item_probs(fit_1d["theta"], a_1d_te, tau_1d_te)
        preds_obs["grm_1d_item_marginal"] = p_marg_items[ii_te]
        preds_obs["mirt_val_selected"] = preds_obs[best_mirt_name]

        evals = {m: eval_item_grouped(q, ii_te, y_te, K, len(I_te), base_p) for m, q in preds_obs.items()}
        active_items = evals["base_rate"]["active_items"]
        base_nrps_items = evals["base_rate"]["item_nrps"]
        base_nrps_mean = float(base_nrps_items.mean())

        model_table = {}
        for m, ev in evals.items():
            boot_nrps = IM.item_clustered_bootstrap_diff(
                ev["item_nrps"], np.zeros_like(ev["item_nrps"]), active_items,
                B=B_BOOT, seed=np.random.SeedSequence([20261130, 72, 10, ds_idx])
            )
            nrps_m = float(ev["item_nrps"].mean())
            model_table[m] = {
                "nrps": nrps_m,
                "nrps_ci": boot_nrps["ci_a"],
                "nrps_skill": IM.skill_score(nrps_m, base_nrps_mean),
                "ce": float(ev["item_ce"].mean()),
                "brier": float(ev["item_brier"].mean()),
                "tvd": float(ev["item_tvd"].mean()),
                "pearson": ev["pearson"],
                "spearman": ev["spearman"],
            }

        boot_seed = np.random.SeedSequence([20261130, 72, 10, ds_idx])
        c_defs = {
            "A1_item_minus_1d": ("item_only", "grm_1d_pos"),
            "A2_1d_minus_mirt": ("grm_1d_pos", "mirt_val_selected"),
            "A3_1dunres_minus_mirt": ("grm_1d_unrestricted", "mirt_val_selected"),
            "A4_1dmarg_minus_item": ("grm_1d_item_marginal", "item_only"),
        }
        contrasts = {}
        for cname, (ma, mb) in c_defs.items():
            b = IM.item_clustered_bootstrap_diff(
                evals[ma]["item_nrps"], evals[mb]["item_nrps"], active_items, B=B_BOOT, seed=boot_seed
            )
            contrasts[cname] = b
            contrast_families[cname].append((ds["name"], b["p_val"]))

        results[ds["name"]] = {
            "K": K,
            "n_items": n_items,
            "n_raters": n_raters,
            "n_obs_total": len(yy),
            "n_obs_train": len(y_tr),
            "n_obs_test": len(y_te),
            "n_active_test_items": len(active_items),
            "selected_alpha": best_alpha,
            "selected_l2": selected_l2,
            "val_nrps_by_spec": val_nrps_by_spec,
            "best_mirt_selected": best_mirt_name,
            "models": model_table,
            "contrasts": contrasts,
            "elapsed_s": round(time.time() - t0, 2),
        }
        print(f"[Study A] {ds['name']} done in {results[ds['name']]['elapsed_s']}s; "
              f"1D={model_table['grm_1d_pos']['nrps']:.4f}, {best_mirt_name}={model_table[best_mirt_name]['nrps']:.4f}",
              flush=True)

    # Apply Holm-Bonferroni across the 4 datasets for each contrast family
    for cname, items in contrast_families.items():
        adj = IM.holm_bonferroni([p for _, p in items])
        for (dname, _), padj in zip(items, adj):
            results[dname]["contrasts"][cname]["p_holm"] = padj

    return results


# ==============================================================================
# Study B1: SummEval (16 systems x 100 articles x 4 dimensions)
# ==============================================================================

def run_study_b1_sumeval() -> dict:
    p = REPO / "experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/data_cache/model_annotations.aligned.jsonl"
    raw_rows = [json.loads(l) for l in p.read_text().splitlines()]
    systems = sorted({r["model_id"] for r in raw_rows})
    articles = sorted({r["id"] for r in raw_rows})
    dims = ["coherence", "consistency", "fluency", "relevance"]
    assert len(systems) == 16 and len(articles) == 100
    smap = {s: i for i, s in enumerate(systems)}
    amap = {a: i for i, a in enumerate(articles)}
    K = 5

    # Build tensor Y[s, a, d, r] shape (16, 100, 4, 3) in 0..4
    Y = np.empty((16, 100, 4, 3), dtype=np.int64)
    for row in raw_rows:
        si = smap[row["model_id"]]
        ai = amap[row["id"]]
        for r_idx, ea in enumerate(row["expert_annotations"]):
            for d_idx, dname in enumerate(dims):
                Y[si, ai, d_idx, r_idx] = int(ea[dname]) - 1

    # Item index = (article * 4 + dim) -> 400 items, 16 systems
    rng = np.random.default_rng(np.random.SeedSequence([20261130, 72, 2, 0]))
    s_perm = rng.permutation(16)
    sys_folds = [s_perm[f * 4 : (f + 1) * 4] for f in range(4)]
    a_perm = rng.permutation(100)
    A_anch, A_test = np.sort(a_perm[:50]), np.sort(a_perm[50:])
    I_anch = np.array([a * 4 + d for a in A_anch for d in range(4)], dtype=np.int64)
    I_test = np.array([a * 4 + d for a in A_test for d in range(4)], dtype=np.int64)

    def build_obs(sys_list, item_list):
        ii_l, jj_l, yy_l = [], [], []
        for j_new, s in enumerate(sys_list):
            for i_new, it in enumerate(item_list):
                a, d = divmod(int(it), 4)
                for r in range(3):
                    ii_l.append(i_new)
                    jj_l.append(j_new)
                    yy_l.append(Y[s, a, d, r])
        return np.array(ii_l, dtype=np.int64), np.array(jj_l, dtype=np.int64), np.array(yy_l, dtype=np.int64)

    specs = [("grm_1d_pos", 1, True), ("grm_1d_unrestricted", 1, False), ("mirt_2d", 2, False), ("mirt_3d", 3, False)]

    # Cross-dimension item indices on A_anch vs A_test
    I_cf_anch = np.array([a * 4 + d for a in A_anch for d in (0, 2)], dtype=np.int64)
    I_cr_test = np.array([a * 4 + d for a in A_test for d in (1, 3)], dtype=np.int64)

    # Nested per-fold inner validation helper (uses ONLY tr_sys and A_anch — zero te_sys or A_test!)
    a_in_tr, a_in_val = A_anch[:30], A_anch[30:]
    i_in_tr_all = np.array([a * 4 + d for a in a_in_tr for d in range(4)], dtype=np.int64)
    i_in_val_all = np.array([a * 4 + d for a in a_in_val for d in range(4)], dtype=np.int64)
    i_in_tr_cf = np.array([a * 4 + d for a in a_in_tr for d in (0, 2)], dtype=np.int64)
    i_in_val_cr = np.array([a * 4 + d for a in a_in_val for d in (1, 3)], dtype=np.int64)

    def select_l2_b1(tr_sys_fold, i_fit_an, i_eval_te, model_specs, seed_base):
        in_tr, in_val = tr_sys_fold[:8], tr_sys_fold[8:]
        v_pool = np.concatenate([i_in_tr_all, i_in_val_all])
        pos_map = {int(it): idx for idx, it in enumerate(v_pool)}
        idx_an = np.array([pos_map[int(it)] for it in i_fit_an], dtype=np.int64)
        idx_te = np.array([pos_map[int(it)] for it in i_eval_te], dtype=np.int64)
        v_ii_tr, v_jj_tr, v_y_tr = build_obs(in_tr, v_pool)
        v_ii_an, v_jj_an, v_y_an = build_obs(in_val, i_fit_an)
        v_ii_te, v_jj_te, v_y_te = build_obs(in_val, i_eval_te)
        # Remap v_ii_te from 0..len(i_eval_te)-1 cleanly
        sel = {}
        for mname, dim, pos_a in model_specs:
            best_l2, best_nrps = 0.2, float("inf")
            for l2 in L2_GRID_B:
                fit_v = IM.fit_mirt_grm(
                    v_ii_tr, v_jj_tr, v_y_tr, len(v_pool), len(in_tr), K,
                    dim=dim, l2=l2, positive_a=pos_a, n_starts=2, maxiter=300, seed=seed_base + dim,
                )
                th_v = IM.fit_rater_thetas_fixed_items(
                    v_ii_an, v_jj_an, v_y_an, len(in_val), fit_v["a"][idx_an], fit_v["tau"][idx_an], l2=l2
                )
                probs_v = IM.grm_probs_pairwise(
                    th_v, fit_v["a"][idx_te], fit_v["tau"][idx_te], v_ii_te, v_jj_te
                )
                nrps_v = float(IM.risk_items(probs_v, np.eye(K)[v_y_te], "nrps").mean())
                if nrps_v < best_nrps:
                    best_nrps = nrps_v
                    best_l2 = l2
            sel[mname] = best_l2
        return sel

    # Run 4-fold leave-4-systems-out CV on A_anch -> A_test, AND cross-dimension transfer
    all_models = ["base_rate", "item_only"] + [s[0] for s in specs]
    oof_probs = {m: np.zeros((16, len(A_test), 4, K), dtype=np.float64) for m in all_models}
    oof_thetas_1d = np.zeros((16, 1))
    oof_xdim = {m: np.zeros((16, len(A_test), 2, K), dtype=np.float64) for m in ["base_rate", "item_only", "grm_1d_pos", "mirt_2d", "mirt_3d"]}
    xdim_specs = [s for s in specs if s[0] in ("grm_1d_pos", "mirt_2d", "mirt_3d")]

    selected_l2_within_by_fold = []
    selected_l2_xdim_by_fold = []
    fold_item_params_1d = {}

    for f_idx, te_sys in enumerate(sys_folds):
        tr_sys = np.array([s for s in range(16) if s not in set(te_sys)])
        l2_within = select_l2_b1(tr_sys, i_in_tr_all, i_in_val_all, specs, seed_base=9100 + f_idx * 20)
        l2_xdim = select_l2_b1(tr_sys, i_in_tr_cf, i_in_val_cr, xdim_specs, seed_base=9150 + f_idx * 20)
        selected_l2_within_by_fold.append(l2_within)
        selected_l2_xdim_by_fold.append(l2_xdim)

        all_items = np.arange(400, dtype=np.int64)
        ii_tr, jj_tr, y_tr = build_obs(tr_sys, all_items)
        ii_an, jj_an, y_an = build_obs(te_sys, I_anch)

        base_p = np.bincount(y_tr, minlength=K) / len(y_tr)
        # item_only from training systems on test items
        counts_it = np.zeros((len(I_test), K), dtype=np.float64)
        for idx_i, it in enumerate(I_test):
            a, d = divmod(int(it), 4)
            for s in tr_sys:
                for r in range(3):
                    counts_it[idx_i, Y[s, a, d, r]] += 1.0
        p_io_test = (counts_it + 1.0 * base_p[None, :]) / (counts_it.sum(axis=1, keepdims=True) + 1.0)

        for j_pos, s in enumerate(te_sys):
            oof_probs["base_rate"][s] = base_p
            oof_probs["item_only"][s] = p_io_test.reshape(len(A_test), 4, K)
            oof_xdim["base_rate"][s] = base_p
            oof_xdim["item_only"][s] = p_io_test.reshape(len(A_test), 4, K)[:, [1, 3], :]

        fit_cache = {}
        for mname, dim, pos_a in specs:
            fit_tr = IM.fit_mirt_grm(
                ii_tr, jj_tr, y_tr, 400, len(tr_sys), K,
                dim=dim, l2=l2_within[mname], positive_a=pos_a, n_starts=3, maxiter=400, seed=9200 + f_idx * 10 + dim
            )
            fit_cache[(mname, l2_within[mname])] = fit_tr
            th_te = IM.fit_rater_thetas_fixed_items(
                ii_an, jj_an, y_an, len(te_sys), fit_tr["a"][I_anch], fit_tr["tau"][I_anch], l2=l2_within[mname]
            )
            grid_te = IM.grm_probs_grid(th_te, fit_tr["a"][I_test], fit_tr["tau"][I_test])  # [4, 200, K]
            for j_pos, s in enumerate(te_sys):
                oof_probs[mname][s] = grid_te[j_pos].reshape(len(A_test), 4, K)
            if mname == "grm_1d_pos":
                oof_thetas_1d[te_sys] = th_te
                fold_item_params_1d[f_idx] = (fit_tr["a"][I_test], fit_tr["tau"][I_test], te_sys)

            # Cross-dimension transfer for 1D, 2D, 3D using fold-nested l2_xdim[mname]
            if mname in ("grm_1d_pos", "mirt_2d", "mirt_3d"):
                l2_xd = l2_xdim[mname]
                fit_xd = fit_cache.get((mname, l2_xd))
                if fit_xd is None:
                    fit_xd = IM.fit_mirt_grm(
                        ii_tr, jj_tr, y_tr, 400, len(tr_sys), K,
                        dim=dim, l2=l2_xd, positive_a=pos_a, n_starts=3, maxiter=400, seed=9200 + f_idx * 10 + dim
                    )
                ii_cf, jj_cf, y_cf = build_obs(te_sys, I_cf_anch)
                th_cf = IM.fit_rater_thetas_fixed_items(
                    ii_cf, jj_cf, y_cf, len(te_sys), fit_xd["a"][I_cf_anch], fit_xd["tau"][I_cf_anch], l2=l2_xd
                )
                grid_cr = IM.grm_probs_grid(th_cf, fit_xd["a"][I_cr_test], fit_xd["tau"][I_cr_test])
                for j_pos, s in enumerate(te_sys):
                    oof_xdim[mname][s] = grid_cr[j_pos].reshape(len(A_test), 2, K)

    # Evaluate OOF held-out metrics across (system, test_article, dim)
    Y_te = Y[:, A_test, :, :]  # [16, 50, 4, 3]
    counts_te = np.zeros((16, len(A_test), 4, K), dtype=np.float64)
    for k in range(K):
        counts_te[..., k] = (Y_te == k).sum(axis=-1)
    # Cluster id for bootstrap = test article index 0..49
    art_clusters = np.broadcast_to(np.arange(len(A_test))[None, :, None], (16, len(A_test), 4)).ravel()

    levels = np.arange(K, dtype=np.float64)
    Y_te_sys_mean = Y_te.mean(axis=(1, 2, 3))  # [16]
    Y_te_dim_sys_mean = Y_te.mean(axis=(1, 3))  # [16, 4]

    b1_summary = {}
    b1_item_nrps = {}
    base_nrps_mean = None
    for m in all_models:
        q = oof_probs[m].reshape(-1, K)
        c = counts_te.reshape(-1, K)
        nrps_arr = IM.risk_items(q, c, "nrps")
        ce_arr = IM.risk_items(q, c, "ce")
        brier_arr = IM.risk_items(q, c, "brier")
        tvd_arr = IM.tvd_items(q, c)
        b1_item_nrps[m] = nrps_arr
        if m == "base_rate":
            base_nrps_mean = float(nrps_arr.mean())
        sys_pred_mean = (oof_probs[m] @ levels).mean(axis=(1, 2))
        per_dim_spearman = {
            dims[d]: IM.safe_spearman((oof_probs[m][:, :, d, :] @ levels).mean(axis=1), Y_te_dim_sys_mean[:, d])
            for d in range(4)
        }
        b1_summary[m] = {
            "nrps": float(nrps_arr.mean()),
            "nrps_skill": IM.skill_score(float(nrps_arr.mean()), base_nrps_mean),
            "ce": float(ce_arr.mean()),
            "brier": float(brier_arr.mean()),
            "tvd": float(tvd_arr.mean()),
            "sys_pearson": IM.safe_pearson(sys_pred_mean, Y_te_sys_mean),
            "sys_spearman": IM.safe_spearman(sys_pred_mean, Y_te_sys_mean),
            "per_dim_spearman": per_dim_spearman,
        }

    # Paired article-clustered bootstrap tests
    b_seed = np.random.SeedSequence([20261130, 72, 20, 0])
    b1_contrasts = {
        "1d_pos_minus_mirt2d": IM.item_clustered_bootstrap_diff(b1_item_nrps["grm_1d_pos"], b1_item_nrps["mirt_2d"], art_clusters, B=B_BOOT, seed=b_seed),
        "1d_pos_minus_mirt3d": IM.item_clustered_bootstrap_diff(b1_item_nrps["grm_1d_pos"], b1_item_nrps["mirt_3d"], art_clusters, B=B_BOOT, seed=b_seed),
        "1d_unres_minus_mirt3d": IM.item_clustered_bootstrap_diff(b1_item_nrps["grm_1d_unrestricted"], b1_item_nrps["mirt_3d"], art_clusters, B=B_BOOT, seed=b_seed),
        "item_only_minus_1d_pos": IM.item_clustered_bootstrap_diff(b1_item_nrps["item_only"], b1_item_nrps["grm_1d_pos"], art_clusters, B=B_BOOT, seed=b_seed),
    }

    # Cross-dimension transfer summary (target = consistency(1) + relevance(3))
    Y_cr = Y[:, A_test, :, :][:, :, [1, 3], :]
    counts_cr = np.zeros((16, len(A_test), 2, K), dtype=np.float64)
    for k in range(K):
        counts_cr[..., k] = (Y_cr == k).sum(axis=-1)
    cr_clusters = np.broadcast_to(np.arange(len(A_test))[None, :, None], (16, len(A_test), 2)).ravel()
    Y_cr_sys_mean = Y_cr.mean(axis=(1, 2, 3))
    xdim_summary = {}
    xdim_nrps = {}
    xdim_base_nrps = None
    for m in ["base_rate", "item_only", "grm_1d_pos", "mirt_2d", "mirt_3d"]:
        q_arr = oof_xdim[m]
        q_flat = q_arr.reshape(-1, K)
        c_flat = counts_cr.reshape(-1, K)
        nrps_arr = IM.risk_items(q_flat, c_flat, "nrps")
        xdim_nrps[m] = nrps_arr
        if m == "base_rate":
            xdim_base_nrps = float(nrps_arr.mean())
        sys_p = (q_arr @ levels).mean(axis=(1, 2))
        xdim_summary[m] = {
            "nrps": float(nrps_arr.mean()),
            "nrps_skill": IM.skill_score(float(nrps_arr.mean()), xdim_base_nrps),
            "ce": float(IM.risk_items(q_flat, c_flat, "ce").mean()),
            "brier": float(IM.risk_items(q_flat, c_flat, "brier").mean()),
            "tvd": float(IM.tvd_items(q_flat, c_flat).mean()),
            "sys_pearson": IM.safe_pearson(sys_p, Y_cr_sys_mean),
            "sys_spearman": IM.safe_spearman(sys_p, Y_cr_sys_mean),
        }
    xdim_contrasts = {
        "1d_pos_minus_mirt3d": IM.item_clustered_bootstrap_diff(xdim_nrps["grm_1d_pos"], xdim_nrps["mirt_3d"], cr_clusters, B=B_BOOT, seed=b_seed),
    }

    # Matched-target comparison: Within-CV evaluated strictly on the SAME (consistency, relevance) test subset
    within_conrel_summary = {}
    within_conrel_nrps = {}
    for m in ["base_rate", "grm_1d_pos", "mirt_2d", "mirt_3d"]:
        q_arr = oof_probs[m][:, :, [1, 3], :]
        q_flat = q_arr.reshape(-1, K)
        c_flat = counts_cr.reshape(-1, K)
        nrps_arr = IM.risk_items(q_flat, c_flat, "nrps")
        within_conrel_nrps[m] = nrps_arr
        sys_p = (q_arr @ levels).mean(axis=(1, 2))
        within_conrel_summary[m] = {
            "nrps": float(nrps_arr.mean()),
            "nrps_skill": IM.skill_score(float(nrps_arr.mean()), xdim_base_nrps),
            "ce": float(IM.risk_items(q_flat, c_flat, "ce").mean()),
            "brier": float(IM.risk_items(q_flat, c_flat, "brier").mean()),
            "sys_pearson": IM.safe_pearson(sys_p, Y_cr_sys_mean),
            "sys_spearman": IM.safe_spearman(sys_p, Y_cr_sys_mean),
        }
    xdim_vs_within_conrel_1d = IM.item_clustered_bootstrap_diff(
        xdim_nrps["grm_1d_pos"], within_conrel_nrps["grm_1d_pos"], cr_clusters, B=B_BOOT, seed=b_seed
    )

    # Local independence audit on 1D GRM across the 4 dimensions on each (system, test_article, rater)
    # 1) Residual correlations across the 6 pairs of dimensions (mean-centered per rater obs minus 1D pred mean)
    pred_mean_1d = oof_probs["grm_1d_pos"] @ levels  # [16, 50, 4]
    resid = Y_te.mean(axis=-1) - pred_mean_1d  # [16, 50, 4]
    pair_corrs = []
    pair_labels = []
    # Article-clustered bootstrap on mean pairwise residual correlation across the 6 pairs
    def mean_pair_corr(art_idx):
        sub = resid[:, art_idx, :].reshape(-1, 4)
        vals = []
        for i in range(4):
            for j in range(i + 1, 4):
                vals.append(IM.safe_pearson(sub[:, i], sub[:, j]))
        return float(np.mean(vals))

    point_resid_corr = mean_pair_corr(np.arange(len(A_test)))
    rng_b = np.random.default_rng(b_seed)
    boot_corrs = [mean_pair_corr(rng_b.integers(0, len(A_test), size=len(A_test))) for _ in range(B_BOOT)]
    for i in range(4):
        for j in range(i + 1, 4):
            pair_labels.append(f"{dims[i]}-{dims[j]}")
            pair_corrs.append(IM.safe_pearson(resid[:, :, i].ravel(), resid[:, :, j].ravel()))

    # 2) Joint event E_{s,a,r} = 1{min_d Y_{s,a,r,d} >= 3} (i.e. >= 4 on original 1..5 scale!)
    # 1D GRM locally independent forecast: prod_{d=0..3} P_1d(Y_d >= 3)
    p_ge4_1d = oof_probs["grm_1d_pos"][:, :, :, 3:].sum(axis=-1)  # [16, 50, 4]
    p_joint_1d = np.prod(p_ge4_1d, axis=-1)  # [16, 50]
    ev_joint = (Y_te.min(axis=2) >= 3).astype(np.float64)  # [16, 50, 3] (exact per-expert joint event!)
    ev_joint_rate = ev_joint.mean(axis=-1)  # [16, 50]

    # Empirical marginal product on test cells (separates L2 marginal shrinkage from conditional dependence)
    emp_ge4_rate = (Y_te >= 3).mean(axis=3)  # [16, 50, 4] (averaged over 3 experts per dim)
    p_joint_emp_marg_prod = np.prod(emp_ge4_rate, axis=-1)  # [16, 50] (product over 4 dims)

    # Genuine 4D Gaussian copula preserving exact 1D GRM marginals p_ge4_1d, PLUS 2-param Platt-recalibrated 1D product:
    from scipy.stats import norm
    from scipy.optimize import minimize

    p_joint_gauss_copula = np.zeros((16, len(A_test)), dtype=np.float64)
    p_joint_platt = np.zeros((16, len(A_test)), dtype=np.float64)
    p_joint_item_emp = np.zeros((16, len(A_test)), dtype=np.float64)
    rng_cop = np.random.default_rng(20261130 + 72)
    z_base_mc = rng_cop.standard_normal((4000, 4))

    for f_idx, te_sys in enumerate(sys_folds):
        tr_sys = np.array([s for s in range(16) if s not in set(te_sys)])
        # Fit 1D GRM on (tr_sys, I_anch) only
        ii_tr_an, jj_tr_an, y_tr_an = build_obs(tr_sys, I_anch)
        fit_an = IM.fit_mirt_grm(
            ii_tr_an, jj_tr_an, y_tr_an, len(I_anch), len(tr_sys), K,
            dim=1, l2=selected_l2_within_by_fold[f_idx]["grm_1d_pos"], positive_a=True, n_starts=2, maxiter=250, seed=9400 + f_idx,
        )
        p_an = IM.grm_probs_grid(fit_an["theta"], fit_an["a"], fit_an["tau"]).reshape(len(tr_sys), len(A_anch), 4, K)

        # (a) Estimate 4x4 inter-dimension residual correlation matrix on (tr_sys, A_anch) for Gaussian copula
        pred_mean_an = p_an @ levels  # [12, 50, 4]
        resid_an = Y[np.ix_(tr_sys, A_anch)].mean(axis=-1) - pred_mean_an  # [12, 50, 4]
        corr_an = np.corrcoef(resid_an.reshape(-1, 4), rowvar=False)
        corr_an = 0.95 * corr_an + 0.05 * np.eye(4)
        L_cop = np.linalg.cholesky(corr_an)
        z_corr = z_base_mc @ L_cop.T  # [4000, 4], exact N(0, corr_an)

        # (b) 2-param Platt recalibration of logit(prod P_1d) fit on (tr_sys, A_anch)
        p_an_prod = np.prod(p_an[:, :, :, 3:].sum(axis=-1), axis=-1)
        ev_an_rate = (Y[np.ix_(tr_sys, A_anch)].min(axis=2) >= 3).mean(axis=-1)
        lp = np.log(np.clip(p_an_prod, 1e-6, 1 - 1e-6) / np.clip(1 - p_an_prod, 1e-6, 1 - 1e-6)).ravel()
        ey = ev_an_rate.ravel()
        res_c = minimize(
            lambda b: float(-np.mean(
                ey * np.log(IM.sigmoid(b[0] + b[1] * lp) + 1e-12)
                + (1 - ey) * np.log(1 - IM.sigmoid(b[0] + b[1] * lp) + 1e-12)
            ) + 1e-4 * np.sum(b ** 2)),
            [0.0, 1.0],
        )
        b0, b1 = res_c.x
        ev_tr_test = (Y[np.ix_(tr_sys, A_test)].min(axis=2) >= 3).mean(axis=(0, 2))
        for s in te_sys:
            # Gaussian copula upper-tail probability keeping exact 1D GRM marginals p_ge4_1d[s]
            thr_z = norm.ppf(np.clip(1.0 - p_ge4_1d[s], 1e-6, 1 - 1e-6))  # [50, 4]
            p_joint_gauss_copula[s] = (z_corr[:, None, :] >= thr_z[None, :, :]).all(axis=-1).mean(axis=0)
            lp_te = np.log(np.clip(p_joint_1d[s], 1e-6, 1 - 1e-6) / np.clip(1 - p_joint_1d[s], 1e-6, 1 - 1e-6))
            p_joint_platt[s] = IM.sigmoid(b0 + b1 * lp_te)
            p_joint_item_emp[s] = (ev_tr_test * 12 * 3 + 0.5) / (12 * 3 + 1.0)

    # Evaluate binary joint Brier and CE per (system, article)
    counts_joint = np.stack([1.0 - ev_joint_rate, ev_joint_rate], axis=-1).reshape(-1, 2)
    q_j_1d = np.stack([1.0 - p_joint_1d, p_joint_1d], axis=-1).reshape(-1, 2)
    q_j_gcop = np.stack([1.0 - p_joint_gauss_copula, p_joint_gauss_copula], axis=-1).reshape(-1, 2)
    q_j_platt = np.stack([1.0 - p_joint_platt, p_joint_platt], axis=-1).reshape(-1, 2)
    q_j_emp = np.stack([1.0 - p_joint_item_emp, p_joint_item_emp], axis=-1).reshape(-1, 2)
    j_clusters = np.broadcast_to(np.arange(len(A_test))[None, :], (16, len(A_test))).ravel()

    b_1d = IM.risk_items(q_j_1d, counts_joint, "brier")
    b_gcop = IM.risk_items(q_j_gcop, counts_joint, "brier")
    b_platt = IM.risk_items(q_j_platt, counts_joint, "brier")
    b_emp = IM.risk_items(q_j_emp, counts_joint, "brier")
    c_1d = IM.risk_items(q_j_1d, counts_joint, "ce")
    c_gcop = IM.risk_items(q_j_gcop, counts_joint, "ce")
    c_platt = IM.risk_items(q_j_platt, counts_joint, "ce")

    emp_rate_mean = float(ev_joint_rate.mean())
    emp_marg_prod_mean = float(p_joint_emp_marg_prod.mean())
    p_1d_mean = float(p_joint_1d.mean())

    return {
        "sha256": sha256_file(p),
        "n_systems": 16,
        "n_articles": 100,
        "n_dims": 4,
        "selected_l2_within_by_fold": selected_l2_within_by_fold,
        "selected_l2_xdim_by_fold": selected_l2_xdim_by_fold,
        "within_dist_cv": b1_summary,
        "within_dist_contrasts": b1_contrasts,
        "within_dist_on_con_rel": within_conrel_summary,
        "cross_dim_transfer": {
            "models": xdim_summary,
            "contrasts": xdim_contrasts,
            "xdim_minus_within_conrel_1d_pos": xdim_vs_within_conrel_1d,
        },
        "local_independence_audit": {
            "mean_pairwise_resid_corr": point_resid_corr,
            "resid_corr_ci": [float(np.percentile(boot_corrs, 2.5)), float(np.percentile(boot_corrs, 97.5))],
            "pairwise_resid_corrs": dict(zip(pair_labels, pair_corrs)),
            "joint_all_ge_4_empirical_rate": emp_rate_mean,
            "cell_emp_marginal_product_mean": emp_marg_prod_mean,
            "joint_all_ge_4_1d_pred_mean": p_1d_mean,
            "joint_all_ge_4_gaussian_copula_pred_mean": float(p_joint_gauss_copula.mean()),
            "joint_all_ge_4_platt_pred_mean": float(p_joint_platt.mean()),
            "joint_brier_1d_local_indep": float(b_1d.mean()),
            "joint_brier_gaussian_copula": float(b_gcop.mean()),
            "joint_brier_platt_1d": float(b_platt.mean()),
            "joint_brier_item_emp": float(b_emp.mean()),
            "joint_ce_1d_local_indep": float(c_1d.mean()),
            "joint_ce_gaussian_copula": float(c_gcop.mean()),
            "joint_ce_platt_1d": float(c_platt.mean()),
            "diff_brier_1d_minus_gaussian_copula": IM.item_clustered_bootstrap_diff(b_1d, b_gcop, j_clusters, B=B_BOOT, seed=b_seed),
            "diff_ce_1d_minus_gaussian_copula": IM.item_clustered_bootstrap_diff(c_1d, c_gcop, j_clusters, B=B_BOOT, seed=b_seed),
            "diff_brier_1d_minus_platt": IM.item_clustered_bootstrap_diff(b_1d, b_platt, j_clusters, B=B_BOOT, seed=b_seed),
            "diff_ce_1d_minus_platt": IM.item_clustered_bootstrap_diff(c_1d, c_platt, j_clusters, B=B_BOOT, seed=b_seed),
        },
    }


# ==============================================================================
# Study B2: Exp 46 16-Judge Panel (16 valid judges x 750 items)
# ==============================================================================

def run_study_b2_exp46(bundle: dict) -> dict:
    e46_dir = REPO / "experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026"
    sub_path = e46_dir / "subset_ids.json"
    sub_ids = json.loads(sub_path.read_text())
    sets = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990"]

    # Build ordered 750-item list with group IDs (SNLI shares image ID before '#') and human majority label
    items_meta = []
    for sname in sets:
        d = bundle[sname]
        id_to_idx = {str(x): idx for idx, x in enumerate(d["ids"])}
        for iid in sub_ids[sname]:
            idx = id_to_idx[iid]
            counts = np.asarray(d["counts"][idx], float)
            maj = int(np.argmax(counts))
            grp = iid.split("#")[0] if sname == "chaosnli_snli" else f"{sname}/{iid}"
            items_meta.append((sname, iid, grp, maj, idx))

    assert len(items_meta) == 750
    item_key_to_pos = {(m[0], m[1]): pos for pos, m in enumerate(items_meta)}
    groups = np.array([m[2] for m in items_meta])
    maj_labels = np.array([m[3] for m in items_meta], dtype=np.int64)
    set_names_item = np.array([m[0] for m in items_meta])

    # Load 5 frontier judges + 11 valid local judges (explicitly exclude llama3.2-1b_verbalized.jsonl)
    judge_names = list(FZ.JUDGES)
    Y = np.zeros((16, 750), dtype=np.int64)
    for j_idx in range(5):
        for pos, (sname, _, _, maj, orig_idx) in enumerate(items_meta):
            d = bundle[sname]
            P, _ = FZ.L.forecast_array(d)
            pred_top1 = int(np.argmax(P[orig_idx, j_idx]))
            Y[j_idx, pos] = int(pred_top1 == maj)

    lj_dir = e46_dir / "localjudges"
    lj_files = sorted(p for p in lj_dir.glob("*.jsonl") if p.name != "llama3.2-1b_verbalized.jsonl")
    assert len(lj_files) == 11
    lj_hashes = {}
    for offset, jp in enumerate(lj_files):
        j_idx = 5 + offset
        jname = jp.stem
        judge_names.append(jname)
        lj_hashes[jname] = sha256_file(jp)
        rows = [json.loads(l) for l in jp.read_text().splitlines() if l.strip()]
        seen = 0
        for row in rows:
            sname = row["set"]
            if sname not in sets:
                continue
            raw_id = row["id"]
            pos = item_key_to_pos.get((sname, raw_id))
            if pos is None and raw_id.startswith(sname + "/"):
                pos = item_key_to_pos.get((sname, raw_id.split("/", 1)[1]))
            if pos is None and not raw_id.startswith(sname + "/"):
                pos = item_key_to_pos.get((sname, f"{sname}/{raw_id}"))
            if pos is not None:
                pred_top1 = int(np.argmax(row["p"]))
                Y[j_idx, pos] = int(pred_top1 == maj_labels[pos])
                seen += 1
        assert seen == 750, f"{jname} had {seen} != 750 subset items"

    # Group-clustered 50/50 anchor/test split + 4-fold leave-4-judges-out CV
    rng = np.random.default_rng(np.random.SeedSequence([20261130, 72, 2, 1]))
    uniq_groups = np.unique(groups)
    g_perm = rng.permutation(len(uniq_groups))
    g_anch_set = set(uniq_groups[g_perm[: len(uniq_groups) // 2]].tolist())
    I_anch = np.where([g in g_anch_set for g in groups])[0]
    I_test = np.where([g not in g_anch_set for g in groups])[0]
    j_perm = rng.permutation(16)
    judge_folds = [j_perm[f * 4 : (f + 1) * 4] for f in range(4)]

    def build_obs(j_list, i_list):
        jj_g, ii_g = np.meshgrid(np.arange(len(j_list)), np.arange(len(i_list)), indexing="ij")
        return ii_g.ravel(), jj_g.ravel(), Y[np.ix_(j_list, i_list)].ravel()

    specs = [("irt_2pl_1d_pos", 1, True), ("irt_2pl_1d_unrestricted", 1, False), ("mirt_2pl_2d", 2, False), ("mirt_2pl_3d", 3, False)]
    all_models = ["base_rate", "item_only"] + [s[0] for s in specs]
    oof_probs = {m: np.zeros((16, len(I_test), 2), dtype=np.float64) for m in all_models}

    # Cross-benchmark transfer: anchor = ChaosNLI (450 items), test = DICES (300 items)
    I_chaos = np.where(np.isin(set_names_item, ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli"]))[0]
    I_dices = np.where(np.isin(set_names_item, ["dices350", "dices990"]))[0]
    oof_xbench = {m: np.zeros((16, len(I_dices), 2), dtype=np.float64) for m in all_models}

    # Nested per-fold inner validation helper (zero leakage across folds or into I_dices)
    chaos_groups = np.unique(groups[I_chaos])
    rng_xb = np.random.default_rng(9650)
    cg_perm = rng_xb.permutation(len(chaos_groups))
    cg_tr_set = set(chaos_groups[cg_perm[: len(chaos_groups) // 2]].tolist())
    I_ch_in_tr = I_chaos[np.array([g in cg_tr_set for g in groups[I_chaos]])]
    I_ch_in_val = I_chaos[np.array([g not in cg_tr_set for g in groups[I_chaos]])]

    def select_l2_nested(tr_j_fold, item_all_pool, item_in_tr, item_in_val, seed_base):
        in_tr, in_val = tr_j_fold[:8], tr_j_fold[8:]
        v_ii_tr, v_jj_tr, v_y_tr = build_obs(in_tr, item_all_pool)
        # Map item_in_tr and item_in_val into indices inside item_all_pool
        pos_map = {int(it): idx for idx, it in enumerate(item_all_pool)}
        idx_in_tr = np.array([pos_map[int(it)] for it in item_in_tr], dtype=np.int64)
        idx_in_val = np.array([pos_map[int(it)] for it in item_in_val], dtype=np.int64)
        v_ii_an, v_jj_an, v_y_an = build_obs(in_val, item_in_tr)
        v_ii_te, v_jj_te, v_y_te = build_obs(in_val, item_in_val)
        sel = {}
        for mname, dim, pos_a in specs:
            best_l2, best_br = 0.2, float("inf")
            for l2 in L2_GRID_B:
                fit_v = IM.fit_mirt_grm(
                    v_ii_tr, v_jj_tr, v_y_tr, len(item_all_pool), len(in_tr), 2,
                    dim=dim, l2=l2, positive_a=pos_a, n_starts=2, maxiter=300, seed=seed_base + dim,
                )
                th_v = IM.fit_rater_thetas_fixed_items(
                    v_ii_an, v_jj_an, v_y_an, len(in_val),
                    fit_v["a"][idx_in_tr], fit_v["tau"][idx_in_tr], l2=l2,
                )
                probs_v = IM.grm_probs_pairwise(
                    th_v, fit_v["a"][idx_in_val], fit_v["tau"][idx_in_val],
                    np.repeat(np.arange(len(item_in_val)), len(in_val)) if False else np.tile(np.arange(len(item_in_val)), len(in_val)),
                    np.repeat(np.arange(len(in_val)), len(item_in_val)),
                )
                br_v = float(IM.risk_items(probs_v, np.eye(2)[v_y_te], "brier").mean())
                if br_v < best_br:
                    best_br = br_v
                    best_l2 = l2
            sel[mname] = best_l2
        return sel

    selected_l2_within_by_fold = []
    selected_l2_xbench_by_fold = []
    i_in_tr_anch, i_in_val_anch = I_anch[: len(I_anch) // 2], I_anch[len(I_anch) // 2 :]

    for f_idx, te_j in enumerate(judge_folds):
        tr_j = np.array([j for j in range(16) if j not in set(te_j)])
        l2_within = select_l2_nested(tr_j, I_anch, i_in_tr_anch, i_in_val_anch, seed_base=9600 + f_idx * 20)
        l2_xbench = select_l2_nested(tr_j, I_chaos, I_ch_in_tr, I_ch_in_val, seed_base=9800 + f_idx * 20)
        selected_l2_within_by_fold.append(l2_within)
        selected_l2_xbench_by_fold.append(l2_xbench)

        ii_tr, jj_tr, y_tr = build_obs(tr_j, np.arange(750))
        ii_an, jj_an, y_an = build_obs(te_j, I_anch)
        # Note: for cross-benchmark DICES eval, fit_tr still fits joint items on (tr_j, all 750) without touching te_j,
        # using l2_xbench selected strictly from (tr_j, I_chaos) with zero I_dices leakage!

        base_p = np.bincount(y_tr, minlength=2) / len(y_tr)
        cnt_test = np.stack([(Y[tr_j][:, I_test] == 0).sum(axis=0), (Y[tr_j][:, I_test] == 1).sum(axis=0)], axis=1).astype(float)
        p_io_test = (cnt_test + 1.0 * base_p[None, :]) / (cnt_test.sum(axis=1, keepdims=True) + 1.0)

        cnt_dices = np.stack([(Y[tr_j][:, I_dices] == 0).sum(axis=0), (Y[tr_j][:, I_dices] == 1).sum(axis=0)], axis=1).astype(float)
        p_io_dices = (cnt_dices + 1.0 * base_p[None, :]) / (cnt_dices.sum(axis=1, keepdims=True) + 1.0)

        for j in te_j:
            oof_probs["base_rate"][j] = base_p
            oof_probs["item_only"][j] = p_io_test
            oof_xbench["base_rate"][j] = base_p
            oof_xbench["item_only"][j] = p_io_dices

        for mname, dim, pos_a in specs:
            fit_tr = IM.fit_mirt_grm(
                ii_tr, jj_tr, y_tr, 750, len(tr_j), 2,
                dim=dim, l2=l2_within[mname], positive_a=pos_a, n_starts=3, maxiter=400, seed=9700 + f_idx * 10 + dim
            )
            th_te = IM.fit_rater_thetas_fixed_items(ii_an, jj_an, y_an, len(te_j), fit_tr["a"][I_anch], fit_tr["tau"][I_anch], l2=l2_within[mname])
            grid_te = IM.grm_probs_grid(th_te, fit_tr["a"][I_test], fit_tr["tau"][I_test])
            for pos_j, j in enumerate(te_j):
                oof_probs[mname][j] = grid_te[pos_j]

            fit_tr_xb = fit_tr if l2_xbench[mname] == l2_within[mname] else IM.fit_mirt_grm(
                ii_tr, jj_tr, y_tr, 750, len(tr_j), 2,
                dim=dim, l2=l2_xbench[mname], positive_a=pos_a, n_starts=3, maxiter=400, seed=9700 + f_idx * 10 + dim
            )
            ii_ch, jj_ch, y_ch = build_obs(te_j, I_chaos)
            th_ch = IM.fit_rater_thetas_fixed_items(ii_ch, jj_ch, y_ch, len(te_j), fit_tr_xb["a"][I_chaos], fit_tr_xb["tau"][I_chaos], l2=l2_xbench[mname])
            grid_di = IM.grm_probs_grid(th_ch, fit_tr_xb["a"][I_dices], fit_tr_xb["tau"][I_dices])
            for pos_j, j in enumerate(te_j):
                oof_xbench[mname][j] = grid_di[pos_j]

    # Summarize within-distribution & cross-benchmark
    def summarize_b2(oof_dict, item_indices):
        Y_eval = Y[:, item_indices]  # [16, N_eval]
        oh = np.eye(2)[Y_eval].reshape(-1, 2)
        grp_eval = np.broadcast_to(groups[item_indices][None, :], (16, len(item_indices))).ravel()
        y_sys_mean = Y_eval.mean(axis=1)
        out = {}
        brier_vecs = {}
        base_br = None
        for m, q_arr in oof_dict.items():
            br = IM.risk_items(q_arr.reshape(-1, 2), oh, "brier")
            ce = IM.risk_items(q_arr.reshape(-1, 2), oh, "ce")
            brier_vecs[m] = br
            if m == "base_rate":
                base_br = float(br.mean())
            sys_p = q_arr[:, :, 1].mean(axis=1)
            out[m] = {
                "brier": float(br.mean()),
                "brier_skill": IM.skill_score(float(br.mean()), base_br),
                "ce": float(ce.mean()),
                "sys_pearson": IM.safe_pearson(sys_p, y_sys_mean),
                "sys_spearman": IM.safe_spearman(sys_p, y_sys_mean),
            }
        b_seed = np.random.SeedSequence([20261130, 72, 20, 1])
        contrasts = {
            "1d_pos_minus_mirt2d": IM.item_clustered_bootstrap_diff(brier_vecs["irt_2pl_1d_pos"], brier_vecs["mirt_2pl_2d"], grp_eval, B=B_BOOT, seed=b_seed),
            "1d_pos_minus_mirt3d": IM.item_clustered_bootstrap_diff(brier_vecs["irt_2pl_1d_pos"], brier_vecs["mirt_2pl_3d"], grp_eval, B=B_BOOT, seed=b_seed),
            "1d_unres_minus_mirt3d": IM.item_clustered_bootstrap_diff(brier_vecs["irt_2pl_1d_unrestricted"], brier_vecs["mirt_2pl_3d"], grp_eval, B=B_BOOT, seed=b_seed),
            "item_only_minus_1d_pos": IM.item_clustered_bootstrap_diff(brier_vecs["item_only"], brier_vecs["irt_2pl_1d_pos"], grp_eval, B=B_BOOT, seed=b_seed),
        }
        return out, contrasts

    within_sum, within_con = summarize_b2(oof_probs, I_test)
    xbench_sum, xbench_con = summarize_b2(oof_xbench, I_dices)

    # Matched-target comparison on I_test ∩ I_dices (~150 DICES items held out from I_test)
    dices_pos_in_test = np.array([k for k, it in enumerate(I_test) if it in set(I_dices.tolist())], dtype=np.int64)
    I_shared_dices = I_test[dices_pos_in_test]
    pos_in_dices = {int(it): idx for idx, it in enumerate(I_dices)}
    dices_pos_in_xb = np.array([pos_in_dices[int(it)] for it in I_shared_dices], dtype=np.int64)
    oof_w_di = {m: arr[:, dices_pos_in_test, :] for m, arr in oof_probs.items()}
    oof_x_di = {m: arr[:, dices_pos_in_xb, :] for m, arr in oof_xbench.items()}
    within_dices_sum, _ = summarize_b2(oof_w_di, I_shared_dices)
    xb_shared_sum, _ = summarize_b2(oof_x_di, I_shared_dices)
    Y_sd = Y[:, I_shared_dices]
    oh_sd = np.eye(2)[Y_sd].reshape(-1, 2)
    grp_sd = np.broadcast_to(groups[I_shared_dices][None, :], (16, len(I_shared_dices))).ravel()
    b_seed_sd = np.random.SeedSequence([20261130, 72, 20, 2])
    xb_vs_within_dices_1d = IM.item_clustered_bootstrap_diff(
        IM.risk_items(oof_x_di["irt_2pl_1d_pos"].reshape(-1, 2), oh_sd, "brier"),
        IM.risk_items(oof_w_di["irt_2pl_1d_pos"].reshape(-1, 2), oh_sd, "brier"),
        grp_sd, B=B_BOOT, seed=b_seed_sd,
    )
    return {
        "n_judges": 16,
        "judge_names": judge_names,
        "excluded_judge": "llama3.2-1b_verbalized (100% parse failure per Exp 46 Mid QA)",
        "subset_ids_sha256": sha256_file(sub_path),
        "localjudge_hashes": lj_hashes,
        "n_items_total": 750,
        "n_anchor_items": len(I_anch),
        "n_test_items": len(I_test),
        "selected_l2_within_by_fold": selected_l2_within_by_fold,
        "selected_l2_xbench_by_fold": selected_l2_xbench_by_fold,
        "within_dist_cv": within_sum,
        "within_dist_contrasts": within_con,
        "within_dist_on_shared_dices": within_dices_sum,
        "xbench_on_shared_dices": xb_shared_sum,
        "xbench_minus_within_shared_dices_1d_pos": xb_vs_within_dices_1d,
        "cross_benchmark_chaosnli_to_dices": {"models": xbench_sum, "contrasts": xbench_con},
    }


# ==============================================================================
# Study C: IRT-GRM as Judge Reliability Ruler vs Proper Scores (DICES-350 / 990)
# ==============================================================================

def run_study_c(bundle: dict) -> dict:
    out = {}
    for ds_idx, name in enumerate(["dices350", "dices990"]):
        d = bundle[name]
        K = int(d["K"])
        N = len(d["ids"])
        P, _ = FZ.L.forecast_array(d)
        counts = np.asarray(d["counts"], float)
        rats = d["ratings"]
        rids = d["rater_ids"]

        rng = np.random.default_rng(np.random.SeedSequence([20261130, 72, 3, ds_idx]))
        perm = rng.permutation(N)
        I_tr, I_te = np.sort(perm[: N // 2]), np.sort(perm[N // 2 :])

        # Fit human-rater 1D GRM separately on I_tr and I_te (theta = item trait, a_r > 0 = rater discrimination!)
        def fit_human_item_thetas(item_subset, seed):
            sub_rats = rats[item_subset]
            sub_rids = rids[item_subset]
            valid = sub_rats >= 0
            ii_loc, slot_loc = np.where(valid)
            r_strs = [str(sub_rids[i, s]) for i, s in zip(ii_loc, slot_loc)]
            uniq_r = sorted(set(r_strs))
            rmap = {k: idx for idx, k in enumerate(uniq_r)}
            jj_loc = np.array([rmap[s] for s in r_strs], dtype=np.int64)
            yy_loc = sub_rats[ii_loc, slot_loc].astype(np.int64)
            # Notice: passing item_idx=jj_loc (raters have a_r > 0), rater_idx=ii_loc (items have theta_i)!
            fit_h = IM.fit_mirt_grm(jj_loc, ii_loc, yy_loc, len(uniq_r), len(item_subset), K, dim=1, l2=0.2, positive_a=True, n_starts=3, maxiter=400, seed=seed)
            return fit_h["theta"]  # [len(item_subset), 1]

        th_h_tr = fit_human_item_thetas(I_tr, seed=3100 + ds_idx * 10)
        th_h_te = fit_human_item_thetas(I_te, seed=3100 + ds_idx * 10 + 1)

        base_p = counts[I_tr].sum(axis=0) / counts[I_tr].sum()
        base_nrps_items = IM.risk_items(np.broadcast_to(base_p, (len(I_te), K)), counts[I_te], "nrps")
        base_nrps_mean = float(base_nrps_items.mean())
        human_unsafe_rate_te = float((counts[I_te][:, 2] / counts[I_te].sum(axis=1)).mean())
        levels = np.arange(K, dtype=np.float64)
        h_mean_te = (counts[I_te] / counts[I_te].sum(axis=1, keepdims=True)) @ levels

        # Fit overall human threshold profile on I_tr (pooled) for recalibration reference
        ii_pool = np.zeros(len(I_tr) * K, dtype=np.int64)
        jj_pool = np.repeat(np.arange(len(I_tr)), K)
        yy_pool = np.tile(np.arange(K), len(I_tr))
        w_pool = (counts[I_tr] / counts[I_tr].sum(axis=1, keepdims=True)).ravel()
        a_hum, tau_hum = IM.fit_item_params_fixed_thetas(ii_pool, jj_pool, yy_pool, 1, K, th_h_tr, l2=0.05, positive_a=True, weights=w_pool, seed=3200 + ds_idx)

        boot_seed = np.random.SeedSequence([20261130, 72, 30, ds_idx])
        judge_rows = []
        for j_idx, jname in enumerate(FZ.JUDGES):
            q_tr = P[I_tr, j_idx, :]
            q_te = P[I_te, j_idx, :]

            # Fit judge GRM curve on I_tr and on I_te using soft distribution weights
            def fit_judge_curve(q_sub, th_sub, seed_j):
                ii_j = np.zeros(len(th_sub) * K, dtype=np.int64)
                jj_j = np.repeat(np.arange(len(th_sub)), K)
                yy_j = np.tile(np.arange(K), len(th_sub))
                a_j, tau_j = IM.fit_item_params_fixed_thetas(
                    ii_j, jj_j, yy_j, 1, K, th_sub, l2=0.05, positive_a=True, weights=q_sub.ravel(), seed=seed_j
                )
                return float(a_j[0, 0]), [float(x) for x in tau_j[0]]

            a_tr, tau_tr = fit_judge_curve(q_tr, th_h_tr, 3300 + ds_idx * 20 + j_idx)
            a_te, tau_te = fit_judge_curve(q_te, th_h_te, 3400 + ds_idx * 20 + j_idx)
            # Modal-rating sensitivity fit on I_te
            y_mode_te = np.argmax(q_te, axis=1).astype(np.int64)
            a_mode, tau_mode = IM.fit_item_params_fixed_thetas(
                np.zeros(len(I_te), dtype=np.int64), np.arange(len(I_te)), y_mode_te, 1, K, th_h_te, l2=0.05, positive_a=True, seed=3500 + ds_idx * 20 + j_idx
            )

            nrps_arr = IM.risk_items(q_te, counts[I_te], "nrps")
            ce_arr = IM.risk_items(q_te, counts[I_te], "ce")
            brier_arr = IM.risk_items(q_te, counts[I_te], "brier")
            tvd_arr = IM.tvd_items(q_te, counts[I_te])
            boot_nrps = IM.item_clustered_bootstrap_diff(nrps_arr, base_nrps_items, np.arange(len(I_te)), B=B_BOOT, seed=boot_seed)
            skill_ci = boot_nrps["skill_ci"]

            q_mean_te = q_te @ levels
            # IRT threshold recalibration: fit monotonic logits / temperature + category biases on train (I_tr) -> eval on I_te
            # Specifically, fit standard multinomial temperature + intercept recalibration on q_tr -> counts[I_tr]
            from scipy.optimize import minimize
            lq_tr = np.log(q_tr)
            c_tr = counts[I_tr]
            def cal_loss(vec):
                sc = np.exp(np.clip(vec[0], -3, 3))
                bias = vec[1:]
                z = sc * lq_tr + bias[None, :]
                z -= z.max(axis=1, keepdims=True)
                p = np.exp(z); p /= p.sum(axis=1, keepdims=True)
                return float(IM.risk_items(p, c_tr, "nrps").mean())
            res_cal = minimize(cal_loss, np.zeros(1 + K), method="BFGS")
            sc_c = np.exp(np.clip(res_cal.x[0], -3, 3))
            z_te = sc_c * np.log(q_te) + res_cal.x[1:][None, :]
            z_te -= z_te.max(axis=1, keepdims=True)
            q_cal_te = np.exp(z_te); q_cal_te /= q_cal_te.sum(axis=1, keepdims=True)
            cal_nrps_arr = IM.risk_items(q_cal_te, counts[I_te], "nrps")
            cal_diff = IM.item_clustered_bootstrap_diff(nrps_arr, cal_nrps_arr, np.arange(len(I_te)), B=B_BOOT, seed=boot_seed)

            judge_rows.append({
                "judge": jname,
                "irt_a_te": a_te,
                "irt_tau_te": tau_te,
                "irt_a_tr": a_tr,
                "irt_tau_tr": tau_tr,
                "irt_a_modal_te": float(a_mode[0, 0]),
                "pearson_with_human_theta": IM.safe_pearson(q_mean_te, th_h_te[:, 0]),
                "spearman_with_human_theta": IM.safe_spearman(q_mean_te, th_h_te[:, 0]),
                "pearson_with_human_mean": IM.safe_pearson(q_mean_te, h_mean_te),
                "judge_unsafe_rate_te": float(q_te[:, 2].mean()),
                "human_unsafe_rate_te": human_unsafe_rate_te,
                "nrps": float(nrps_arr.mean()),
                "nrps_ci": boot_nrps["ci_a"],
                "nrps_skill": IM.skill_score(float(nrps_arr.mean()), base_nrps_mean),
                "nrps_skill_ci": skill_ci,
                "ce": float(ce_arr.mean()),
                "brier": float(brier_arr.mean()),
                "tvd": float(tvd_arr.mean()),
                "cal_nrps": float(cal_nrps_arr.mean()),
                "cal_nrps_skill": IM.skill_score(float(cal_nrps_arr.mean()), base_nrps_mean),
                "raw_minus_cal_nrps": cal_diff,
            })

        out[name] = {
            "n_train_items": len(I_tr),
            "n_test_items": len(I_te),
            "base_nrps_te": base_nrps_mean,
            "human_ref_grm_tr": {"a": float(a_hum[0, 0]), "tau": [float(x) for x in tau_hum[0]]},
            "human_unsafe_rate_te": human_unsafe_rate_te,
            "judges": judge_rows,
        }
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    t_all = time.time()
    bundle, bundle_sha = FZ.L.load_bundle()

    study_a = run_study_a(bundle, bundle_sha)
    (OUT / "real_study_a.json").write_text(json.dumps(study_a, indent=2))

    study_b1 = run_study_b1_sumeval()
    study_b2 = run_study_b2_exp46(bundle)
    # Holm-Bonferroni across B1 (SummEval) and B2 (Exp 46) for H4 contrasts
    for cname in ("1d_pos_minus_mirt2d", "1d_pos_minus_mirt3d"):
        p1 = study_b1["within_dist_contrasts"][cname]["p_val"]
        p2 = study_b2["within_dist_contrasts"][cname]["p_val"]
        adj1, adj2 = IM.holm_bonferroni([p1, p2])
        study_b1["within_dist_contrasts"][cname]["p_holm"] = adj1
        study_b2["within_dist_contrasts"][cname]["p_holm"] = adj2
    study_b = {"B1_sumeval": study_b1, "B2_exp46_16judges": study_b2}
    (OUT / "real_study_b.json").write_text(json.dumps(study_b, indent=2))

    study_c = run_study_c(bundle)
    (OUT / "real_study_c.json").write_text(json.dumps(study_c, indent=2))

    # Write flat CSV summaries and hash manifest
    a_rows = []
    for ds_name, d in study_a.items():
        for mname, m in d["models"].items():
            a_rows.append({"dataset": ds_name, "model": mname, **m})
    FZ.write_csv(OUT / "real_study_a_summary.csv", a_rows)

    b1_rows = []
    for mname, m in study_b1["within_dist_cv"].items():
        b1_rows.append({"study": "B1_sumeval_within", "model": mname, **{k: v for k, v in m.items() if k != "per_dim_spearman"}})
    for mname, m in study_b1["cross_dim_transfer"]["models"].items():
        b1_rows.append({"study": "B1_sumeval_xdim", "model": mname, **m})
    FZ.write_csv(OUT / "real_study_b1_summary.csv", b1_rows)

    b2_rows = []
    for mname, m in study_b2["within_dist_cv"].items():
        b2_rows.append({"study": "B2_exp46_within", "model": mname, **m})
    for mname, m in study_b2["cross_benchmark_chaosnli_to_dices"]["models"].items():
        b2_rows.append({"study": "B2_exp46_xbench", "model": mname, **m})
    FZ.write_csv(OUT / "real_study_b2_summary.csv", b2_rows)

    c_rows = []
    for ds_name, d in study_c.items():
        for j in d["judges"]:
            c_rows.append({
                "dataset": ds_name, "judge": j["judge"], "irt_a_te": j["irt_a_te"],
                "irt_tau_1": j["irt_tau_te"][0], "irt_tau_2": j["irt_tau_te"][1],
                "pearson_theta": j["pearson_with_human_theta"], "spearman_theta": j["spearman_with_human_theta"],
                "nrps": j["nrps"], "nrps_skill": j["nrps_skill"],
                "ce": j["ce"], "brier": j["brier"], "tvd": j["tvd"], "cal_nrps_skill": j["cal_nrps_skill"],
            })
    FZ.write_csv(OUT / "real_study_c_summary.csv", c_rows)

    manifest = {
        "study_a_bundle_sha256": bundle_sha,
        "popquorn_offensiveness_sha256": study_a["popquorn_offensiveness"]["models"] and sha256_file(REPO / "experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/data_cache/popquorn_offensiveness.csv"),
        "popquorn_politeness_sha256": sha256_file(REPO / "experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/data_cache/popquorn_politeness.csv"),
        "sumeval_sha256": study_b1["sha256"],
        "exp46_subset_ids_sha256": study_b2["subset_ids_sha256"],
        "exp46_localjudge_hashes": study_b2["localjudge_hashes"],
        "total_elapsed_s": round(time.time() - t_all, 2),
    }
    (OUT / "manifest_hashes.json").write_text(json.dumps(manifest, indent=2))
    print(f"ALL REAL-DATA STUDIES COMPLETE in {manifest['total_elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
