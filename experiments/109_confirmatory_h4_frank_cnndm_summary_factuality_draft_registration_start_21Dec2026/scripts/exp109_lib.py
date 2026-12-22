#!/usr/bin/env python3
"""Exp 109 pure helper functions (no model calls, no network): split, metrics, dominance gate, Holm, 4-test verdict.

Follows DRAFT_REGISTRATION_109.md / PROTOCOL.md (Exp 109, 12-21-2026):
- One confirmatory set: `frank_cnndm` (247 unseen CNN/DM articles x 5 systems = 1,235 summaries,
  after excluding 3 SummEval-overlapping CNN/DM articles).
- Primary Holm family of FOUR: {Spearman, Pearson} x {as-is, recalibrated} at alpha = 0.05.
- Metric order everywhere: RPS (ranked probability score), CE (cross-entropy), TVD (total variation distance);
  then Spearman, Pearson.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

PILOT_TAG = "exp109-pilot"
PILOT_FRACTION = 0.2
GATE_SEED = 20261490
GATE_DRAWS = 2000
GATE_THRESHOLD = 0.90
MARGIN_POINTS = 1.0
EPS_FLOOR = 1e-6
SETS = ("frank_cnndm",)
PRIMARY_SET = "frank_cnndm"
DOMINATED_LABEL = "REFUTED-but-dominated"
AS_IS_ONLY_LABEL = "as-is-only"


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def pilot_split(set_name: str, group_ids, fraction: float = PILOT_FRACTION):
    """Unique source groups (articles) sorted by ascending SHA-256 of 'exp109-pilot|set|group_id'; first floor(fraction*G) are pilot."""
    groups = sorted({str(g) for g in group_ids})
    ordered = sorted(groups, key=lambda g: (sha256_hex(f"{PILOT_TAG}|{set_name}|{g}"), g))
    k = int(np.floor(fraction * len(ordered)))
    return set(ordered[:k]), set(ordered[k:])


def floor_probs(p):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR


def rps(q, h):
    """Expected single-rating normalized RPS: mean over K-1 cut points of F^2 - 2 F G + G, in [0, 1]."""
    q, h = np.asarray(q, float), np.asarray(h, float)
    f, g = np.cumsum(q, -1)[..., :-1], np.cumsum(h, -1)[..., :-1]
    return (f * f - 2.0 * f * g + g).mean(-1)


def ce(q, h):
    return -(np.asarray(h, float) * np.log(np.asarray(q, float))).sum(-1)


def tvd(q, h):
    return 0.5 * np.abs(np.asarray(q, float) - np.asarray(h, float)).sum(-1)


def rank_corr(x, y, pearson: bool = False) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    if not pearson:
        x, y = rankdata(x), rankdata(y)
    return float(np.corrcoef(x, y)[0, 1])


def pick_max(values, rng):
    v = np.asarray(values, float)
    m = np.max(v)
    if not np.isfinite(m):
        return int(rng.integers(len(v))), True
    c = np.where(v >= m - 1e-12)[0]
    return int(rng.choice(c)), False


def check_forecasts(P, C, groups=None, tol: float = 1e-6):
    if P.ndim != 3 or C.ndim != 2 or P.shape[0] != C.shape[0] or P.shape[2] != C.shape[1]:
        raise ValueError(f"shape mismatch: forecasts {P.shape}, counts {C.shape}")
    if groups is not None and len(groups) != P.shape[0]:
        raise ValueError("groups length differs from task count")
    if not np.isfinite(P).all():
        raise ValueError("non-finite forecast probabilities")
    if (P < 0).any() or not np.allclose(P.sum(-1), 1.0, atol=tol):
        raise ValueError("forecasts are not normalized probability vectors")
    if not np.isfinite(C).all() or (C < 0).any() or (C.sum(1) <= 0).any():
        raise ValueError("invalid human vote counts")


def dominance_gate(P, C, groups, draws: int = GATE_DRAWS, seed: int = GATE_SEED, threshold: float = GATE_THRESHOLD):
    P, C = np.asarray(P, float), np.asarray(C, float)
    check_forecasts(P, C, groups)
    N, J, K = P.shape
    H = C / C.sum(1, keepdims=True)
    v = np.arange(K, dtype=float)
    hm, xm = H @ v, P @ v
    risk = np.stack([rps(P[:, j], H) for j in range(J)], 1)
    ug = np.unique(np.asarray(groups))
    gi = {g: np.where(np.asarray(groups) == g)[0] for g in ug}
    rng = np.random.default_rng(seed)
    joint = np.zeros(J)
    best = {"rps": np.zeros(J), "spearman": np.zeros(J), "pearson": np.zeros(J)}
    undefined_draws = 0
    for _ in range(draws):
        pick = ug[rng.integers(0, len(ug), len(ug))]
        idx = np.concatenate([gi[g] for g in pick])
        r = risk[idx].mean(0)
        sp = np.array([rank_corr(xm[idx, j], hm[idx]) for j in range(J)])
        pe = np.array([rank_corr(xm[idx, j], hm[idx], True) for j in range(J)])
        if not np.isfinite(sp).any() and not np.isfinite(pe).any():
            undefined_draws += 1
            continue
        b_r, _ = pick_max(-r, rng)
        b_s, _ = pick_max(sp, rng)
        b_p, _ = pick_max(pe, rng)
        best["rps"][b_r] += 1
        best["spearman"][b_s] += 1
        best["pearson"][b_p] += 1
        if b_r == b_s == b_p:
            joint[b_r] += 1
    if undefined_draws == draws:
        return dict(status="readiness_failure", reason="every correlation undefined in every draw")
    share = joint / draws
    top = int(np.argmax(share))
    return dict(
        status="DOMINATED" if share[top] >= threshold else "NON-DOMINANT",
        top_judge_index=top,
        top_joint_share=float(share[top]),
        joint_share=share.tolist(),
        best_share={k: (x / draws).tolist() for k, x in best.items()},
        undefined_draws=undefined_draws,
        draws=draws,
        threshold=threshold,
    )


def holm(p):
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for k, j in enumerate(order):
        run = max(run, min(1.0, (m - k) * p[j]))
        adj[j] = run
    return adj


def two_sided_p(p_up: float, p_dn: float) -> float:
    return min(1.0, 2.0 * min(p_up, p_dn))


def bootstrap_p(diffs):
    d = np.asarray(diffs, float)
    p_up = float(((d <= 0).sum() + 1) / (len(d) + 1))
    p_dn = float(((d >= 0).sum() + 1) / (len(d) + 1))
    return p_up, p_dn


def verdict(cells: dict, alpha: float = 0.05, margin: float = MARGIN_POINTS, readiness_ok: bool = True, pilot_ok: bool = True):
    """4-test primary Holm family ({Spearman, Pearson} x {as-is, recalibrated}) per DRAFT_REGISTRATION_109.md §5.

    Keys expected (4):
      (PRIMARY_SET, 'as_is|spearman'), (PRIMARY_SET, 'as_is|pearson'),
      (PRIMARY_SET, 'recal|spearman'), (PRIMARY_SET, 'recal|pearson').
    REFUTED (applied first): any of the 4 negative and Holm-significant, OR any of the 4 upper 95% bounds < margin.
    CONFIRMED: all 4 positive and Holm < alpha.
    INCONCLUSIVE: anything else (returns descriptive label 'as-is-only' if both as-is tests pass Holm < alpha).
    """
    if not readiness_ok or not pilot_ok:
        return "INCONCLUSIVE", None
    keys = sorted(cells)
    if len(keys) != 4:
        return "INCONCLUSIVE", None
    adj = dict(zip(keys, holm([cells[k]["p"] for k in keys])))
    sig = {k: adj[k] < alpha for k in keys}
    positive_sig = [k for k in keys if sig[k] and cells[k]["mean"] > 0]
    negative_sig = [k for k in keys if sig[k] and cells[k]["mean"] < 0]
    absent = any(cells[k]["hi"] < margin for k in keys)
    if negative_sig or absent:
        return "REFUTED", None
    if len(positive_sig) == 4:
        return "CONFIRMED", None
    as_is_keys = [k for k in keys if k[1].startswith("as_is|")]
    if len(as_is_keys) == 2 and all(sig[k] and cells[k]["mean"] > 0 for k in as_is_keys):
        return "INCONCLUSIVE", AS_IS_ONLY_LABEL
    return "INCONCLUSIVE", None


def final_verdict(raw_verdict: str, desc_label: str | None, full_gate_status: str):
    if raw_verdict == "REFUTED" and full_gate_status == "DOMINATED":
        return "INCONCLUSIVE", DOMINATED_LABEL
    return raw_verdict, desc_label


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


REQUIRED_FROZEN_FILES = (
    "PROTOCOL.md",
    "DRAFT_REGISTRATION_109.md",
    "manifest/task_manifest.jsonl.gz",
    "manifest/manifest_summary.json",
    "manifest/FRANK_LICENSE_MIT.txt",
    "pilot/model_pins.json",
    "pilot/token_stats.json",
    "pilot/launch109.sh",
    "scripts/exp109_lib.py",
    "scripts/exp109_pilot_lib.py",
    "scripts/exp109_hf_judge.py",
    "scripts/build_manifest109.py",
    "scripts/preflight_tokens109.py",
    "scripts/run_exp109.py",
)


def verify_freeze(exp_dir: Path, expected_commit: str | None = None, reg_path: Path | None = None, required_files=REQUIRED_FROZEN_FILES) -> dict:
    """Verify REGISTRATION.json exists, has a 40-hex commit, contains all required files, and all hashes match."""
    exp_dir = Path(exp_dir)
    rp = Path(reg_path) if reg_path else (exp_dir / "REGISTRATION.json")
    if not rp.exists():
        raise ValueError(f"REGISTRATION.json missing at {rp}; cannot run confirmatory stage before freeze")
    reg = json.loads(rp.read_text(encoding="utf-8"))
    rc = str(reg.get("registration_commit", ""))
    if len(rc) != 40 or any(c not in "0123456789abcdef" for c in rc.lower()):
        raise ValueError(f"REGISTRATION.json has non-frozen registration_commit={rc!r}")
    if expected_commit and rc != expected_commit:
        raise ValueError(f"REGISTRATION.json commit {rc} != expected {expected_commit}")
    files_sha = reg.get("files_sha256")
    if not isinstance(files_sha, dict) or not files_sha:
        raise ValueError("REGISTRATION.json missing files_sha256 map")
    missing_req = sorted(set(required_files) - set(files_sha.keys()))
    if missing_req:
        raise ValueError(f"REGISTRATION.json missing required frozen files: {missing_req}")
    mismatches = []
    for rel, want in files_sha.items():
        p = exp_dir / rel
        if not p.exists():
            mismatches.append(f"MISSING {rel}")
        else:
            got = sha256_file(p)
            if got != want:
                mismatches.append(f"MISMATCH {rel}: got={got[:12]} want={str(want)[:12]}")
    if mismatches:
        raise ValueError("REGISTRATION.json hash verification failed: " + "; ".join(mismatches))
    return reg
