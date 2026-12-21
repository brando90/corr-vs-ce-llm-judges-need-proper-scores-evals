#!/usr/bin/env python3
"""Exp 100 pure helper functions (no model calls, no network): split, metrics, dominance gate, Holm, verdict.

Frozen settings follow PROTOCOL.md (Exp 100, 12-19-2026) and REGISTRATION.json. One set (XSumFaith); PRIMARY_SET is the one confirmatory set.
Metric order everywhere: RPS (ranked probability score), CE (cross-entropy), TVD (total variation distance); then Spearman, Pearson.
"""
from __future__ import annotations
import hashlib
import numpy as np
from scipy.stats import rankdata

PILOT_TAG = "exp100-pilot"
PILOT_FRACTION = 0.2
GATE_SEED = 20261410
GATE_DRAWS = 2000
GATE_THRESHOLD = 0.90
MARGIN_POINTS = 1.0
EPS_FLOOR = 1e-6
SETS = ("xsumfaith",)                          # one dataset, one set: XSumFaith summary factuality, groups = source articles
PRIMARY_SET = "xsumfaith"                      # the ONE confirmatory set (PROTOCOL section 4)


def sha256_hex(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- split
def pilot_split(set_name, group_ids, fraction=PILOT_FRACTION):
    """Unique source groups (articles) sorted by ascending SHA-256 of 'exp100-pilot|set|group_id'; first floor(fraction*G) are the pilot."""
    groups = sorted({str(g) for g in group_ids})
    ordered = sorted(groups, key=lambda g: (sha256_hex(f"{PILOT_TAG}|{set_name}|{g}"), g))
    k = int(np.floor(fraction * len(ordered)))
    return set(ordered[:k]), set(ordered[k:])


# ---------------------------------------------------------------- metrics (judge forecast q, human histogram h; both length K)
def floor_probs(p):
    p = np.asarray(p, float)
    k = p.shape[-1]
    return (1 - k * EPS_FLOOR) * p + EPS_FLOOR


def rps(q, h):
    """Expected single-rating normalized RPS: mean over the K-1 cut points of F^2 - 2 F G + G (linear in h), in [0,1]."""
    q, h = np.asarray(q, float), np.asarray(h, float)
    f, g = np.cumsum(q, -1)[..., :-1], np.cumsum(h, -1)[..., :-1]
    return (f * f - 2 * f * g + g).mean(-1)


def ce(q, h):
    """Expected negative log probability (nats) of one human rating drawn from h."""
    return -(np.asarray(h, float) * np.log(np.asarray(q, float))).sum(-1)


def tvd(q, h):
    return 0.5 * np.abs(np.asarray(q, float) - np.asarray(h, float)).sum(-1)


def rank_corr(x, y, pearson=False):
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


def check_forecasts(P, C, groups=None, tol=1e-6):
    """Input gate (PROTOCOL section 3): finite, normalized, correct label support; counts positive. Raises ValueError."""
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


# ---------------------------------------------------------------- pilot dominance gate (PROTOCOL section 4)
def dominance_gate(P, C, groups, draws=GATE_DRAWS, seed=GATE_SEED, threshold=GATE_THRESHOLD):
    """P: (N, J, K) judge forecasts (already floored); C: (N, K) human vote counts; groups: length-N group labels.

    Each draw resamples source groups with replacement (all tasks of a group together, multiplicities kept), computes every
    judge's RPS (lower better), Spearman and Pearson of expected label vs empirical human mean (higher better, undefined = -inf),
    and picks the best judge per metric with uniformly random tie-breaking within 1e-12. DOMINATED if one judge is best on all
    three in at least `threshold` of the draws. If every correlation is undefined in every draw: readiness failure.
    """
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
        best["rps"][b_r] += 1; best["spearman"][b_s] += 1; best["pearson"][b_p] += 1
        if b_r == b_s == b_p:
            joint[b_r] += 1
    if undefined_draws == draws:
        return dict(status="readiness_failure", reason="every correlation undefined in every draw")
    share = joint / draws
    top = int(np.argmax(share))
    return dict(status="DOMINATED" if share[top] >= threshold else "NON-DOMINANT", top_judge_index=top, top_joint_share=float(share[top]),
                joint_share=share.tolist(), best_share={k: (x / draws).tolist() for k, x in best.items()}, undefined_draws=undefined_draws,
                draws=draws, threshold=threshold)


# ---------------------------------------------------------------- multiplicity and verdict (PROTOCOL section 6)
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


def two_sided_p(p_up, p_dn):
    return min(1.0, 2 * min(p_up, p_dn))


def bootstrap_p(diffs):
    """Exp 94 sign-tail bootstrap p-values with the +1 floor: (count+1)/(B+1)."""
    d = np.asarray(diffs, float)
    p_up = float(((d <= 0).sum() + 1) / (len(d) + 1))
    p_dn = float(((d >= 0).sum() + 1) / (len(d) + 1))
    return p_up, p_dn


def verdict(cells, alpha=0.05, margin=MARGIN_POINTS, readiness_ok=True, pilot_ok=True):
    """cells: {(set, comparator): dict(mean=points, lo=points, hi=points, p=two-sided p)}: ONE confirmatory set ('xsumfaith') x 2 comparators (Spearman, Pearson).

    Positive mean favors RPS selection. One Holm family of two. REFUTED applies before CONFIRMED.
    This is the decision rule BEFORE the dominated-analysis rule; the headline is final_verdict(...) (PROTOCOL section 6.4, rule S3).
    REFUTED fires if EITHER comparator's upper 95% bound is below the margin (even if the other comparator is significantly positive);
    CONFIRMED needs BOTH comparators positive and Holm-significant. This asymmetry is intended (PROTOCOL section 6.4).
    """
    if not readiness_ok or not pilot_ok:
        return "INCONCLUSIVE"
    keys = sorted(cells)
    if len(keys) != 2:
        return "INCONCLUSIVE"
    adj = dict(zip(keys, holm([cells[k]["p"] for k in keys])))
    sig = {k: adj[k] < alpha for k in keys}
    positive_sig = [k for k in keys if sig[k] and cells[k]["mean"] > 0]
    negative_sig = [k for k in keys if sig[k] and cells[k]["mean"] < 0]
    absent = any(cells[k]["hi"] < margin for k in keys)
    if negative_sig or absent:
        return "REFUTED"
    if len(positive_sig) == 2:
        return "CONFIRMED"
    return "INCONCLUSIVE"


DOMINATED_LABEL = "REFUTED-but-dominated"


def final_verdict(raw_verdict, full_gate_status):
    """Registered dominated-analysis rule (PROTOCOL section 6.4, fixed in advance). If the decision rule gives REFUTED but the descriptive dominance gate on the
    full analysis split says DOMINATED (one judge best on RPS, Spearman and Pearson in at least 90% of draws, so every selector picks it and the selector
    difference is about 0 by construction), the headline is INCONCLUSIVE and the label 'REFUTED-but-dominated' is recorded descriptively.
    Every other case keeps the verdict of verdict(). Returns (headline, descriptive_label or None)."""
    if raw_verdict == "REFUTED" and full_gate_status == "DOMINATED":
        return "INCONCLUSIVE", DOMINATED_LABEL
    return raw_verdict, None
