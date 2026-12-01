"""Deterministic unit and integration tests for Experiment 84 (Entropy Pearson correlation impropriety)."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = EXP_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import run_exp84  # noqa: E402


def frac_cov_num(x: list[Fraction], y: list[Fraction]) -> Fraction:
    m = len(x)
    return Fraction(m) * sum((xi * yi for xi, yi in zip(x, y)), Fraction(0)) - sum(x, Fraction(0)) * sum(y, Fraction(0))


def frac_var_num(x: list[Fraction]) -> Fraction:
    return frac_cov_num(x, x)


def frac_bin_multibrier(p: Fraction, q: Fraction) -> Fraction:
    return p * Fraction(2) * (Fraction(1) - q) ** 2 + (Fraction(1) - p) * Fraction(2) * q ** 2


def frac_brier3(p: list[Fraction], q: list[Fraction]) -> Fraction:
    total = Fraction(0)
    for y in range(3):
        sq = sum(((q[k] - (Fraction(1) if k == y else Fraction(0))) ** 2 for k in range(3)), Fraction(0))
        total += p[y] * sq
    return total


def test_exact_rational_identities_and_witnesses_50_tables() -> None:
    """Verify binary flip, 3-class cyclic shift, positive affine invariance, and witnesses over exact Fractions."""
    rng = np.random.default_rng(20261201)
    for _ in range(50):
        m = int(rng.integers(3, 8))
        # Random distinct binary probabilities (not 1/2)
        nums = rng.choice(np.arange(1, 20), size=m, replace=False)
        p_bin = [Fraction(int(k), 25) for k in nums]
        u_p = [Fraction(2) * pi * (Fraction(1) - pi) for pi in p_bin]
        u_q = [Fraction(2) * (Fraction(1) - pi) * pi for pi in p_bin]
        assert u_p == u_q
        vp = frac_var_num(u_p)
        vq = frac_var_num(u_q)
        cpq = frac_cov_num(u_p, u_q)
        if vp > 0:
            assert cpq > 0
            assert cpq * cpq == vp * vq
            # Positive affine check
            a, b = Fraction(3, 5), Fraction(7, 11)
            u_aff = [a * val + b for val in u_p]
            ca = frac_cov_num(u_p, u_aff)
            va = frac_var_num(u_aff)
            assert ca > 0
            assert ca * ca == vp * va

        for pi in p_bin:
            excess = frac_bin_multibrier(pi, Fraction(1) - pi) - frac_bin_multibrier(pi, pi)
            assert excess == Fraction(2) * (Fraction(2) * pi - Fraction(1)) ** 2

        # Random 3-class simplex items
        triples = []
        for _ in range(m):
            a_i = int(rng.integers(1, 15))
            b_i = int(rng.integers(1, 15))
            c_i = int(rng.integers(1, 15))
            tot = a_i + b_i + c_i
            triples.append([Fraction(a_i, tot), Fraction(b_i, tot), Fraction(c_i, tot)])
        g_p = [Fraction(1) - sum((x * x for x in p), Fraction(0)) for p in triples]
        cyc = [[p[1], p[2], p[0]] for p in triples]
        g_c = [Fraction(1) - sum((x * x for x in q), Fraction(0)) for q in cyc]
        assert g_p == g_c
        for p, q in zip(triples, cyc):
            ex3 = frac_brier3(p, q) - frac_brier3(p, p)
            assert ex3 == (p[1] - p[0]) ** 2 + (p[2] - p[1]) ** 2 + (p[0] - p[2]) ** 2

    # Concrete Witness 1
    p1 = [Fraction(9, 10), Fraction(3, 5)]
    q1 = [Fraction(1) - pi for pi in p1]
    assert sum((frac_bin_multibrier(pi, pi) for pi in p1), Fraction(0)) / Fraction(2) == Fraction(33, 100)
    assert sum((frac_bin_multibrier(pi, qi) for pi, qi in zip(p1, q1)), Fraction(0)) / Fraction(2) == Fraction(101, 100)
    assert (
        sum((frac_bin_multibrier(pi, qi) - frac_bin_multibrier(pi, pi) for pi, qi in zip(p1, q1)), Fraction(0))
        / Fraction(2)
        == Fraction(17, 25)
    )

    # Concrete Witness 2
    p3 = [
        [Fraction(4, 5), Fraction(1, 10), Fraction(1, 10)],
        [Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)],
    ]
    q3 = [[p[1], p[2], p[0]] for p in p3]
    mean_ex3 = sum((frac_brier3(p, q) - frac_brier3(p, p) for p, q in zip(p3, q3)), Fraction(0)) / Fraction(2)
    assert mean_ex3 == Fraction(43, 75)


def test_shannon_entropy_permutation_invariance_and_claimed_false_failures() -> None:
    """Confirm natural-log Shannon entropy is invariant under label permutations, falsifying propriety."""
    rng = np.random.default_rng(20261201)
    for k in (2, 3, 5):
        probs = rng.dirichlet(np.ones(k), size=100)
        ref_h = run_exp84.shannon_entropy(probs)
        perm = rng.permutation(k)
        if np.array_equal(perm, np.arange(k)):
            perm = np.roll(np.arange(k), 1)
        perm_probs = probs[:, perm]
        perm_h = run_exp84.shannon_entropy(perm_probs)
        assert np.allclose(ref_h, perm_h, atol=1e-14, rtol=0.0)
        # Claimed-false check: r_ent == 1 while expected Brier is strictly higher
        r_ent = np.corrcoef(ref_h, perm_h)[0, 1]
        assert abs(r_ent - 1.0) < 1e-12
        brier_true = float(np.mean(np.sum(probs ** 2, axis=1) + 1.0 - 2.0 * np.sum(probs * probs, axis=1)))
        brier_perm = float(np.mean(np.sum(perm_probs ** 2, axis=1) + 1.0 - 2.0 * np.sum(perm_probs * probs, axis=1)))
        assert brier_perm > brier_true


def test_real_chaosnli_snli_reconstruction_and_invariance() -> None:
    """Verify bundle integrity, exact Cyclic-Shift r_ent tie, and Brier/CE/Acc reconstruction."""
    payload = json.loads((EXP_DIR / "results" / "exp84_results.json").read_text(encoding="utf-8"))
    d, sha = run_exp84.load_chaosnli_snli()
    assert sha == payload["dataset"]["bundle_sha256"]
    counts = np.asarray(d["counts"], dtype=np.int64)
    assert counts.shape == (600, 3)
    assert len(set(str(g) for g in d["groups"])) == 554

    rng = np.random.default_rng(run_exp84.SEED)
    y_single = np.empty(600, dtype=np.int64)
    p_A = np.empty((600, 3), dtype=np.float64)
    p_B = np.empty((600, 3), dtype=np.float64)
    for i in range(600):
        votes = np.repeat(np.arange(3, dtype=np.int64), counts[i])
        perm = rng.permutation(votes)
        y_single[i] = int(perm[0])
        p_A[i] = np.bincount(perm[1:50], minlength=3) / 49.0
        p_B[i] = np.bincount(perm[50:100], minlength=3) / 50.0

    q_cyc = p_A[:, [1, 2, 0]]
    H_A = run_exp84.shannon_entropy(p_A)
    H_B = run_exp84.shannon_entropy(p_B)
    H_cyc = run_exp84.shannon_entropy(q_cyc)
    assert np.max(np.abs(H_A - H_cyc)) < 1e-14

    r_emp = float(np.corrcoef(H_A, H_B)[0, 1])
    r_cyc = float(np.corrcoef(H_cyc, H_B)[0, 1])
    ms = payload["methods"]
    assert abs(r_emp - ms["Oracle-Emp"]["r_ent"]["mean"]) < 1e-12
    assert abs(r_cyc - ms["Cyclic-Shift"]["r_ent"]["mean"]) < 1e-12
    assert abs(r_emp - r_cyc) < 1e-12

    y_oh = np.eye(3)[y_single]
    b_emp = float(np.mean(np.sum((p_A - y_oh) ** 2, axis=1)))
    b_cyc = float(np.mean(np.sum((q_cyc - y_oh) ** 2, axis=1)))
    ce_emp = float(np.mean(-np.log(np.maximum(p_A[np.arange(600), y_single], run_exp84.EPS))))
    ce_cyc = float(np.mean(-np.log(np.maximum(q_cyc[np.arange(600), y_single], run_exp84.EPS))))
    assert abs(b_emp - ms["Oracle-Emp"]["brier_single"]["mean"]) < 1e-12
    assert abs(b_cyc - ms["Cyclic-Shift"]["brier_single"]["mean"]) < 1e-12
    assert abs(ce_emp - ms["Oracle-Emp"]["ce_single"]["mean"]) < 1e-12
    assert abs(ce_cyc - ms["Cyclic-Shift"]["ce_single"]["mean"]) < 1e-12
