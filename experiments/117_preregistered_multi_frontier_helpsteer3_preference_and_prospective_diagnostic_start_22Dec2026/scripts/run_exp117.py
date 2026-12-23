#!/usr/bin/env python3
"""Confirmatory scorer for Exp 117 (preregistered multi-frontier HelpSteer3-Preference K=7 + prospective Exp 116 test).

Verifies 2-step pre-forecast freeze (Git blobs + working-tree SHA-256s), enforces >=95% usability gate
(>=4 judges across >=2 companies), runs H117-primary (2-test Holm, n=100 single-vote draws, B=1,000x50
prompt-disjoint splits), co-registered H117-prospective (Exp 116 locked validation-only diagnostic with zero test access),
H117-dispersion (K=7 Full vs Sharp Adj vs MaxEnt stratified by multi-rater disagreement), and all pre-specified secondaries.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.stats import rankdata

EXP117_DIR = Path(__file__).resolve().parents[1]
REPO = EXP117_DIR.parents[1]
MANIFEST_PATH = EXP117_DIR / "manifest/exp117_sample_manifest.json"
AUDIT_PATH = EXP117_DIR / "manifest/sample_audit.json"
FORECAST_DIR = EXP117_DIR / "forecasts"
RESULTS_DIR = EXP117_DIR / "results"
EXP116_DIR = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026"

EPS_FLOOR = 1e-6
USABILITY_MIN_FRAC = 0.95
MIN_JUDGES = 4
MIN_COMPANIES = 2
MARGIN_SP = 1.0
PRIMARY_SEED = 202612117
K = 7
VALS = np.arange(K, dtype=np.float64)

REQUIRED_FROZEN_FILES = (
    "PROTOCOL.md",
    "REVIEW_REGISTRATION.md",
    "manifest/exp117_sample_manifest.json",
    "manifest/sample_audit.json",
    "scripts/prepare_exp117_data.py",
    "scripts/elicit_frontier_exp117.py",
    "scripts/run_exp117.py",
)

PINNED_EXTERNAL_SHA256 = {
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json": "b555aaa6da782a3ed5f58b4bda96785e83c984b45c2c20f017d7fd13f4789e15",
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts/run_exp116_prospective_diagnostic.py": "6479afe6b270f693efd7c5f3d8c7439ee2dc7035ca6ee29bb6e2043cfedb31d2",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/run_exp115_synthesis.py": "19c44a7e8ef3651a8530fded593c4a54866f02bb27334906717b42780a7f57b1",
}

CANDIDATE_JUDGES = [
    ("openai__gpt-6.3-astra", "openai"),
    ("openai__gpt-6.2-astra", "openai"),
    ("anthropic__claude-opus-5-5", "anthropic"),
    ("anthropic__claude-sonnet-5-5", "anthropic"),
    ("google__gemini-4-carbon-low", "google"),
    ("google__gemini-4-neon-low", "google"),
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze(exp_dir: Path = EXP117_DIR) -> dict:
    rp = exp_dir / "REGISTRATION.json"
    if not rp.exists():
        raise RuntimeError(f"REGISTRATION.json missing at {rp}")
    reg = json.loads(rp.read_text(encoding="utf-8"))
    rc = str(reg.get("registration_commit", ""))
    if len(rc) != 40 or any(c not in "0123456789abcdef" for c in rc.lower()):
        raise RuntimeError(f"Invalid registration_commit: {rc!r}")
    files_sha = reg.get("files_sha256")
    if not isinstance(files_sha, dict):
        raise RuntimeError("Missing files_sha256")
    missing = sorted(set(REQUIRED_FROZEN_FILES) - set(files_sha.keys()))
    if missing:
        raise RuntimeError(f"Missing required frozen files: {missing}")

    rel_root = exp_dir.resolve().relative_to(REPO.resolve()).as_posix()
    for rel, want in files_sha.items():
        p = exp_dir / rel
        if not p.exists():
            raise RuntimeError(f"Missing frozen file {rel}")
        got = sha256_file(p)
        if got != want:
            raise RuntimeError(f"Working-tree SHA mismatch for {rel}: got {got[:12]} want {want[:12]}")
        blob = subprocess.check_output(["git", "-C", str(REPO), "show", f"{rc}:{rel_root}/{rel}"])
        bsha = hashlib.sha256(blob).hexdigest()
        if bsha != want:
            raise RuntimeError(f"Git blob SHA mismatch at {rc[:8]} for {rel}: got {bsha[:12]} want {want[:12]}")
    for ext_rel, want_ext in PINNED_EXTERNAL_SHA256.items():
        ep = REPO / ext_rel
        if not ep.exists():
            raise RuntimeError(f"Missing pinned external dependency: {ext_rel}")
        got_ext = sha256_file(ep)
        if got_ext != want_ext:
            raise RuntimeError(f"Pinned external SHA mismatch for {ext_rel}: got {got_ext[:12]} want {want_ext[:12]}")
        eblob = subprocess.check_output(["git", "-C", str(REPO), "show", f"{rc}:{ext_rel}"])
        ebsha = hashlib.sha256(eblob).hexdigest()
        if ebsha != want_ext:
            raise RuntimeError(f"Pinned external Git blob SHA mismatch at {rc[:8]} for {ext_rel}: got {ebsha[:12]} want {want_ext[:12]}")
    return reg


def validate_simplex_k7(p: object) -> list[float] | None:
    if not isinstance(p, list) or len(p) != K:
        return None
    vals: list[float] = []
    for x in p:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            return None
        fx = float(x)
        if not math.isfinite(fx) or fx < 0.0:
            return None
        vals.append(fx)
    s = sum(vals)
    if not (0.98 <= s <= 1.02):
        return None
    return [v / s for v in vals]


def floor_renorm(p: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=np.float64), 0.0, None)
    k = p.shape[-1]
    s = p.sum(axis=-1, keepdims=True)
    p = np.where(s > 0, p / np.where(s > 0, s, 1.0), 1.0 / k)
    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    return p / p.sum(axis=-1, keepdims=True)


def rps_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return np.mean(f * f - 2.0 * f * g + g, axis=-1)


def ce_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return -np.sum(h * np.log(np.clip(q, 1e-12, 1.0)), axis=-1)


def tvd_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return 0.5 * np.sum(np.abs(q - h), axis=-1)


def pearson_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(x, y)[0, 1])


def spearman_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def aurc_1d(conf: np.ndarray, err: np.ndarray) -> float:
    """Area under risk-coverage curve (lower is better; sorted by descending confidence)."""
    order = np.argsort(-conf, kind="mergesort")
    e_sorted = err[order].astype(np.float64)
    n = len(e_sorted)
    if n == 0:
        return 0.0
    cum_risk = np.cumsum(e_sorted) / np.arange(1, n + 1, dtype=np.float64)
    return float(np.mean(cum_risk))


def weighted_kappa(y_true: np.ndarray, y_pred: np.ndarray, k: int = K, power: int = 1) -> float:
    n = len(y_true)
    if n == 0:
        return -np.inf
    O = np.zeros((k, k), dtype=np.float64)
    np.add.at(O, (y_true, y_pred), 1.0)
    O /= float(n)
    E = np.outer(O.sum(axis=1), O.sum(axis=0))
    idx = np.arange(k, dtype=np.float64)
    W = (np.abs(idx[:, None] - idx[None, :]) / float(k - 1)) ** power
    denom = float(np.sum(W * E))
    if denom < 1e-12:
        return -np.inf
    return float(1.0 - np.sum(W * O) / denom)


def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.max(vals)
    if not np.isfinite(m):
        return int(rng.integers(len(vals)))
    c = np.where(vals >= m - 1e-12)[0]
    return int(rng.choice(c))


def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = [0.0] * m
    run = 0.0
    for rank, idx in enumerate(order):
        run = max(run, min(1.0, (m - rank) * pvals[idx]))
        adj[idx] = run
    return adj


def summarize_boot(arr: np.ndarray) -> dict[str, float]:
    a = np.asarray(arr, dtype=np.float64)
    a = a[np.isfinite(a)]
    p_up = float(((a <= 0.0).sum() + 1) / (len(a) + 1))
    p_dn = float(((a >= 0.0).sum() + 1) / (len(a) + 1))
    return {
        "mean": float(np.mean(a)),
        "sd": float(np.std(a, ddof=1)) if len(a) > 1 else 0.0,
        "lo": float(np.percentile(a, 2.5)),
        "hi": float(np.percentile(a, 97.5)),
        "p_raw": float(min(1.0, 2.0 * min(p_up, p_dn))),
    }


def apply_verdict(sp_stat: dict[str, float], pe_stat: dict[str, float]) -> str:
    for s in (sp_stat, pe_stat):
        if not (math.isfinite(s["mean"]) and math.isfinite(s["lo"]) and math.isfinite(s["hi"]) and math.isfinite(s["p_holm"])):
            return "INCONCLUSIVE"
    if any((s["mean"] < 0.0 and s["p_holm"] < 0.05) or s["hi"] < MARGIN_SP for s in (sp_stat, pe_stat)):
        return "REFUTED"
    if all(s["mean"] > 0.0 and s["p_holm"] < 0.05 and s["hi"] >= MARGIN_SP for s in (sp_stat, pe_stat)):
        return "CONFIRMED"
    return "INCONCLUSIVE"


def lovo_human_reference(C: np.ndarray) -> dict[str, float]:
    """Leave-one-vote-out human reference nRPS on multi-rater count matrix C (N, K)."""
    ok = C.sum(axis=1) >= 2
    C = C[ok]
    n_tot = C.sum(axis=1)
    rps_items = np.zeros(len(C), dtype=np.float64)
    for k in range(K):
        ck = C[:, k]
        rest = C.copy()
        rest[:, k] -= 1.0
        share = np.where(ck[:, None] > 0, rest / np.maximum(n_tot - 1.0, 1.0)[:, None], 1.0 / K)
        q = floor_renorm(share)
        h = np.zeros_like(q)
        h[:, k] = 1.0
        rps_items += (ck / n_tot) * rps_vec(q, h)
    return {"lovo_nrps": float(np.mean(rps_items)), "n_items": int(len(C))}


def compute_dominance_both(Q: np.ndarray, H: np.ndarray, draws: int = 2000, seed: int = 202612118) -> dict[str, float]:
    """Compute BOTH pooled any-judge joint-win AND max single-judge joint-win (closing Round 9 Reviewer 2 audit)."""
    J, N, _ = Q.shape
    mu_Q = np.einsum("jnk,k->jn", Q, VALS)
    mu_H = H @ VALS
    rps_mat = np.stack([rps_vec(Q[j], H) for j in range(J)], axis=0)
    rng = np.random.default_rng(seed)
    per_judge = np.zeros(J, dtype=np.int64)
    any_joint = 0
    for _ in range(draws):
        idx = rng.integers(0, N, size=N)
        r = rps_mat[:, idx].mean(axis=1)
        sp = np.array([spearman_1d(mu_Q[j, idx], mu_H[idx]) for j in range(J)])
        pe = np.array([pearson_1d(mu_Q[j, idx], mu_H[idx]) for j in range(J)])
        jr, js, jp = pick_max(-r, rng), pick_max(sp, rng), pick_max(pe, rng)
        if jr == js == jp:
            any_joint += 1
            per_judge[jr] += 1
    return {
        "pooled_any_judge_joint_win": any_joint / float(draws),
        "max_single_judge_joint_win": float(np.max(per_judge) / float(draws)),
        "per_judge_joint_win": (per_judge / float(draws)).tolist(),
    }


def load_data(reg_commit: str) -> tuple[list[dict], list[str], np.ndarray, np.ndarray, np.ndarray, dict]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    tasks = manifest["tasks"]
    counts_payload = "\n".join(f"{t['task_id']}|{t['counts']}" for t in tasks) + "\n"
    assert hashlib.sha256(counts_payload.encode("utf-8")).hexdigest() == manifest["counts_sha256"], "counts_sha256 mismatch!"
    C = np.array([t["counts"] for t in tasks], dtype=np.float64)
    H = C / C.sum(axis=-1, keepdims=True)

    expected_batch = {str(t["task_id"]): int(t["batch_id"]) for t in tasks}
    usable_judges, companies, q_list = [], set(), []
    valid_counts, excluded = {}, {}
    for j, co in CANDIDATE_JUDGES:
        fp = FORECAST_DIR / f"{j}.jsonl"
        preds = {}
        if fp.exists():
            for line in fp.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                if obj.get("registration_commit") != reg_commit or obj.get("judge") != j:
                    continue
                pv = validate_simplex_k7(obj.get("p"))
                tid = str(obj.get("task_id", ""))
                if pv is not None and tid in expected_batch and obj.get("batch_id") == expected_batch[tid] and tid not in preds:
                    preds[tid] = pv
        valid_counts[j] = len(preds)
        frac = len(preds) / float(len(tasks))
        if frac >= USABILITY_MIN_FRAC:
            usable_judges.append(j)
            companies.add(co)
            mat = np.array([preds.get(str(t["task_id"]), [1.0 / K] * K) for t in tasks], dtype=np.float64)
            q_list.append(floor_renorm(mat))
        else:
            excluded[j] = {"valid": len(preds), "total": len(tasks), "frac": round(frac, 4)}

    assert len(usable_judges) >= MIN_JUDGES and len(companies) >= MIN_COMPANIES, (
        f"Usability gate failed: {len(usable_judges)} judges across {len(companies)} companies"
    )
    return tasks, usable_judges, np.stack(q_list, axis=0), C, H, {
        "usable_judges": usable_judges,
        "n_companies": len(companies),
        "valid_counts": valid_counts,
        "excluded_judges": excluded,
    }


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    reg = verify_freeze(EXP117_DIR)
    reg_commit = str(reg["registration_commit"])
    tasks, judges, Q, C, H, pool_meta = load_data(reg_commit)
    J, N, _ = Q.shape
    mu_Q = np.einsum("jnk,k->jn", Q, VALS)
    mu_H = H @ VALS

    # Reference metrics
    emp_base = floor_renorm(C.sum(axis=0) / C.sum())
    base_rps = float(np.mean(rps_vec(np.broadcast_to(emp_base, H.shape), H)))
    uni_rps = float(np.mean(rps_vec(np.full_like(H, 1.0 / K), H)))
    lovo = lovo_human_reference(C)

    # Per-judge table
    co_map = dict(CANDIDATE_JUDGES)
    y_maj = np.argmax(H, axis=1)
    y_3way = np.where(mu_H < 2.5, 0, np.where(mu_H > 3.5, 2, 1))
    judge_rows = []
    for j, jname in enumerate(judges):
        r_j = float(np.mean(rps_vec(Q[j], H)))
        sk = 100.0 * (1.0 - r_j / base_rps)
        ce_j = float(np.mean(ce_vec(Q[j], H)))
        tvd_j = 100.0 * float(np.mean(tvd_vec(Q[j], H)))
        sp_j = spearman_1d(mu_Q[j], mu_H)
        pe_j = pearson_1d(mu_Q[j], mu_H)
        p_a = float(np.mean(Q[j, :, :3].sum(axis=1)))
        p_t = float(np.mean(Q[j, :, 3]))
        p_b = float(np.mean(Q[j, :, 4:].sum(axis=1)))
        pred7 = np.argmax(Q[j], axis=1)
        q3 = np.column_stack([Q[j, :, :3].sum(axis=1), Q[j, :, 3], Q[j, :, 4:].sum(axis=1)])
        pred3 = np.argmax(q3, axis=1)
        judge_rows.append({
            "judge": jname,
            "company": co_map[jname],
            "nrps": r_j,
            "skill_sp": sk,
            "ce_nats": ce_j,
            "tvd_x100": tvd_j,
            "spearman": sp_j,
            "pearson": pe_j,
            "acc_7way": float(np.mean(pred7 == y_maj)),
            "acc_3way": float(np.mean(pred3 == y_3way)),
            "kappa_linear": weighted_kappa(y_maj, pred7, K, power=1),
            "kappa_quad": weighted_kappa(y_maj, pred7, K, power=2),
            "mean_grade": float(np.mean(mu_Q[j])),
            "mean_p_a_tie_b": [p_a, p_t, p_b],
        })

    n_above_base = sum(1 for r in judge_rows if r["skill_sp"] > 0.0)
    dom = compute_dominance_both(Q, H)

    # Primary confirmatory bootstrap (n=100, B=1,000x50 prompt-disjoint splits) + val_skill>0 + agreement + downstream
    rng = np.random.default_rng(PRIMARY_SEED)
    rps_mat = np.stack([rps_vec(Q[j], H) for j in range(J)], axis=0)
    ce_mat = np.stack([ce_vec(Q[j], H) for j in range(J)], axis=0)
    tvd_mat = np.stack([tvd_vec(Q[j], H) for j in range(J)], axis=0)
    q3_all = np.stack([np.column_stack([Q[j, :, :3].sum(axis=1), Q[j, :, 3], Q[j, :, 4:].sum(axis=1)]) for j in range(J)], axis=0)
    h3 = np.column_stack([H[:, :3].sum(axis=1), H[:, 3], H[:, 4:].sum(axis=1)])

    reps, splits = 1000, 50
    n_bud = 100
    sp_rep, pe_rep = np.zeros(reps), np.zeros(reps)
    ce_sp_rep, ce_pe_rep = np.zeros(reps), np.zeros(reps)
    tvd_sp_rep, tvd_pe_rep = np.zeros(reps), np.zeros(reps)
    vpos_sp_rep, vpos_pe_rep = np.zeros(reps), np.zeros(reps)
    vpos_fb = 0
    acc7_rep, acc3_rep, kap_rep, kapq_rep = np.zeros(reps), np.zeros(reps), np.zeros(reps), np.zeros(reps)
    mae_sp_rep, mae_pe_rep = np.zeros(reps), np.zeros(reps)
    wina_sp_rep, wina_pe_rep = np.zeros(reps), np.zeros(reps)
    tie_sp_rep, tie_pe_rep = np.zeros(reps), np.zeros(reps)
    winb_sp_rep, winb_pe_rep = np.zeros(reps), np.zeros(reps)
    acc3g_sp_rep, acc3g_pe_rep = np.zeros(reps), np.zeros(reps)
    aurc_sp_rep, aurc_pe_rep = np.zeros(reps), np.zeros(reps)
    pred3_all = np.argmax(q3_all, axis=2)
    conf3_all = np.max(q3_all, axis=2)
    err3_all = (pred3_all != y_3way[None, :]).astype(np.float64)
    pick_counts = {s: np.zeros(J, dtype=np.int64) for s in ("nrps", "spearman", "pearson")}

    for r_i in range(reps):
        draw = rng.integers(0, N, size=N)
        uniq, mults = np.unique(draw, return_counts=True)
        d_sp, d_pe, d_ces, d_cep, d_tvs, d_tvp = [], [], [], [], [], []
        d_vs, d_vp, d_a7, d_a3, d_kp, d_kq, d_ms, d_mp = [], [], [], [], [], [], [], []
        d_was, d_wap, d_tis, d_tip, d_wbs, d_wbp, d_ac3s, d_ac3p, d_aus, d_aup = [], [], [], [], [], [], [], [], [], []
        for _ in range(splits):
            perm = rng.permutation(len(uniq))
            half = len(uniq) // 2
            val_u, test_u = uniq[perm[:half]], uniq[perm[half:]]
            test_m = mults[perm[half:]]
            test_idx = np.repeat(test_u, test_m)
            vi = rng.choice(val_u, size=n_bud, replace=False)

            y_v = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_v = np.eye(K, dtype=np.float64)[y_v]
            yf = y_v.astype(np.float64)

            rv = np.array([float(np.mean(rps_vec(Q[j, vi], h_v))) for j in range(J)])
            spv = np.array([spearman_1d(mu_Q[j, vi], yf) for j in range(J)])
            pev = np.array([pearson_1d(mu_Q[j, vi], yf) for j in range(J)])

            j_pr = pick_max(-rv, rng)
            j_sp = pick_max(spv, rng)
            j_pe = pick_max(pev, rng)
            pick_counts["nrps"][j_pr] += 1
            pick_counts["spearman"][j_sp] += 1
            pick_counts["pearson"][j_pe] += 1

            # Base-rate denominator from pool half
            base_p = floor_renorm(C[val_u].sum(axis=0) / C[val_u].sum())
            bt = float(np.mean(rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
            tr = rps_mat[:, test_idx].mean(axis=1)
            tc = ce_mat[:, test_idx].mean(axis=1)
            tt = tvd_mat[:, test_idx].mean(axis=1)

            d_sp.append(100.0 * (tr[j_sp] - tr[j_pr]) / bt)
            d_pe.append(100.0 * (tr[j_pe] - tr[j_pr]) / bt)
            d_ces.append(tc[j_sp] - tc[j_pr])
            d_cep.append(tc[j_pe] - tc[j_pr])
            d_tvs.append(100.0 * (tt[j_sp] - tt[j_pr]))
            d_tvp.append(100.0 * (tt[j_pe] - tt[j_pr]))

            # Leak-free val_skill > 0
            bv_p = floor_renorm(np.bincount(y_v, minlength=K).astype(np.float64) / float(n_bud))
            bv_rps = float(np.mean(rps_vec(np.broadcast_to(bv_p, h_v.shape), h_v)))
            elig = np.where(rv < bv_rps)[0]
            if len(elig) >= 2:
                jp2 = int(elig[pick_max(-rv[elig], rng)])
                js2 = int(elig[pick_max(spv[elig], rng)])
                je2 = int(elig[pick_max(pev[elig], rng)])
            else:
                vpos_fb += 1
                jp2, js2, je2 = j_pr, j_sp, j_pe
            d_vs.append(100.0 * (tr[js2] - tr[jp2]) / bt)
            d_vp.append(100.0 * (tr[je2] - tr[jp2]) / bt)

            # Agreement selectors on validation
            p7v = np.argmax(Q[:, vi, :], axis=2)
            a7 = np.mean(p7v == y_v[None, :], axis=1)
            y3v = np.where(y_v < 3, 0, np.where(y_v > 3, 2, 1))
            p3v = np.argmax(q3_all[:, vi, :], axis=2)
            a3 = np.mean(p3v == y3v[None, :], axis=1)
            kp = np.array([weighted_kappa(y_v, p7v[j], K, power=1) for j in range(J)])
            kq = np.array([weighted_kappa(y_v, p7v[j], K, power=2) for j in range(J)])
            d_a7.append(100.0 * (tr[pick_max(a7, rng)] - tr[j_pr]) / bt)
            d_a3.append(100.0 * (tr[pick_max(a3, rng)] - tr[j_pr]) / bt)
            d_kp.append(100.0 * (tr[pick_max(kp, rng)] - tr[j_pr]) / bt)
            d_kq.append(100.0 * (tr[pick_max(kq, rng)] - tr[j_pr]) / bt)

            # Downstream test tasks (positive = proper-selected judge beats correlation-selected judge)
            mae_t = np.mean(np.abs(mu_Q[:, test_idx] - mu_H[None, test_idx]), axis=1)
            d_ms.append(mae_t[j_sp] - mae_t[j_pr])
            d_mp.append(mae_t[j_pe] - mae_t[j_pr])
            wina_t = np.mean(np.abs(q3_all[:, test_idx, 0] - h3[None, test_idx, 0]), axis=1)
            tie_t = np.mean(np.abs(q3_all[:, test_idx, 1] - h3[None, test_idx, 1]), axis=1)
            winb_t = np.mean(np.abs(q3_all[:, test_idx, 2] - h3[None, test_idx, 2]), axis=1)
            acc3_t = 1.0 - np.mean(err3_all[:, test_idx], axis=1)
            aurc_t = np.array([aurc_1d(conf3_all[j, test_idx], err3_all[j, test_idx]) for j in range(J)])
            d_was.append(wina_t[j_sp] - wina_t[j_pr])
            d_wap.append(wina_t[j_pe] - wina_t[j_pr])
            d_tis.append(tie_t[j_sp] - tie_t[j_pr])
            d_tip.append(tie_t[j_pe] - tie_t[j_pr])
            d_wbs.append(winb_t[j_sp] - winb_t[j_pr])
            d_wbp.append(winb_t[j_pe] - winb_t[j_pr])
            d_ac3s.append(acc3_t[j_pr] - acc3_t[j_sp])
            d_ac3p.append(acc3_t[j_pr] - acc3_t[j_pe])
            d_aus.append(aurc_t[j_sp] - aurc_t[j_pr])
            d_aup.append(aurc_t[j_pe] - aurc_t[j_pr])

        sp_rep[r_i], pe_rep[r_i] = np.mean(d_sp), np.mean(d_pe)
        ce_sp_rep[r_i], ce_pe_rep[r_i] = np.mean(d_ces), np.mean(d_cep)
        tvd_sp_rep[r_i], tvd_pe_rep[r_i] = np.mean(d_tvs), np.mean(d_tvp)
        vpos_sp_rep[r_i], vpos_pe_rep[r_i] = np.mean(d_vs), np.mean(d_vp)
        acc7_rep[r_i], acc3_rep[r_i], kap_rep[r_i], kapq_rep[r_i] = np.mean(d_a7), np.mean(d_a3), np.mean(d_kp), np.mean(d_kq)
        mae_sp_rep[r_i], mae_pe_rep[r_i] = np.mean(d_ms), np.mean(d_mp)
        wina_sp_rep[r_i], wina_pe_rep[r_i] = np.mean(d_was), np.mean(d_wap)
        tie_sp_rep[r_i], tie_pe_rep[r_i] = np.mean(d_tis), np.mean(d_tip)
        winb_sp_rep[r_i], winb_pe_rep[r_i] = np.mean(d_wbs), np.mean(d_wbp)
        acc3g_sp_rep[r_i], acc3g_pe_rep[r_i] = np.mean(d_ac3s), np.mean(d_ac3p)
        aurc_sp_rep[r_i], aurc_pe_rep[r_i] = np.mean(d_aus), np.mean(d_aup)

    s_sp, s_pe = summarize_boot(sp_rep), summarize_boot(pe_rep)
    h_p = holm_adjust([s_sp["p_raw"], s_pe["p_raw"]])
    s_sp["p_holm"], s_pe["p_holm"] = h_p[0], h_p[1]
    verdict = apply_verdict(s_sp, s_pe)

    # Co-registered H117-prospective: apply Exp 116 locked validation-only diagnostic (ZERO test leakage!)
    sys.path.insert(0, str(EXP116_DIR / "scripts"))
    import run_exp116_prospective_diagnostic as R116
    locked116 = json.loads((EXP116_DIR / "results/exp116_locked_prospective_model.json").read_text(encoding="utf-8"))
    ds117_for_116 = {
        "name": "exp117_helpsteer3_pref_f6",
        "family": "HelpSteer3_Pref",
        "pool_type": "frontier",
        "K": K,
        "judges": judges,
        "Q": Q,
        "C": C,
        "H": H,
        "clusters": [str(t["group_id"]) for t in tasks],
    }
    prosp_eval = R116.evaluate_pool(ds117_for_116, n_budget=100, reps=80, splits=5)
    m1_sp = locked116["vs_spearman"]["locked_model_1feat"]
    m1_pe = locked116["vs_pearson"]["locked_model_1feat"]
    m2_sp = locked116["vs_spearman"]["locked_model_2feat"]
    m2_pe = locked116["vs_pearson"]["locked_model_2feat"]
    oof_sp_m = prosp_eval["oof_sp_gain"]["mean"]
    oof_pe_m = prosp_eval["oof_pe_gain"]["mean"]
    pred_lodfo_sp = m1_sp["w_oof"] * oof_sp_m + m1_sp["b"]
    pred_lodfo_pe = m1_pe["w_oof"] * oof_pe_m + m1_pe["b"]
    pred_2f_sp = m2_sp["w_oof"] * oof_sp_m + m2_sp["w_pdis"] * prosp_eval["p_disagree_sp_mean"] + m2_sp["b"]
    pred_2f_pe = m2_pe["w_oof"] * oof_pe_m + m2_pe["w_pdis"] * prosp_eval["p_disagree_pe_mean"] + m2_pe["b"]
    prospective_out = {
        "locked_triage_threshold_sp": locked116["triage_threshold_sp"],
        "val_only_oof_sp_gain_mean": oof_sp_m,
        "val_only_oof_pe_gain_mean": oof_pe_m,
        "val_only_p_disagree_sp": prosp_eval["p_disagree_sp_mean"],
        "val_only_p_disagree_pe": prosp_eval["p_disagree_pe_mean"],
        "val_only_rho_pool_sp": prosp_eval["val_rho_pool_sp_mean"],
        "locked_1feat_pred_sp": pred_lodfo_sp,
        "locked_1feat_pred_pe": pred_lodfo_pe,
        "locked_2feat_pred_sp": pred_2f_sp,
        "locked_2feat_pred_pe": pred_2f_pe,
        "realized_primary_test_sp": s_sp["mean"],
        "realized_primary_test_pe": s_pe["mean"],
        "direct_oof_abs_err_sp": abs(oof_sp_m - s_sp["mean"]),
        "direct_oof_abs_err_pe": abs(oof_pe_m - s_pe["mean"]),
        "prospective_regime_match_sp": bool((oof_sp_m > 1.0) == (s_sp["mean"] > 1.0)),
        "prospective_regime_match_pe": bool((oof_pe_m > 1.0) == (s_pe["mean"] > 1.0)),
        "flag_rate_sp": prosp_eval["flag_rate_sp"],
        "gated_vs_corr_sp_gain": prosp_eval["gated_vs_corr_sp_gain"],
    }

    # H117-dispersion: K=7 exact mean-matched sharp collapse vs MaxEnt (overall + stratified by multi-rater disagreement)
    sys.path.insert(0, str(REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts"))
    import run_exp115_synthesis as R115
    disp_out = R115.run_audit_a_dispersion(ds117_for_116)
    var_h = np.sum(H * (VALS[None, :] - mu_H[:, None]) ** 2, axis=1)
    med_var = float(np.median(var_h))
    high_mask = var_h > med_var
    low_mask = ~high_mask
    if np.any(high_mask) and np.any(low_mask):
        ds_hi = dict(ds117_for_116, Q=Q[:, high_mask, :], C=C[high_mask], H=H[high_mask], clusters=[ds117_for_116["clusters"][i] for i in np.where(high_mask)[0]])
        ds_lo = dict(ds117_for_116, Q=Q[:, low_mask, :], C=C[low_mask], H=H[low_mask], clusters=[ds117_for_116["clusters"][i] for i in np.where(low_mask)[0]])
        d_hi = R115.run_audit_a_dispersion(ds_hi)
        d_lo = R115.run_audit_a_dispersion(ds_lo)
        disp_out["disagreement_stratified"] = {
            "median_var_h": med_var,
            "n_high": int(np.sum(high_mask)),
            "n_low": int(np.sum(low_mask)),
            "high_disagreement_full_minus_adj_sp": d_hi["mean_full_minus_adj_sp"],
            "low_disagreement_full_minus_adj_sp": d_lo["mean_full_minus_adj_sp"],
            "high_disagreement_full_minus_maxent_sp": d_hi["mean_full_minus_maxent_sp"],
            "low_disagreement_full_minus_maxent_sp": d_lo["mean_full_minus_maxent_sp"],
        }
    recal_out = R115.run_audit_b_recal_phase(ds117_for_116, budgets=(100,), reps=60, splits=5)

    primary_block = {
        "vs_spearman_nrps_sp": s_sp,
        "vs_pearson_nrps_sp": s_pe,
        "ce_vs_spearman": summarize_boot(ce_sp_rep),
        "ce_vs_pearson": summarize_boot(ce_pe_rep),
        "tvd_vs_spearman": summarize_boot(tvd_sp_rep),
        "tvd_vs_pearson": summarize_boot(tvd_pe_rep),
    }

    out = {
        "schema_version": "exp117-results-v1",
        "mode": "confirmatory",
        "registration_commit": reg_commit,
        "headline_verdict_n100": verdict,
        "dominance": dom,
        "pool_meta": pool_meta,
        "reference": {
            "n_items": int(N),
            "total_human_votes": int(C.sum()),
            "base_rate_rps": base_rps,
            "uniform_rps": uni_rps,
            "human_lovo": lovo,
            "n_judges_above_base": n_above_base,
            "human_mean_grade": float(np.mean(mu_H)),
        },
        "judges": judge_rows,
        "primary_n100": primary_block,
        "primary_as_is": {"100": primary_block},
        "secondary_val_skill_gt0_n100": {
            "vs_spearman_nrps_sp": summarize_boot(vpos_sp_rep),
            "vs_pearson_nrps_sp": summarize_boot(vpos_pe_rep),
            "fallback_rate": vpos_fb / float(reps * splits),
        },
        "secondary_agreement_n100": {
            "vs_acc_7way": summarize_boot(acc7_rep),
            "vs_acc_3way": summarize_boot(acc3_rep),
            "vs_kappa_linear": summarize_boot(kap_rep),
            "vs_kappa_quad": summarize_boot(kapq_rep),
        },
        "secondary_downstream_n100": {
            "expected_pref_mae_vs_sp": summarize_boot(mae_sp_rep),
            "expected_pref_mae_vs_pe": summarize_boot(mae_pe_rep),
            "win_a_mae_vs_sp": summarize_boot(wina_sp_rep),
            "win_a_mae_vs_pe": summarize_boot(wina_pe_rep),
            "tie_mae_vs_sp": summarize_boot(tie_sp_rep),
            "tie_mae_vs_pe": summarize_boot(tie_pe_rep),
            "win_b_mae_vs_sp": summarize_boot(winb_sp_rep),
            "win_b_mae_vs_pe": summarize_boot(winb_pe_rep),
            "acc_3way_gain_vs_sp": summarize_boot(acc3g_sp_rep),
            "acc_3way_gain_vs_pe": summarize_boot(acc3g_pe_rep),
            "aurc_gain_vs_sp": summarize_boot(aurc_sp_rep),
            "aurc_gain_vs_pe": summarize_boot(aurc_pe_rep),
        },
        "pick_shares_n100": {
            sel: {judges[i]: float(pick_counts[sel][i] / float(reps * splits)) for i in range(J)}
            for sel in ("nrps", "spearman", "pearson")
        },
        "h117_prospective_exp116_test": prospective_out,
        "h117_dispersion_k7": disp_out,
        "h117_cv5_recal_n100": recal_out["by_n"]["100"],
    }

    (RESULTS_DIR / "exp117_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    with (RESULTS_DIR / "exp117_judge_table.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["judge", "company", "nrps", "skill_sp", "ce_nats", "tvd_x100", "spearman", "pearson", "acc_7way", "acc_3way", "kappa_linear", "kappa_quad", "mean_grade"])
        w.writeheader()
        for r in judge_rows:
            w.writerow({k: r[k] for k in w.fieldnames})

    print(f"EXP 117 VERDICT: {verdict}")
    print(f"  Judges > base: {n_above_base}/{J}, pooled joint-win: {100*dom['pooled_any_judge_joint_win']:.2f}%, max-judge: {100*dom['max_single_judge_joint_win']:.2f}%")
    print(f"  vs Sp: {s_sp['mean']:+.2f} [{s_sp['lo']:+.2f}, {s_sp['hi']:+.2f}] (p_Holm={s_sp['p_holm']:.4f})")
    print(f"  vs Pe: {s_pe['mean']:+.2f} [{s_pe['lo']:+.2f}, {s_pe['hi']:+.2f}] (p_Holm={s_pe['p_holm']:.4f})")
    print(f"  H117-prospective (Exp 116 val-only): oof_sp={oof_sp_m:+.2f} vs realized={s_sp['mean']:+.2f} (match={prospective_out['prospective_regime_match_sp']}); oof_pe={oof_pe_m:+.2f} vs realized={s_pe['mean']:+.2f} (match={prospective_out['prospective_regime_match_pe']})")
    print(f"  H117-dispersion (K=7): Full-Adj={disp_out['mean_full_minus_adj_sp']:+.2f} ({disp_out['n_judges_full_beats_adj']}/{J}), Full-MaxEnt={disp_out['mean_full_minus_maxent_sp']:+.2f} ({disp_out['n_judges_full_beats_maxent']}/{J})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
