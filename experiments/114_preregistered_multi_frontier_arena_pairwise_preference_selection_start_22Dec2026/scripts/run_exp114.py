#!/usr/bin/env python3
"""Confirmatory & secondary analysis for Exp 114 (Arena 140k 6-frontier pairwise preference, K=3).

Enforces 2-step pre-forecast git freeze (verifying BOTH committed Git blobs and working-tree files),
label-table SHA-256 verification, strict simplex validation with provenance binding,
shared precomputed splits across 5-fold CV recalibration modes (200 x 10), and expanded-multiplicity AURC.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import rankdata

EXP114_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = EXP114_DIR.parents[1]
MANIFEST_PATH = EXP114_DIR / "manifest/exp114_sample_manifest.json"
AUDIT_PATH = EXP114_DIR / "manifest/sample_audit.json"
LABELS_CACHE = Path("/tmp/exp114_labels_private.jsonl")
FORECAST_DIR = EXP114_DIR / "forecasts"
RESULTS_DIR = EXP114_DIR / "results"

EPS_FLOOR = 1e-6
USABILITY_MIN_FRAC = 0.95
MARGIN_SP = 1.0
REGISTERED_REPS = 1000
REGISTERED_SPLITS = 50
REGISTERED_SEED = 202612114
REGISTERED_RECAL_REPS = 200
REGISTERED_RECAL_SPLITS = 10

REQUIRED_FROZEN_FILES = (
    "PROTOCOL.md",
    "manifest/exp114_sample_manifest.json",
    "manifest/sample_audit.json",
    "scripts/prepare_exp114_data.py",
    "scripts/elicit_frontier_exp114.py",
    "scripts/run_exp114.py",
)

EXPECTED_JUDGES = (
    "openai__gpt-6.3-astra",
    "openai__gpt-6.2-astra",
    "anthropic__claude-opus-5-5",
    "anthropic__claude-sonnet-5-5",
    "google__gemini-4-carbon-low",
    "google__gemini-4-neon-low",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def validate_simplex_k3(p: object) -> list[float] | None:
    if not isinstance(p, list) or len(p) != 3:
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


def verify_freeze(exp_dir: Path, repo_root: Path = REPO_ROOT) -> dict:
    reg_p = exp_dir / "REGISTRATION.json"
    if not reg_p.exists():
        raise RuntimeError(f"Freeze check failed: missing {reg_p}")
    reg = json.loads(reg_p.read_text(encoding="utf-8"))
    commit = str(reg.get("registration_commit", ""))
    if len(commit) != 40:
        raise RuntimeError(f"Freeze check failed: invalid registration_commit={commit!r}")
    chk = subprocess.run(
        ["git", "-C", str(repo_root), "cat-file", "-e", f"{commit}^{{commit}}"],
        capture_output=True,
        text=True,
    )
    if chk.returncode != 0:
        raise RuntimeError(f"Freeze check failed: commit {commit} not found in git repo")

    rel_exp = exp_dir.resolve().relative_to(repo_root.resolve()).as_posix()
    fmap = reg.get("files_sha256", {})
    for rel in REQUIRED_FROZEN_FILES:
        if rel not in fmap:
            raise RuntimeError(f"Freeze check failed: {rel} missing from REGISTRATION.json")
        fp = exp_dir / rel
        if not fp.exists():
            raise RuntimeError(f"Freeze check failed: {fp} missing on disk")
        actual = sha256_file(fp)
        if actual != fmap[rel]:
            raise RuntimeError(f"Freeze check failed: working-tree SHA mismatch on {rel}")
        blob = subprocess.run(
            ["git", "-C", str(repo_root), "show", f"{commit}:{rel_exp}/{rel}"],
            capture_output=True,
        )
        if blob.returncode != 0:
            raise RuntimeError(f"Freeze check failed: {rel} not committed at {commit}")
        blob_sha = sha256_bytes(blob.stdout)
        if blob_sha != fmap[rel]:
            raise RuntimeError(f"Freeze check failed: Git blob SHA mismatch on {rel} at {commit}")
    return reg


def floor_renorm(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, dtype=np.float64)
    k = p.shape[-1]
    p = np.clip(p, 0.0, None)
    s = p.sum(axis=-1, keepdims=True)
    p = np.where(s > 0, p / np.where(s > 0, s, 1.0), 1.0 / k)
    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    return p / p.sum(axis=-1, keepdims=True)


def rps_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return np.mean(f * f - 2.0 * f * g + g, axis=-1)


def ce_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return -np.sum(h * np.log(np.clip(q, EPS_FLOOR, 1.0)), axis=-1)


def tvd_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return 0.5 * np.sum(np.abs(q - h), axis=-1)


def pearson_vec(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(x, y)[0, 1])


def spearman_vec(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def linear_cohen_kappa(y_pred: np.ndarray, y_true: np.ndarray, k: int = 3) -> float:
    n = len(y_true)
    if n == 0:
        return -np.inf
    d_obs = float(np.mean(np.abs(y_pred - y_true) / (k - 1)))
    p_hist = np.bincount(y_pred, minlength=k) / n
    t_hist = np.bincount(y_true, minlength=k) / n
    idx = np.arange(k, dtype=np.float64)
    w_mat = np.abs(idx[:, None] - idx[None, :]) / (k - 1)
    d_exp = float(p_hist @ w_mat @ t_hist)
    if d_exp < 1e-12:
        return -np.inf
    return float(1.0 - d_obs / d_exp)


def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.max(vals)
    if not np.isfinite(m):
        return int(rng.integers(len(vals)))
    c = np.where(vals >= m - 1e-12)[0]
    return int(rng.choice(c))


def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m, dtype=np.float64)
    running = 0.0
    for rank, idx in enumerate(order):
        val = (m - rank) * pvals[idx]
        running = max(running, val)
        adj[idx] = min(1.0, running)
    return [float(x) for x in adj]


def summarize_boot(arr: np.ndarray) -> dict:
    arr = np.asarray(arr, dtype=np.float64)
    b = len(arr)
    p_up = (1.0 + float(np.sum(arr <= 0.0))) / (b + 1.0)
    p_dn = (1.0 + float(np.sum(arr >= 0.0))) / (b + 1.0)
    p2 = min(1.0, 2.0 * min(p_up, p_dn))
    return {
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "lo": float(np.percentile(arr, 2.5)),
        "hi": float(np.percentile(arr, 97.5)),
        "p_unadj": float(p2),
    }


def apply_verdict(sp_stat: dict, pe_stat: dict, margin_sp: float = MARGIN_SP) -> str:
    """Mutually exclusive decision rule (REFUTED checked first, then CONFIRMED, else INCONCLUSIVE)."""
    for st in (sp_stat, pe_stat):
        if not all(math.isfinite(st[k]) for k in ("mean", "hi", "p_holm")):
            return "INCONCLUSIVE"
    for st in (sp_stat, pe_stat):
        if (st["mean"] < 0.0 and st["p_holm"] < 0.05) or (st["hi"] < margin_sp):
            return "REFUTED"
    if (
        sp_stat["mean"] > 0.0
        and pe_stat["mean"] > 0.0
        and sp_stat["p_holm"] < 0.05
        and pe_stat["p_holm"] < 0.05
        and sp_stat["hi"] >= margin_sp
        and pe_stat["hi"] >= margin_sp
    ):
        return "CONFIRMED"
    return "INCONCLUSIVE"


GRADES = np.array([0.0, 1.0, 2.0], dtype=np.float64)


def apply_tilt_1p(log_q: np.ndarray, delta: float) -> np.ndarray:
    logits = log_q + delta * GRADES[None, :]
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))


def fit_tilt_1p(log_q: np.ndarray, y: np.ndarray) -> float:
    def nll(d: float) -> float:
        logits = log_q + d * GRADES[None, :]
        m = np.max(logits, axis=-1)
        lse = np.log(np.sum(np.exp(logits - m[:, None]), axis=-1)) + m
        return float(np.mean(lse - logits[np.arange(len(y)), y])) + 1e-4 * d * d

    res = minimize_scalar(nll, bounds=(-5.0, 5.0), method="bounded")
    return float(res.x) if (res.success and math.isfinite(float(res.x))) else 0.0


def apply_temp_tilt_2p(log_q: np.ndarray, tau: float, delta: float) -> np.ndarray:
    logits = tau * log_q + delta * GRADES[None, :]
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))


def fit_temp_tilt_2p(log_q: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    def nll(params: np.ndarray) -> float:
        tau, d = float(params[0]), float(params[1])
        logits = tau * log_q + d * GRADES[None, :]
        m = np.max(logits, axis=-1)
        lse = np.log(np.sum(np.exp(logits - m[:, None]), axis=-1)) + m
        return float(np.mean(lse - logits[np.arange(len(y)), y])) + 1e-3 * ((tau - 1.0) ** 2 + d * d)

    res = minimize(nll, x0=np.array([1.0, 0.0]), bounds=[(0.1, 5.0), (-5.0, 5.0)], method="L-BFGS-B")
    if res.success and np.all(np.isfinite(res.x)):
        return float(res.x[0]), float(res.x[1])
    return 1.0, 0.0


def cv_oof_recal_nrps(log_q: np.ndarray, y: np.ndarray, h: np.ndarray, mode: str, n_folds: int = 5) -> float:
    n = len(y)
    oof_rps = np.empty(n, dtype=np.float64)
    for f in range(n_folds):
        val_mask = (np.arange(n) % n_folds) == f
        tr_mask = ~val_mask
        if mode == "1p":
            d = fit_tilt_1p(log_q[tr_mask], y[tr_mask])
            q_val = apply_tilt_1p(log_q[val_mask], d)
        else:
            tau, d = fit_temp_tilt_2p(log_q[tr_mask], y[tr_mask])
            q_val = apply_temp_tilt_2p(log_q[val_mask], tau, d)
        oof_rps[val_mask] = rps_k3(q_val, h[val_mask])
    return float(np.mean(oof_rps))


def expanded_aurc(q: np.ndarray, y: np.ndarray, mult: np.ndarray) -> float:
    """Exact replicated-observation AURC expanding integer bootstrap multiplicities, deterministic mergesort tie order."""
    mult_i = np.asarray(mult, dtype=np.int64)
    conf = np.repeat(np.max(q, axis=-1), mult_i)
    err = np.repeat((np.argmax(q, axis=-1) != y).astype(np.float64), mult_i)
    order = np.argsort(-conf, kind="mergesort")
    e_ord = err[order]
    n_tot = len(e_ord)
    risks = np.cumsum(e_ord) / np.arange(1, n_tot + 1, dtype=np.float64)
    return float(np.mean(risks))


def load_data(
    labels_cache: Path,
    reg_commit: str | None,
    forecast_dir: Path = FORECAST_DIR,
) -> tuple[list[dict], list[str], np.ndarray, np.ndarray, np.ndarray, dict]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))

    raw_by_tid: dict[str, dict] = {}
    for line in labels_cache.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            tid = str(r["task_id"])
            if tid in raw_by_tid:
                raise RuntimeError(f"Duplicate task_id {tid} in labels cache")
            yv = int(r["y"])
            if yv not in (0, 1, 2):
                raise RuntimeError(f"Invalid label y={yv} for {tid}")
            raw_by_tid[tid] = r

    tasks = []
    for t in manifest["tasks"]:
        tid = str(t["task_id"])
        r = raw_by_tid[tid]
        tasks.append(
            {
                "task_id": tid,
                "group_id": str(t["group_id"]),
                "batch_id": int(t["batch_id"]),
                "y": int(r["y"]),
                "raw_winner": str(r["raw_winner"]),
            }
        )
    digest_payload = "\n".join(f"{t['task_id']}|{t['y']}|{t['raw_winner']}" for t in tasks) + "\n"
    actual_labels_sha = sha256_bytes(digest_payload.encode("utf-8"))
    if actual_labels_sha != audit["labels_sha256"]:
        raise RuntimeError(f"Label integrity check failed: {actual_labels_sha} != {audit['labels_sha256']}")

    n_items = len(tasks)
    batch_by_tid = {t["task_id"]: t["batch_id"] for t in tasks}
    y = np.array([t["y"] for t in tasks], dtype=np.int64)
    h = np.eye(3, dtype=np.float64)[y]

    usable_judges: list[str] = []
    excluded_judges: dict[str, dict] = {}
    q_list: list[np.ndarray] = []
    valid_counts: dict[str, int] = {}

    for j in EXPECTED_JUDGES:
        fp = forecast_dir / f"{j}.jsonl"
        preds: dict[str, list[float]] = {}
        rejected = 0
        if fp.exists():
            for line in fp.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                tid = str(obj.get("task_id", ""))
                if tid not in batch_by_tid or tid in preds:
                    rejected += 1
                    continue
                if reg_commit is not None:
                    if obj.get("registration_commit") != reg_commit or obj.get("judge") != j or obj.get("batch_id") != batch_by_tid[tid]:
                        raise RuntimeError(f"Provenance mismatch in {fp} for {tid}")
                p_val = validate_simplex_k3(obj.get("p"))
                if p_val is None:
                    rejected += 1
                    continue
                preds[tid] = p_val
        n_valid = len(preds)
        valid_counts[j] = n_valid
        frac = n_valid / n_items
        if frac < USABILITY_MIN_FRAC:
            excluded_judges[j] = {"valid": n_valid, "rejected": rejected, "total": n_items, "frac": round(frac, 4)}
            continue
        mat = np.empty((n_items, 3), dtype=np.float64)
        for i, t in enumerate(tasks):
            mat[i] = preds.get(t["task_id"], [1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
        q_list.append(floor_renorm(mat))
        usable_judges.append(j)

    companies = {j.split("__")[0] for j in usable_judges}
    if len(usable_judges) < 4 or len(companies) < 2:
        raise RuntimeError(f"Usability gate failed: usable={usable_judges}, companies={companies}")

    Q = np.stack(q_list, axis=0)
    meta = {
        "usable_judges": usable_judges,
        "excluded_judges": excluded_judges,
        "valid_counts": valid_counts,
        "labels_sha256_verified": actual_labels_sha,
    }
    return tasks, usable_judges, Q, y, h, meta


def compute_judge_table(judges: list[str], Q: np.ndarray, y: np.ndarray, h: np.ndarray) -> tuple[list[dict], dict]:
    emp = np.mean(h, axis=0)
    base_rps = float(np.mean(rps_k3(np.broadcast_to(emp, h.shape), h)))
    unif_rps = float(np.mean(rps_k3(np.full_like(h, 1.0 / 3.0), h)))
    rows = []
    for ji, j in enumerate(judges):
        q = Q[ji]
        mu = q @ GRADES
        pred = np.argmax(q, axis=-1)
        r = float(np.mean(rps_k3(q, h)))
        rows.append(
            {
                "judge": j,
                "company": j.split("__")[0],
                "nrps": r,
                "skill_sp": 100.0 * (1.0 - r / base_rps),
                "ce_nats": float(np.mean(ce_k3(q, h))),
                "tvd_x100": 100.0 * float(np.mean(tvd_k3(q, h))),
                "spearman": spearman_vec(mu, y.astype(np.float64)),
                "pearson": pearson_vec(mu, y.astype(np.float64)),
                "acc_3way": float(np.mean(pred == y)),
                "kappa_linear": linear_cohen_kappa(pred, y, k=3),
                "mean_p_left": float(np.mean(q[:, 0])),
                "mean_p_tie": float(np.mean(q[:, 1])),
                "mean_p_right": float(np.mean(q[:, 2])),
            }
        )
    ref = {
        "n_items": int(len(y)),
        "emp_left": float(emp[0]),
        "emp_tie": float(emp[1]),
        "emp_right": float(emp[2]),
        "base_rate_rps": base_rps,
        "uniform_rps": unif_rps,
        "n_judges_above_base": sum(1 for r in rows if r["skill_sp"] > 0.0),
    }
    return rows, ref


def compute_joint_dominance(Q: np.ndarray, y: np.ndarray, h: np.ndarray, seed: int = 202612115, draws: int = 2000) -> float:
    J, N, _ = Q.shape
    rng = np.random.default_rng(seed)
    rps_mat = np.stack([rps_k3(Q[j], h) for j in range(J)], axis=0)
    mu_mat = np.einsum("jnk,k->jn", Q, GRADES)
    y_f = y.astype(np.float64)
    same = 0
    for _ in range(draws):
        idx = rng.integers(0, N, size=N)
        best_r = int(np.argmin(np.mean(rps_mat[:, idx], axis=1)))
        sp = [spearman_vec(mu_mat[j, idx], y_f[idx]) for j in range(J)]
        pe = [pearson_vec(mu_mat[j, idx], y_f[idx]) for j in range(J)]
        if best_r == int(np.argmax(sp)) == int(np.argmax(pe)):
            same += 1
    return float(same / draws)


def run_bootstrap_block(
    Q: np.ndarray,
    y: np.ndarray,
    h: np.ndarray,
    budgets: tuple[int, ...],
    reps: int,
    splits: int,
    seed: int,
    run_recal_cv: bool = True,
    recal_reps: int = REGISTERED_RECAL_REPS,
    recal_splits: int = REGISTERED_RECAL_SPLITS,
) -> dict:
    J, N, _ = Q.shape
    rng = np.random.default_rng(seed)

    rps_mat = np.stack([rps_k3(Q[j], h) for j in range(J)], axis=0)
    ce_mat = np.stack([ce_k3(Q[j], h) for j in range(J)], axis=0)
    tvd_mat = np.stack([tvd_k3(Q[j], h) for j in range(J)], axis=0)
    mu_mat = np.einsum("jnk,k->jn", Q, GRADES)
    pred_mat = np.argmax(Q, axis=-1)
    logQ = np.log(np.clip(Q, EPS_FLOOR, 1.0))
    y_f = y.astype(np.float64)

    out_budgets: dict[int, dict[str, np.ndarray]] = {}
    cap_counts = {n: 0 for n in budgets}
    min_val_uniq = 10**9
    for n in budgets:
        out_budgets[n] = {
            k: np.zeros(reps, dtype=np.float64)
            for k in (
                "sp_nrps", "pe_nrps", "sp_ce", "pe_ce", "sp_tvd", "pe_tvd",
                "valpos_sp_nrps", "valpos_pe_nrps", "valpos_fb",
            )
        }

    agree_res = {k: np.zeros(reps, dtype=np.float64) for k in ("acc_nrps", "kappa_nrps", "acc_ce", "kappa_ce")}
    down_keys = ("left_mae", "tie_mae", "right_mae", "acc_3way", "aurc")
    down_res = {f"{comp}_{dk}": np.zeros(reps, dtype=np.float64) for comp in ("sp", "pe") for dk in down_keys}
    pick_counts = {sel: np.zeros(J, dtype=np.int64) for sel in ("nrps", "spearman", "pearson", "acc", "kappa")}

    for r in range(reps):
        draw = rng.integers(0, N, size=N)
        uniq, counts = np.unique(draw, return_counts=True)
        u_len = len(uniq)
        half = u_len // 2

        acc_b = {n: {k: 0.0 for k in out_budgets[n]} for n in budgets}
        acc_ag = {k: 0.0 for k in agree_res}
        acc_dn = {k: 0.0 for k in down_res}

        for _ in range(splits):
            perm = rng.permutation(u_len)
            val_u = uniq[perm[:half]]
            tst_u = uniq[perm[half:]]
            tst_mult = counts[perm[half:]]
            tst_w_norm = tst_mult.astype(np.float64) / float(np.sum(tst_mult))
            min_val_uniq = min(min_val_uniq, len(val_u))

            emp_val = np.mean(h[val_u], axis=0)
            base_tst_rps = float(np.sum(tst_w_norm * rps_k3(np.broadcast_to(emp_val, (len(tst_u), 3)), h[tst_u])))
            scale = 100.0 / base_tst_rps

            tst_rps_j = rps_mat[:, tst_u] @ tst_w_norm
            tst_ce_j = ce_mat[:, tst_u] @ tst_w_norm
            tst_tvd_j = tvd_mat[:, tst_u] @ tst_w_norm

            emp_tst = h[tst_u].T @ tst_w_norm
            j_left_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 0], tst_w_norm) - emp_tst[0])
            j_tie_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 1], tst_w_norm) - emp_tst[1])
            j_right_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 2], tst_w_norm) - emp_tst[2])
            j_acc3 = (pred_mat[:, tst_u] == y[tst_u][None, :]) @ tst_w_norm
            j_aurc = np.array([expanded_aurc(Q[j, tst_u], y[tst_u], tst_mult) for j in range(J)], dtype=np.float64)

            val_perm = rng.permutation(val_u)
            for n in budgets:
                n_eff = min(n, len(val_perm))
                if n_eff < n:
                    cap_counts[n] += 1
                v_idx = val_perm[:n_eff]
                yv = y[v_idx]
                yvf = y_f[v_idx]

                v_rps = np.mean(rps_mat[:, v_idx], axis=1)
                v_sp = np.array([spearman_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
                v_pe = np.array([pearson_vec(mu_mat[j, v_idx], yvf) for j in range(J)])

                j_r = pick_max(-v_rps, rng)
                j_s = pick_max(v_sp, rng)
                j_p = pick_max(v_pe, rng)

                acc_b[n]["sp_nrps"] += scale * (tst_rps_j[j_s] - tst_rps_j[j_r])
                acc_b[n]["pe_nrps"] += scale * (tst_rps_j[j_p] - tst_rps_j[j_r])
                acc_b[n]["sp_ce"] += tst_ce_j[j_s] - tst_ce_j[j_r]
                acc_b[n]["pe_ce"] += tst_ce_j[j_p] - tst_ce_j[j_r]
                acc_b[n]["sp_tvd"] += 100.0 * (tst_tvd_j[j_s] - tst_tvd_j[j_r])
                acc_b[n]["pe_tvd"] += 100.0 * (tst_tvd_j[j_p] - tst_tvd_j[j_r])

                emp_v = np.mean(h[v_idx], axis=0)
                base_v_rps = float(np.mean(rps_k3(np.broadcast_to(emp_v, (n_eff, 3)), h[v_idx])))
                elig = np.where(v_rps < base_v_rps)[0]
                if len(elig) < 2:
                    elig = np.arange(J)
                    acc_b[n]["valpos_fb"] += 1.0
                jr_e = elig[pick_max(-v_rps[elig], rng)]
                js_e = elig[pick_max(v_sp[elig], rng)]
                jp_e = elig[pick_max(v_pe[elig], rng)]
                acc_b[n]["valpos_sp_nrps"] += scale * (tst_rps_j[js_e] - tst_rps_j[jr_e])
                acc_b[n]["valpos_pe_nrps"] += scale * (tst_rps_j[jp_e] - tst_rps_j[jr_e])

                if n == 100:
                    v_acc = np.mean(pred_mat[:, v_idx] == yv[None, :], axis=1)
                    v_kap = np.array([linear_cohen_kappa(pred_mat[j, v_idx], yv, k=3) for j in range(J)])
                    j_a = pick_max(v_acc, rng)
                    j_k = pick_max(v_kap, rng)

                    pick_counts["nrps"][j_r] += 1
                    pick_counts["spearman"][j_s] += 1
                    pick_counts["pearson"][j_p] += 1
                    pick_counts["acc"][j_a] += 1
                    pick_counts["kappa"][j_k] += 1

                    acc_ag["acc_nrps"] += scale * (tst_rps_j[j_a] - tst_rps_j[j_r])
                    acc_ag["kappa_nrps"] += scale * (tst_rps_j[j_k] - tst_rps_j[j_r])
                    acc_ag["acc_ce"] += tst_ce_j[j_a] - tst_ce_j[j_r]
                    acc_ag["kappa_ce"] += tst_ce_j[j_k] - tst_ce_j[j_r]

                    for comp, jc in (("sp", j_s), ("pe", j_p)):
                        acc_dn[f"{comp}_left_mae"] += 100.0 * (j_left_mae[jc] - j_left_mae[j_r])
                        acc_dn[f"{comp}_tie_mae"] += 100.0 * (j_tie_mae[jc] - j_tie_mae[j_r])
                        acc_dn[f"{comp}_right_mae"] += 100.0 * (j_right_mae[jc] - j_right_mae[j_r])
                        acc_dn[f"{comp}_acc_3way"] += 100.0 * (j_acc3[j_r] - j_acc3[jc])
                        acc_dn[f"{comp}_aurc"] += 100.0 * (j_aurc[jc] - j_aurc[j_r])

        for n in budgets:
            for k in out_budgets[n]:
                out_budgets[n][k][r] = acc_b[n][k] / splits
        for k in agree_res:
            agree_res[k][r] = acc_ag[k] / splits
        for k in down_res:
            down_res[k][r] = acc_dn[k] / splits

    primary_by_n = {}
    valpos_by_n = {}
    for n in budgets:
        sp_s = summarize_boot(out_budgets[n]["sp_nrps"])
        pe_s = summarize_boot(out_budgets[n]["pe_nrps"])
        ph = holm_adjust([sp_s["p_unadj"], pe_s["p_unadj"]])
        sp_s["p_holm"], pe_s["p_holm"] = ph[0], ph[1]

        sp_ce = summarize_boot(out_budgets[n]["sp_ce"])
        pe_ce = summarize_boot(out_budgets[n]["pe_ce"])
        ph_ce = holm_adjust([sp_ce["p_unadj"], pe_ce["p_unadj"]])
        sp_ce["p_holm"], pe_ce["p_holm"] = ph_ce[0], ph_ce[1]

        sp_tv = summarize_boot(out_budgets[n]["sp_tvd"])
        pe_tv = summarize_boot(out_budgets[n]["pe_tvd"])
        ph_tv = holm_adjust([sp_tv["p_unadj"], pe_tv["p_unadj"]])
        sp_tv["p_holm"], pe_tv["p_holm"] = ph_tv[0], ph_tv[1]

        primary_by_n[str(n)] = {
            "vs_spearman_nrps_sp": sp_s,
            "vs_pearson_nrps_sp": pe_s,
            "vs_spearman_ce_nats": sp_ce,
            "vs_pearson_ce_nats": pe_ce,
            "vs_spearman_tvd_x100": sp_tv,
            "vs_pearson_tvd_x100": pe_tv,
            "cap_frac": cap_counts[n] / (reps * splits),
        }

        vp_sp = summarize_boot(out_budgets[n]["valpos_sp_nrps"])
        vp_pe = summarize_boot(out_budgets[n]["valpos_pe_nrps"])
        ph_vp = holm_adjust([vp_sp["p_unadj"], vp_pe["p_unadj"]])
        vp_sp["p_holm"], vp_pe["p_holm"] = ph_vp[0], ph_vp[1]
        valpos_by_n[str(n)] = {
            "vs_spearman_nrps_sp": vp_sp,
            "vs_pearson_nrps_sp": vp_pe,
            "fallback_frac": float(np.mean(out_budgets[n]["valpos_fb"])),
        }

    ag_acc = summarize_boot(agree_res["acc_nrps"])
    ag_kap = summarize_boot(agree_res["kappa_nrps"])
    ph_ag = holm_adjust([ag_acc["p_unadj"], ag_kap["p_unadj"]])
    ag_acc["p_holm"], ag_kap["p_holm"] = ph_ag[0], ph_ag[1]
    agreement_n100 = {
        "vs_acc_3way_nrps_sp": ag_acc,
        "vs_kappa_linear_nrps_sp": ag_kap,
        "vs_acc_3way_ce_nats": summarize_boot(agree_res["acc_ce"]),
        "vs_kappa_linear_ce_nats": summarize_boot(agree_res["kappa_ce"]),
    }

    downstream_n100 = {}
    for dk in down_keys:
        s_sp = summarize_boot(down_res[f"sp_{dk}"])
        s_pe = summarize_boot(down_res[f"pe_{dk}"])
        ph_d = holm_adjust([s_sp["p_unadj"], s_pe["p_unadj"]])
        s_sp["p_holm"], s_pe["p_holm"] = ph_d[0], ph_d[1]
        downstream_n100[dk] = {"vs_spearman_pp": s_sp, "vs_pearson_pp": s_pe}

    # Shared precomputed splits across BOTH recalibration modes (1p tilt & 2p temp+tilt)
    recal_out = {}
    if run_recal_cv:
        rng_rc = np.random.default_rng(seed + 777)
        shared_splits = []
        for _ in range(recal_reps):
            draw = rng_rc.integers(0, N, size=N)
            uniq, counts = np.unique(draw, return_counts=True)
            half = len(uniq) // 2
            rep_s = []
            for _ in range(recal_splits):
                perm = rng_rc.permutation(len(uniq))
                val_u = uniq[perm[:half]]
                tst_u = uniq[perm[half:]]
                tst_w_norm = counts[perm[half:]].astype(np.float64) / float(np.sum(counts[perm[half:]]))
                v_idx = rng_rc.permutation(val_u)[: min(100, len(val_u))]
                rep_s.append((val_u, v_idx, tst_u, tst_w_norm))
            shared_splits.append(rep_s)

        for mode in ("1p", "2p"):
            rng_tie = np.random.default_rng(seed + 888)
            cv_sp = np.zeros(recal_reps, dtype=np.float64)
            cv_pe = np.zeros(recal_reps, dtype=np.float64)
            ins_sp = np.zeros(recal_reps, dtype=np.float64)
            ins_pe = np.zeros(recal_reps, dtype=np.float64)
            perf_diff = np.zeros(recal_reps, dtype=np.float64)

            for r, rep_s in enumerate(shared_splits):
                s_cv_sp = s_cv_pe = s_ins_sp = s_ins_pe = s_pd = 0.0
                for val_u, v_idx, tst_u, tst_w_norm in rep_s:
                    emp_val = np.mean(h[val_u], axis=0)
                    base_tst_rps = float(np.sum(tst_w_norm * rps_k3(np.broadcast_to(emp_val, (len(tst_u), 3)), h[tst_u])))
                    scale = 100.0 / base_tst_rps

                    yv = y[v_idx]
                    hv = h[v_idx]
                    yvf = y_f[v_idx]

                    v_sp = np.array([spearman_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
                    v_pe = np.array([pearson_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
                    v_cv = np.empty(J, dtype=np.float64)
                    v_ins = np.empty(J, dtype=np.float64)
                    tst_recal_rps = np.empty(J, dtype=np.float64)

                    for j in range(J):
                        v_cv[j] = cv_oof_recal_nrps(logQ[j, v_idx], yv, hv, mode=mode, n_folds=5)
                        if mode == "1p":
                            d = fit_tilt_1p(logQ[j, v_idx], yv)
                            q_v_rc = apply_tilt_1p(logQ[j, v_idx], d)
                            q_t_rc = apply_tilt_1p(logQ[j, tst_u], d)
                        else:
                            tau, d = fit_temp_tilt_2p(logQ[j, v_idx], yv)
                            q_v_rc = apply_temp_tilt_2p(logQ[j, v_idx], tau, d)
                            q_t_rc = apply_temp_tilt_2p(logQ[j, tst_u], tau, d)
                        v_ins[j] = float(np.mean(rps_k3(q_v_rc, hv)))
                        tst_recal_rps[j] = float(np.sum(tst_w_norm * rps_k3(q_t_rc, h[tst_u])))

                    j_cv = pick_max(-v_cv, rng_tie)
                    j_ins = pick_max(-v_ins, rng_tie)
                    j_s = pick_max(v_sp, rng_tie)
                    j_p = pick_max(v_pe, rng_tie)

                    s_cv_sp += scale * (tst_recal_rps[j_s] - tst_recal_rps[j_cv])
                    s_cv_pe += scale * (tst_recal_rps[j_p] - tst_recal_rps[j_cv])
                    s_ins_sp += scale * (tst_recal_rps[j_s] - tst_recal_rps[j_ins])
                    s_ins_pe += scale * (tst_recal_rps[j_p] - tst_recal_rps[j_ins])
                    s_pd += scale * (tst_recal_rps[j_ins] - tst_recal_rps[j_cv])

                cv_sp[r] = s_cv_sp / recal_splits
                cv_pe[r] = s_cv_pe / recal_splits
                ins_sp[r] = s_ins_sp / recal_splits
                ins_pe[r] = s_ins_pe / recal_splits
                perf_diff[r] = s_pd / recal_splits

            st_cv_sp, st_cv_pe = summarize_boot(cv_sp), summarize_boot(cv_pe)
            ph_cv = holm_adjust([st_cv_sp["p_unadj"], st_cv_pe["p_unadj"]])
            st_cv_sp["p_holm"], st_cv_pe["p_holm"] = ph_cv[0], ph_cv[1]

            st_in_sp, st_in_pe = summarize_boot(ins_sp), summarize_boot(ins_pe)
            ph_in = holm_adjust([st_in_sp["p_unadj"], st_in_pe["p_unadj"]])
            st_in_sp["p_holm"], st_in_pe["p_holm"] = ph_in[0], ph_in[1]

            recal_out[mode] = {
                "reps": recal_reps,
                "splits": recal_splits,
                "cv5_vs_spearman_nrps_sp": st_cv_sp,
                "cv5_vs_pearson_nrps_sp": st_cv_pe,
                "insample_vs_spearman_nrps_sp": st_in_sp,
                "insample_vs_pearson_nrps_sp": st_in_pe,
                "heldout_perf_diff_insample_minus_cv5_sp": summarize_boot(perf_diff),
            }

    total_picks = reps * splits
    pick_shares = {sel: [round(float(x / total_picks), 4) for x in cnts] for sel, cnts in pick_counts.items()}
    return {
        "primary_as_is": primary_by_n,
        "val_filtered_above_base": valpos_by_n,
        "secondary_agreement_n100": agreement_n100,
        "secondary_downstream_n100": downstream_n100,
        "secondary_recal_n100": recal_out,
        "pick_shares_n100": pick_shares,
        "min_val_uniq": int(min_val_uniq),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--labels-cache", default=str(LABELS_CACHE))
    ap.add_argument("--reps", type=int, default=REGISTERED_REPS)
    ap.add_argument("--splits", type=int, default=REGISTERED_SPLITS)
    ap.add_argument("--seed", type=int, default=REGISTERED_SEED)
    ap.add_argument("--exploratory-no-freeze", action="store_true")
    args = ap.parse_args()

    reg = None
    reg_commit = None
    fdir = FORECAST_DIR
    if not args.exploratory_no_freeze:
        reg = verify_freeze(EXP114_DIR)
        reg_commit = str(reg["registration_commit"])
        if (args.reps, args.splits, args.seed) != (REGISTERED_REPS, REGISTERED_SPLITS, REGISTERED_SEED):
            raise RuntimeError("Non-registered reps/splits/seed require --exploratory-no-freeze")
    else:
        fdir = EXP114_DIR / "forecasts_exploratory"

    tasks, judges, Q, y, h, meta = load_data(Path(args.labels_cache), reg_commit=reg_commit, forecast_dir=fdir)
    judge_rows, ref = compute_judge_table(judges, Q, y, h)
    dom = compute_joint_dominance(Q, y, h)

    main_res = run_bootstrap_block(
        Q, y, h, budgets=(25, 50, 100, 200), reps=args.reps, splits=args.splits, seed=args.seed, run_recal_cv=True
    )
    p100 = main_res["primary_as_is"]["100"]
    verdict = apply_verdict(p100["vs_spearman_nrps_sp"], p100["vs_pearson_nrps_sp"])

    keep_nb = np.array([t["raw_winner"] != "both_bad" for t in tasks], dtype=bool)
    nb_res = run_bootstrap_block(
        Q[:, keep_nb, :], y[keep_nb], h[keep_nb], budgets=(100,), reps=args.reps, splits=args.splits,
        seed=args.seed + 1000, run_recal_cv=False,
    )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    full = {
        "schema_version": "exp114-results-v1",
        "mode": "exploratory" if args.exploratory_no_freeze else "confirmatory",
        "registration_commit": reg_commit,
        "headline_verdict_n100": verdict,
        "all_judges_below_base_rate": ref["n_judges_above_base"] == 0,
        "joint_dominance_frac": dom,
        "reference": ref,
        "pool_meta": meta,
        "judges": judge_rows,
        "primary_as_is": main_res["primary_as_is"],
        "val_filtered_above_base": main_res["val_filtered_above_base"],
        "secondary_agreement_n100": main_res["secondary_agreement_n100"],
        "secondary_downstream_n100": main_res["secondary_downstream_n100"],
        "secondary_recal_n100": main_res["secondary_recal_n100"],
        "pick_shares_n100": {
            sel: {judges[i]: sh for i, sh in enumerate(arr)}
            for sel, arr in main_res["pick_shares_n100"].items()
        },
        "min_val_uniq": main_res["min_val_uniq"],
        "secondary_no_both_bad_n100": {
            "n_items": int(np.sum(keep_nb)),
            "primary_as_is": nb_res["primary_as_is"]["100"],
            "val_filtered_above_base": nb_res["val_filtered_above_base"]["100"],
        },
    }
    (RESULTS_DIR / "exp114_results.json").write_text(json.dumps(full, indent=2) + "\n", encoding="utf-8")

    with (RESULTS_DIR / "exp114_judge_table.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(judge_rows[0].keys()))
        w.writeheader()
        w.writerows(judge_rows)

    print(f"EXP 114 VERDICT (n=100): {verdict}")
    print(f"  Judges > base rate: {ref['n_judges_above_base']}/{len(judges)}, joint dominance: {100*dom:.2f}%")
    print(f"  vs Spearman: {p100['vs_spearman_nrps_sp']['mean']:+.2f} [{p100['vs_spearman_nrps_sp']['lo']:+.2f}, {p100['vs_spearman_nrps_sp']['hi']:+.2f}] sp (p_Holm={p100['vs_spearman_nrps_sp']['p_holm']:.4f})")
    print(f"  vs Pearson:  {p100['vs_pearson_nrps_sp']['mean']:+.2f} [{p100['vs_pearson_nrps_sp']['lo']:+.2f}, {p100['vs_pearson_nrps_sp']['hi']:+.2f}] sp (p_Holm={p100['vs_pearson_nrps_sp']['p_holm']:.4f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
