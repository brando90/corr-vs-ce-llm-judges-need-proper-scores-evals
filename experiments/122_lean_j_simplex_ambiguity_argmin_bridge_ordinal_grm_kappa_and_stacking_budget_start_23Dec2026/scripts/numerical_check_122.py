#!/usr/bin/env python3
"""Standalone numerical verification for Exp 122A Lean 4.36.0 theorems (Round 14 corrected):
- General J-judge ordinal nRPS Krogh-Vedelsby ambiguity & Jensen convexity (20,000 cases)
- Bayes self-expected ordinal uncertainty identity expectedRPS(q, q) = mean_c F_c(q)(1 - F_c(q))
- Exact rational J=3, K=3 witness with INDEPENDENT exact-fraction computation of r_bar, avg_r, ambiguity
- Finite probability-space empirical-risk argmin bridge: verifies selProb/pairTail validity from ERM,
  and checks the end-to-end regret bound ONLY on instances where the hpair hypothesis actually holds.
  NOTE: end_to_end_argmin_regret_bound ASSUMES hpair (pairTail <= exp(-2*N*Delta^2/w^2)).
  ERM (herm) alone does NOT prove hpair; this script reports the fraction of random instances
  where hpair holds vs. fails, and never claims ERM implies the pairwise-tail condition.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

EXP122_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = EXP122_DIR / "results/numerical_check_122_report.json"


def rps_exp(q: np.ndarray, p: np.ndarray) -> float:
    fq = np.cumsum(q)[:-1]
    fp = np.cumsum(p)[:-1]
    return float(np.mean(fq * fq - 2.0 * fq * fp + fp))


def cdf_dist_sq(q1: np.ndarray, q2: np.ndarray) -> float:
    f1 = np.cumsum(q1)[:-1]
    f2 = np.cumsum(q2)[:-1]
    return float(np.mean((f1 - f2) ** 2))


def self_uncertainty(q: np.ndarray) -> float:
    fq = np.cumsum(q)[:-1]
    return float(np.mean(fq * (1.0 - fq)))


# ---------------------------------------------------------------------------
# Exact-fraction helpers for the J=3, K=3 witness (independent computation)
# ---------------------------------------------------------------------------

def _cdf_frac(p: tuple[Fraction, ...], c: int) -> Fraction:
    """CDF at threshold c (0-indexed, c in {0,...,K-2}) for a K-category distribution."""
    return sum(p[k] for k in range(len(p)) if k <= c)


def _ind_cdf_frac(y: int, c: int) -> Fraction:
    return Fraction(1) if y <= c else Fraction(0)


def _rps_single_frac(q: tuple[Fraction, ...], y: int) -> Fraction:
    """rpsSingle(q, y) = (1/(K-1)) * sum_{c<K-1} (cdf(q,c) - indCdf(y,c))^2.

    Notation reconciliation: the Lean file uses Fin (K+1) categories / Fin K thresholds
    and divides by K (thresholds). Python uses K categories / K-1 thresholds.
    Here len(q) = K categories, so the divisor is len(q) - 1 = K-1 thresholds.
    """
    n_categories = len(q)
    n_thresholds = n_categories - 1
    total = Fraction(0)
    for c in range(n_thresholds):
        diff = _cdf_frac(q, c) - _ind_cdf_frac(y, c)
        total += diff * diff
    return total / n_thresholds


def _expected_rps_frac(q: tuple[Fraction, ...], p: tuple[Fraction, ...]) -> Fraction:
    """expectedRPS(q, p) = sum_y p(y) * rpsSingle(q, y)."""
    return sum(p[y] * _rps_single_frac(q, y) for y in range(len(p)))


def _cdf_dist_sq_frac(q1: tuple[Fraction, ...], q2: tuple[Fraction, ...]) -> Fraction:
    """cdfDistSq(q1, q2) = (1/(K-1)) * sum_{c<K-1} (cdf(q1,c) - cdf(q2,c))^2.

    Same notation reconciliation as _rps_single_frac: divisor is thresholds = categories - 1.
    """
    n_categories = len(q1)
    n_thresholds = n_categories - 1
    total = Fraction(0)
    for c in range(n_thresholds):
        diff = _cdf_frac(q1, c) - _cdf_frac(q2, c)
        total += diff * diff
    return total / n_thresholds


def _simplex_mix_frac(w: tuple[Fraction, ...], qs: list[tuple[Fraction, ...]]) -> tuple[Fraction, ...]:
    K = len(qs[0])
    return tuple(sum(w[j] * qs[j][k] for j in range(len(qs))) for k in range(K))


def main() -> int:
    rng = np.random.default_rng(202612201)
    max_amb_err = 0.0
    max_self_err = 0.0
    jensen_viol = 0
    n_cases = 20000

    for _ in range(n_cases):
        K = int(rng.integers(2, 8))
        J = int(rng.integers(2, 9))
        Q = rng.dirichlet(np.ones(K), size=J)
        p = rng.dirichlet(np.ones(K))
        w = rng.dirichlet(np.ones(J))
        qbar = w @ Q

        lhs = rps_exp(qbar, p)
        avg_r = float(sum(w[j] * rps_exp(Q[j], p) for j in range(J)))
        amb = float(sum(w[j] * cdf_dist_sq(Q[j], qbar) for j in range(J)))
        max_amb_err = max(max_amb_err, abs(lhs - (avg_r - amb)))
        if lhs > avg_r + 1e-12:
            jensen_viol += 1

        max_self_err = max(max_self_err, abs(rps_exp(qbar, qbar) - self_uncertainty(qbar)))

    # ------------------------------------------------------------------
    # Exact rational J=3, K=3 witness — INDEPENDENT exact-fraction computation.
    # q1=(1,0,0), q2=(0,1,0), q3=(0,0,1), w=(1/3,1/3,1/3), p=(1/3,1/3,1/3)
    # Each of r_bar, avg_r, ambiguity is computed independently from its
    # definition; the Krogh-Vedelsby identity r_bar = avg_r - ambiguity is
    # then verified as a nontrivial equality of independently-derived values.
    # ------------------------------------------------------------------
    third = Fraction(1, 3)
    q1 = (Fraction(1), Fraction(0), Fraction(0))
    q2 = (Fraction(0), Fraction(1), Fraction(0))
    q3 = (Fraction(0), Fraction(0), Fraction(1))
    qs = [q1, q2, q3]
    w_exact = (third, third, third)
    p_exact = (third, third, third)
    qbar_exact = _simplex_mix_frac(w_exact, qs)  # = (1/3, 1/3, 1/3) = p

    # (a) r_bar = expectedRPS(qbar, p) computed directly from the definition
    r_bar_exact = _expected_rps_frac(qbar_exact, p_exact)

    # (b) avg_r = sum_j w_j * expectedRPS(q_j, p) computed directly
    avg_r_exact = sum(w_exact[j] * _expected_rps_frac(qs[j], p_exact) for j in range(3))

    # (c) ambiguity = sum_j w_j * cdfDistSq(q_j, qbar) computed directly
    amb_exact = sum(w_exact[j] * _cdf_dist_sq_frac(qs[j], qbar_exact) for j in range(3))

    # Verify the Krogh-Vedelsby identity as an equality of independent values
    kv_identity_holds = (r_bar_exact == avg_r_exact - amb_exact)
    # Verify the expected exact values
    expected_values_match = (
        r_bar_exact == Fraction(2, 9)
        and avg_r_exact == Fraction(4, 9)
        and amb_exact == Fraction(2, 9)
    )
    # Jensen: expectedRPS(qbar, p) <= avg_r
    jensen_exact_holds = (r_bar_exact <= avg_r_exact)
    exact_match = kv_identity_holds and expected_values_match and jensen_exact_holds

    # ------------------------------------------------------------------
    # Finite probability-space empirical-risk argmin bridge check.
    #
    # IMPORTANT SCOPE NOTE: the Lean theorem end_to_end_argmin_regret_bound
    # takes hpair : (forall j, pairTail mu Rhat j <= exp(-2*N*(Delta j)^2/w^2))
    # as an explicit HYPOTHESIS. The ERM condition herm alone does NOT imply
    # hpair. This check therefore:
    #   (1) verifies argmin_suboptimal_probs_valid (selProb >= 0, sum <= 1,
    #       selProb <= pairTail) directly from ERM — this part ERM does prove;
    #   (2) measures how often hpair actually holds for random (mu, Rhat, Delta,
    #       N, w) instances, and verifies the end-to-end regret bound ONLY on
    #       the subset where hpair is satisfied. Instances where hpair fails
    #       are counted and reported, not silently discarded.
    # ------------------------------------------------------------------
    n_argmin = 5000
    argmin_erm_viol = 0       # violations of argmin_suboptimal_probs_valid (ERM-provable)
    hpair_holds_count = 0     # instances where the hpair hypothesis is satisfied
    hpair_fails_count = 0     # instances where hpair is NOT satisfied (bound does not apply)
    regret_bound_viol = 0     # regret bound violations ON the hpair-satisfying subset

    for _ in range(n_argmin):
        m = int(rng.integers(1, 10))
        omega = int(rng.integers(4, 25))
        mu = rng.dirichlet(np.ones(omega))
        Rhat = rng.normal(size=(m + 1, omega))
        jhat = np.argmin(Rhat, axis=0)

        # (1) ERM-provable structural facts: selProb >= 0, sum selProb <= 1, selProb <= pairTail
        sel_p = np.array([float(np.sum(mu[jhat == (j + 1)])) for j in range(m)])
        pair_t = np.array([float(np.sum(mu[Rhat[j + 1] <= Rhat[0]])) for j in range(m)])
        if np.any(sel_p < -1e-12) or float(np.sum(sel_p)) > 1.0 + 1e-12 or np.any(sel_p > pair_t + 1e-12):
            argmin_erm_viol += 1

        # (2) Check whether hpair actually holds for random Delta, N, w
        N = float(rng.choice([10, 50, 100, 500]))
        w_scale = float(rng.choice([0.5, 1.0, 2.0]))
        delta = rng.uniform(0.0, 0.5, size=m)
        hpair_threshold = np.exp(-2.0 * N * (delta ** 2) / (w_scale ** 2))
        hpair_ok = bool(np.all(pair_t <= hpair_threshold + 1e-12))

        if hpair_ok:
            hpair_holds_count += 1
            # (3) On the hpair-satisfying subset, verify the end-to-end regret bound
            # using the ACTUAL selProb (not an artificially clipped pw).
            reg = float(np.sum(delta * sel_p))
            bound = w_scale * (math.sqrt(math.log(m)) + 1.0 / math.sqrt(2.0 * math.e)) / math.sqrt(N)
            if reg > bound + 1e-12:
                regret_bound_viol += 1
        else:
            hpair_fails_count += 1

    report = {
        "outcome": "passed" if (
            max_amb_err < 1e-12
            and max_self_err < 1e-12
            and jensen_viol == 0
            and exact_match
            and argmin_erm_viol == 0
            and regret_bound_viol == 0
        ) else "failed",
        "round": "Round 14 correction 2026-12-23",
        "j_simplex_cases": n_cases,
        "max_ambiguity_abs_err": max_amb_err,
        "max_self_uncertainty_abs_err": max_self_err,
        "jensen_violations": jensen_viol,
        "exact_fraction_j3_k3": {
            "description": "Independent exact-fraction computation; r_bar, avg_r, ambiguity each derived from their definitions, then Krogh-Vedelsby identity verified as equality of independent values.",
            "r_bar": str(r_bar_exact),
            "avg_r": str(avg_r_exact),
            "ambiguity": str(amb_exact),
            "krogh_vedelsby_identity_holds": kv_identity_holds,
            "expected_values_match": expected_values_match,
            "jensen_exact_holds": jensen_exact_holds,
            "exact_match": exact_match,
        },
        "argmin_bridge_checks": n_argmin,
        "argmin_erm_violations": argmin_erm_viol,
        "argmin_hpair_holds": hpair_holds_count,
        "argmin_hpair_fails": hpair_fails_count,
        "argmin_regret_bound_violations_on_hpair_subset": regret_bound_viol,
        "scope_note": "end_to_end_argmin_regret_bound assumes hpair as a hypothesis. ERM (herm) alone does NOT prove hpair. This script reports the hpair hold/fail split and verifies the regret bound only on the hpair-satisfying subset. The prior Round 13 version of this script artificially clipped pw_raw = min(sel_p, exp(...)) which made the regret check tautological; that construction has been removed.",
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["outcome"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
