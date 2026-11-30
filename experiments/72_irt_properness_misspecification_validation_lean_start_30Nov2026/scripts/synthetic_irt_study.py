"""Synthetic controlled IRT experiments S1-S4 (Seed 20261130_72).

Demonstrates both sides honestly:
  S1: Well-specified 1D GRM positive control -> 1D MLE recovers near-oracle proper risk.
  S2: Misspecified 2D domain-specialization LLM eval -> 1D IRT retains high overall system
      correlation while failing on item-level Brier/CE and cross-domain transfer.
  S3: Misspecified locally-dependent pairs -> single-item validation looks clean while joint
      4-cell / pass-both CE and Brier fail against the correlated joint distribution.
  S4: High-discrimination shifted-threshold judge -> IRT discrimination a_j and correlation
      rank the biased judge #1 while strictly proper nRPS/CE/Brier rank the calibrated judge #1.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import irt_models as IM  # noqa: E402

SEED = 20261130_72
OUT = HERE.parent / "results"


def run_s1_well_specified(rng: np.random.Generator) -> dict:
    J, I, K = 120, 80, 3
    theta_true = rng.normal(0.0, 1.0, size=(J, 1))
    a_true = rng.uniform(0.7, 2.0, size=(I, 1))
    t0 = rng.normal(0.0, 0.7, size=I) - 0.7
    t1 = t0 + rng.uniform(0.8, 1.8, size=I)
    tau_true = np.column_stack([t0, t1])

    probs_true = IM.grm_probs_grid(theta_true, a_true, tau_true)  # [J, I, K]
    u = rng.random((J, I))
    cum = np.cumsum(probs_true, axis=2)
    y = (u[..., None] > cum).sum(axis=2)  # [J, I]

    # 2x2 block split: 60/40
    j_perm = rng.permutation(J)
    i_perm = rng.permutation(I)
    R_tr, R_te = j_perm[:72], j_perm[72:]
    I_tr, I_te = i_perm[:48], i_perm[48:]

    jj_tr, ii_tr = np.meshgrid(np.arange(len(R_tr)), np.arange(len(I_tr)), indexing="ij")
    fit_1d = IM.fit_mirt_grm(
        ii_tr.ravel(), jj_tr.ravel(), y[np.ix_(R_tr, I_tr)].ravel(),
        len(I_tr), len(R_tr), K, dim=1, l2=0.2, positive_a=True, seed=101
    )
    fit_2d = IM.fit_mirt_grm(
        ii_tr.ravel(), jj_tr.ravel(), y[np.ix_(R_tr, I_tr)].ravel(),
        len(I_tr), len(R_tr), K, dim=2, l2=0.2, positive_a=False, seed=102
    )

    # Infer held-out raters & items without leakage
    def eval_fit(fit):
        jj_rt, ii_rt = np.meshgrid(np.arange(len(R_te)), np.arange(len(I_tr)), indexing="ij")
        th_te = IM.fit_rater_thetas_fixed_items(
            ii_rt.ravel(), jj_rt.ravel(), y[np.ix_(R_te, I_tr)].ravel(),
            len(R_te), fit["a"], fit["tau"], l2=0.2
        )
        jj_it, ii_it = np.meshgrid(np.arange(len(R_tr)), np.arange(len(I_te)), indexing="ij")
        a_te, tau_te = IM.fit_item_params_fixed_thetas(
            ii_it.ravel(), jj_it.ravel(), y[np.ix_(R_tr, I_te)].ravel(),
            len(I_te), K, fit["theta"], l2=0.2, positive_a=fit["positive_a"], seed=103
        )
        pred = IM.grm_probs_grid(th_te, a_te, tau_te)  # [R_te, I_te, K]
        y_te = y[np.ix_(R_te, I_te)]
        onehot = np.eye(K)[y_te]
        nrps = float(IM.risk_items(pred.reshape(-1, K), onehot.reshape(-1, K), "nrps").mean())
        ce = float(IM.risk_items(pred.reshape(-1, K), onehot.reshape(-1, K), "ce").mean())
        brier = float(IM.risk_items(pred.reshape(-1, K), onehot.reshape(-1, K), "brier").mean())
        return nrps, ce, brier, th_te

    nrps_1d, ce_1d, brier_1d, th_te_1d = eval_fit(fit_1d)
    nrps_2d, ce_2d, brier_2d, _ = eval_fit(fit_2d)

    # Oracle, base_rate, and item_only
    y_tr_block = y[np.ix_(R_tr, I_tr)].ravel()
    base_p = np.bincount(y_tr_block, minlength=K) / len(y_tr_block)
    y_te_block = y[np.ix_(R_te, I_te)]
    onehot_te = np.eye(K)[y_te_block].reshape(-1, K)
    pred_oracle = probs_true[np.ix_(R_te, I_te)].reshape(-1, K)
    pred_base = np.broadcast_to(base_p, (len(onehot_te), K))

    # item_only from (R_tr, I_te) with Laplace alpha=1.0
    counts_it = np.zeros((len(I_te), K))
    for k in range(K):
        counts_it[:, k] = (y[np.ix_(R_tr, I_te)] == k).sum(axis=0)
    p_item_only = (counts_it + 1.0) / (counts_it.sum(axis=1, keepdims=True) + K)
    pred_item_only = np.broadcast_to(p_item_only[None, :, :], (len(R_te), len(I_te), K)).reshape(-1, K)

    def metrics(pred):
        return {
            "nrps": float(IM.risk_items(pred, onehot_te, "nrps").mean()),
            "ce": float(IM.risk_items(pred, onehot_te, "ce").mean()),
            "brier": float(IM.risk_items(pred, onehot_te, "brier").mean()),
        }

    return {
        "oracle": metrics(pred_oracle),
        "base_rate": metrics(pred_base),
        "item_only": metrics(pred_item_only),
        "grm_1d_pos": {"nrps": nrps_1d, "ce": ce_1d, "brier": brier_1d},
        "mirt_2d": {"nrps": nrps_2d, "ce": ce_2d, "brier": brier_2d},
        "theta_train_pearson_r": IM.safe_pearson(
            fit_1d["theta"][:, 0], theta_true[R_tr, 0]
        ),
        "theta_test_pearson_r": IM.safe_pearson(
            th_te_1d[:, 0], theta_true[R_te, 0]
        ),
    }


def run_s2_misspecified_2d(rng: np.random.Generator) -> dict:
    M, I = 24, 120
    # 2D LLM capabilities: dim 0 = general/math, dim 1 = specialized/code (negatively correlated among middle models)
    th0 = np.linspace(-2.0, 2.0, M)
    th1 = np.where(np.arange(M) % 2 == 0, 1.5, -1.5) + 0.3 * th0
    theta_true = np.column_stack([th0, th1])
    # 60 Math items (load on dim 0), 60 Code items (load on dim 1)
    a_true = np.zeros((I, 2))
    a_true[:60, 0] = rng.uniform(1.5, 2.5, size=60)
    a_true[60:, 1] = rng.uniform(1.5, 2.5, size=60)
    tau_true = rng.normal(0.0, 0.8, size=(I, 1))

    probs_true = IM.grm_probs_grid(theta_true, a_true, tau_true)[:, :, 1]  # P(Y=1) [M, I]
    y = (rng.random((M, I)) < probs_true).astype(np.int64)

    # Hold out 8 models (4 even, 4 odd) and evaluate both mixed split and cross-domain transfer
    te_m = np.arange(0, M, 3)  # 8 models
    tr_m = np.array([m for m in range(M) if m not in set(te_m)])

    # Mixed 50/50 split (30 math + 30 code anchor -> 30 math + 30 code test)
    anch_idx = np.concatenate([np.arange(0, 30), np.arange(60, 90)])
    test_idx = np.concatenate([np.arange(30, 60), np.arange(90, 120)])

    def fit_and_eval(anch, test, dim, pos_a):
        mm, ii = np.meshgrid(np.arange(len(tr_m)), np.arange(I), indexing="ij")
        fit = IM.fit_mirt_grm(
            ii.ravel(), mm.ravel(), y[tr_m].ravel(), I, len(tr_m), 2, dim=dim, l2=0.1, positive_a=pos_a, seed=201 + dim
        )
        mm_te, ii_an = np.meshgrid(np.arange(len(te_m)), anch, indexing="ij")
        th_te = IM.fit_rater_thetas_fixed_items(
            ii_an.ravel(), mm_te.ravel(), y[np.ix_(te_m, anch)].ravel(),
            len(te_m), fit["a"], fit["tau"], l2=0.1
        )
        pred_te = IM.grm_probs_grid(th_te, fit["a"][test], fit["tau"][test])  # [te_m, n_test, 2]
        y_te = y[np.ix_(te_m, test)]
        onehot = np.eye(2)[y_te].reshape(-1, 2)
        brier = float(IM.risk_items(pred_te.reshape(-1, 2), onehot, "brier").mean())
        ce = float(IM.risk_items(pred_te.reshape(-1, 2), onehot, "ce").mean())
        sys_pred_mean = pred_te[:, :, 1].mean(axis=1)
        sys_true_mean = y_te.mean(axis=1)
        return {
            "brier": brier,
            "ce": ce,
            "sys_pearson": IM.safe_pearson(sys_pred_mean, sys_true_mean),
            "sys_spearman": IM.safe_spearman(sys_pred_mean, sys_true_mean),
        }

    # Cross-domain: anchor = Math (0..60), test = Code (60..120)
    math_idx = np.arange(0, 60)
    code_idx = np.arange(60, 120)

    return {
        "mixed_split": {
            "irt_1d_pos": fit_and_eval(anch_idx, test_idx, 1, True),
            "irt_1d_unrestricted": fit_and_eval(anch_idx, test_idx, 1, False),
            "mirt_2d": fit_and_eval(anch_idx, test_idx, 2, False),
        },
        "cross_domain_math_to_code": {
            "irt_1d_pos": fit_and_eval(math_idx, code_idx, 1, True),
            "mirt_2d": fit_and_eval(math_idx, code_idx, 2, False),
        },
    }


def run_s3_local_dependence(rng: np.random.Generator) -> dict:
    J, n_pairs = 200, 40
    theta = rng.normal(0.0, 1.0, size=J)
    sigma_u = 2.0
    # Coupled pairs: logit P(A=1|th,u) = th + u, logit P(B=1|th,u) = th + u
    u = rng.normal(0.0, sigma_u, size=(J, n_pairs))
    p_cond = IM.sigmoid(theta[:, None] + u)
    yA = (rng.random((J, n_pairs)) < p_cond).astype(np.int64)
    yB = (rng.random((J, n_pairs)) < p_cond).astype(np.int64)

    # Fit 1D 2PL treating 2*n_pairs items as conditionally independent
    y_mat = np.concatenate([yA, yB], axis=1)  # [J, 2*n_pairs]
    J_tr = 120
    jj, ii = np.meshgrid(np.arange(J_tr), np.arange(2 * n_pairs), indexing="ij")
    fit = IM.fit_mirt_grm(
        ii.ravel(), jj.ravel(), y_mat[:J_tr].ravel(), 2 * n_pairs, J_tr, 2, dim=1, l2=0.1, positive_a=True, seed=301
    )
    # Evaluate on held-out J_te subjects using first half of pairs as anchor -> predict second half of pairs
    anch_items = np.concatenate([np.arange(0, 20), np.arange(n_pairs, n_pairs + 20)])
    jj_an, ii_an = np.meshgrid(np.arange(J - J_tr), anch_items, indexing="ij")
    th_te = IM.fit_rater_thetas_fixed_items(
        ii_an.ravel(), jj_an.ravel(), y_mat[J_tr:][:, anch_items].ravel(),
        J - J_tr, fit["a"], fit["tau"], l2=0.1
    )
    pred_all = IM.grm_probs_grid(th_te, fit["a"], fit["tau"])[:, :, 1]  # [J_te, 2*n_pairs]
    # Evaluate marginal Brier/CE on held-out pairs 20..40 vs joint (yA=1 AND yB=1)
    test_p_idx = np.arange(20, n_pairs)
    pA_hat = pred_all[:, test_p_idx]
    pB_hat = pred_all[:, n_pairs + test_p_idx]
    yA_te = yA[J_tr:, test_p_idx]
    yB_te = yB[J_tr:, test_p_idx]

    marg_q = np.stack([1.0 - pA_hat, pA_hat], axis=-1).reshape(-1, 2)
    marg_y = np.eye(2)[yA_te].reshape(-1, 2)
    marg_brier = float(IM.risk_items(marg_q, marg_y, "brier").mean())
    marg_ce = float(IM.risk_items(marg_q, marg_y, "ce").mean())

    # Joint event E = (yA==1 & yB==1): 1D IRT local-indep predicts pA_hat * pB_hat
    joint_true_ev = ((yA_te == 1) & (yB_te == 1)).astype(np.int64)
    p_joint_1d = pA_hat * pB_hat
    q_joint_1d = np.stack([1.0 - p_joint_1d, p_joint_1d], axis=-1).reshape(-1, 2)
    y_joint_oh = np.eye(2)[joint_true_ev].reshape(-1, 2)

    # Empirical correlated pair estimator learned on J_tr: P(A=1, B=1) per pair or logistic copula via train joint residual
    # Use train pair empirical joint rate smoothed with train base
    train_joint_rate = ((yA[:J_tr, test_p_idx] == 1) & (yB[:J_tr, test_p_idx] == 1)).mean(axis=0)
    # Better: Monte Carlo integral over u ~ N(0, sigma_u^2) using true/estimated pair coupling OR empirical pair joint rate
    # Even simpler: fit empirical tetrachoric/pair adjustment: P_corr(A=1,B=1) = pA*pB + cov_train_resid
    pA_tr_hat = IM.grm_probs_grid(fit["theta"], fit["a"], fit["tau"])[:, test_p_idx, 1]
    pB_tr_hat = IM.grm_probs_grid(fit["theta"], fit["a"], fit["tau"])[:, n_pairs + test_p_idx, 1]
    cov_resid_tr = np.mean((yA[:J_tr, test_p_idx] - pA_tr_hat) * (yB[:J_tr, test_p_idx] - pB_tr_hat))
    p_joint_corr = np.clip(p_joint_1d + cov_resid_tr, 0.01, 0.99)
    q_joint_corr = np.stack([1.0 - p_joint_corr, p_joint_corr], axis=-1).reshape(-1, 2)

    return {
        "marginal_single_item": {"brier": marg_brier, "ce": marg_ce},
        "joint_pass_both_1d_local_indep": {
            "brier": float(IM.risk_items(q_joint_1d, y_joint_oh, "brier").mean()),
            "ce": float(IM.risk_items(q_joint_1d, y_joint_oh, "ce").mean()),
            "mean_pred_prob": float(p_joint_1d.mean()),
            "empirical_rate": float(joint_true_ev.mean()),
        },
        "joint_pass_both_corr_adjusted": {
            "brier": float(IM.risk_items(q_joint_corr, y_joint_oh, "brier").mean()),
            "ce": float(IM.risk_items(q_joint_corr, y_joint_oh, "ce").mean()),
            "train_residual_cov": float(cov_resid_tr),
        },
    }


def run_s4_judge_discrimination(rng: np.random.Generator) -> dict:
    I, K = 200, 3
    theta_i = rng.normal(0.0, 1.0, size=(I, 1))
    # Human rater pool (100 raters per item, true curve: a_H = 1.2, tau_H = [-0.6, 0.6])
    a_h = np.array([[1.2]])
    tau_h = np.array([[-0.6, 0.6]])
    p_h = IM.grm_probs_grid(theta_i, a_h, tau_h)[:, 0, :]  # [I, 3]
    u = rng.random((I, 100))
    cum = np.cumsum(p_h, axis=1)
    y_h = (u[..., None] > cum[:, None, :]).sum(axis=2)
    counts_h = np.array([[np.sum(y_h[i] == k) for k in range(K)] for i in range(I)], dtype=float)
    base_p = counts_h.sum(axis=0) / counts_h.sum()
    base_nrps = float(IM.risk_items(np.broadcast_to(base_p, (I, K)), counts_h, "nrps").mean())

    judges = {
        "Judge_A_sharp_shifted": (2.5, np.array([[1.6, 2.8]])),
        "Judge_B_calibrated": (1.2, np.array([[-0.6, 0.6]])),
        "Judge_C_moderate_shifted": (1.8, np.array([[0.8, 2.0]])),
    }
    rows = []
    for name, (a_j, tau_j) in judges.items():
        q = IM.grm_probs_grid(theta_i, np.array([[a_j]]), tau_j)[:, 0, :]
        # Fit GRM discrimination to judge soft probs against theta_i
        ii = np.repeat(np.zeros(I, dtype=np.int64), K)
        jj = np.repeat(np.arange(I), K)
        yy = np.tile(np.arange(K), I)
        ww = q.ravel()
        a_fit, tau_fit = IM.fit_item_params_fixed_thetas(
            ii, jj, yy, 1, K, theta_i, l2=0.01, positive_a=True, weights=ww, seed=401
        )
        nrps = float(IM.risk_items(q, counts_h, "nrps").mean())
        ce = float(IM.risk_items(q, counts_h, "ce").mean())
        brier = float(IM.risk_items(q, counts_h, "brier").mean())
        tvd = float(IM.tvd_items(q, counts_h).mean())
        q_mean = q @ np.arange(K, dtype=float)
        h_mean = (counts_h / counts_h.sum(axis=1, keepdims=True)) @ np.arange(K, dtype=float)
        rows.append({
            "judge": name,
            "true_a": a_j,
            "fit_a": float(a_fit[0, 0]),
            "fit_tau": [float(x) for x in tau_fit[0]],
            "pearson_with_theta": IM.safe_pearson(q_mean, theta_i[:, 0]),
            "pearson_with_human_mean": IM.safe_pearson(q_mean, h_mean),
            "nrps": nrps,
            "nrps_skill": IM.skill_score(nrps, base_nrps),
            "ce": ce,
            "brier": brier,
            "tvd": tvd,
        })
    return {"base_nrps": base_nrps, "judges": rows}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    res = {
        "seed": SEED,
        "S1_well_specified_1d": run_s1_well_specified(rng),
        "S2_misspecified_2d": run_s2_misspecified_2d(rng),
        "S3_local_dependence": run_s3_local_dependence(rng),
        "S4_judge_discrimination": run_s4_judge_discrimination(rng),
    }
    (OUT / "synthetic_irt_results.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
