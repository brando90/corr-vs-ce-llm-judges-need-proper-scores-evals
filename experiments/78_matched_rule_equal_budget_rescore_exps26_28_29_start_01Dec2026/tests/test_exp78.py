"""Experiment 78 tests (12-01-2026). Run: python -m pytest -q experiments/78_*/tests

Deterministic: fixed seeds, exact fractions where the quantity is rational, named tolerances otherwise.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

EXP = Path(__file__).resolve().parents[1]
ROOT = EXP.parents[1]
sys.path.insert(0, str(EXP / "scripts"))
sys.path.insert(0, str(ROOT / "src" / "judge_scores"))
import lib78 as L  # noqa: E402
from judge_scores import core  # noqa: E402

FLOAT_TOL = 1e-12


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------------------------------- exact rational identities
def _frac_brier(q, y):
    return sum((qk - (1 if k == y else 0)) ** 2 for k, qk in enumerate(q))


def _frac_nrps(q, y):
    K = len(q)
    F = [sum(q[: m + 1]) for m in range(K - 1)]
    return sum((F[m] - (1 if y <= m else 0)) ** 2 for m in range(K - 1)) / (K - 1)


def test_brier_nrps_tvd_accuracy_exact_on_rational_forecasts():
    q = [Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)]
    p = [Fraction(1, 5), Fraction(3, 5), Fraction(1, 5)]
    exp_brier = sum(pk * _frac_brier(q, k) for k, pk in enumerate(p))
    exp_nrps = sum(pk * _frac_nrps(q, k) for k, pk in enumerate(p))
    qf, pf = np.array([float(x) for x in q])[None], np.array([float(x) for x in p])[None]
    assert abs(L.item_score(L.onehot_scores(qf, "brier"), pf)[0] - float(exp_brier)) < FLOAT_TOL
    assert abs(L.item_score(L.onehot_scores(qf, "nrps"), pf)[0] - float(exp_nrps)) < FLOAT_TOL
    # PROTOCOL.md Section 4 closed forms
    assert exp_brier == sum(qk * qk - 2 * qk * pk for qk, pk in zip(q, p)) + 1
    assert abs(L.tvd(qf, pf)[0] - float(Fraction(1, 2) * sum(abs(a - b) for a, b in zip(q, p)))) < FLOAT_TOL
    # accuracy: the unique forecast mode is label 0, so ind_accuracy = p(0) and top1 = 1{argmax p == 0} = 0
    assert abs((L.mode_weights(qf) * pf).sum() - 0.2) < FLOAT_TOL
    assert (L.mode_weights(qf) * L.mode_weights(pf)).sum() == 0.0


def test_ce_matches_definition():
    q = np.array([[0.5, 0.25, 0.25]])
    p = np.array([[0.5, 0.5, 0.0]])
    assert abs(L.item_score(L.onehot_scores(q, "ce"), p)[0] - (0.5 * np.log(2) + 0.5 * np.log(4))) < FLOAT_TOL


@pytest.mark.parametrize("K", [2, 3, 5, 6])
def test_onehot_scores_equal_judge_scores_core(K):
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 78, 1, K]))
    q = L.floor_probs(rng.dirichlet(np.ones(K), size=200))
    h = rng.dirichlet(np.ones(K) * 0.5, size=200)
    for rule in L.RULES:
        a = L.item_score(L.onehot_scores(q, rule), h)
        b = core.scores_vs_distribution(q, h, rule)
        assert np.max(np.abs(a - b)) < FLOAT_TOL


def test_floor_matches_core_and_protocol():
    q = np.array([[1.0, 0.0, 0.0]])
    f = L.floor_probs(q)
    assert np.allclose(f, core.floor_probs(q), atol=0, rtol=0)
    assert abs(f[0, 1] - 1e-6) < 1e-18 and abs(f.sum() - 1) < 1e-15


def test_binary_brier_equals_twice_nrps():
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 78, 2]))
    q = rng.dirichlet([1, 1], size=100)
    h = rng.dirichlet([1, 1], size=100)
    b = L.item_score(L.onehot_scores(q, "brier"), h)
    r = L.item_score(L.onehot_scores(q, "nrps"), h)
    assert np.max(np.abs(b - 2 * r)) < FLOAT_TOL


# ---------------------------------------------------------------------------------------------------- tie handling
def test_mode_weights_split_ties_evenly():
    v = np.array([[0.4, 0.4, 0.2], [1 / 3, 1 / 3, 1 / 3], [0.5, 0.5 - 1e-13, 0.0], [0.6, 0.3, 0.1]])
    w = L.mode_weights(v)
    assert np.allclose(w[0], [0.5, 0.5, 0]) and np.allclose(w[1], [1 / 3] * 3)
    assert np.allclose(w[2], [0.5, 0.5, 0])          # within 1e-12 counts as a tie
    assert np.allclose(w[3], [1, 0, 0])


def test_constant_forecast_correlation_is_nan_not_dropped():
    assert np.isnan(L.safe_pearson(np.ones(10), np.arange(10.0)))
    assert np.isnan(L.safe_spearman(np.ones(10), np.arange(10.0)))
    assert abs(L.safe_spearman(np.arange(10.0), np.arange(10.0) ** 3) - 1) < FLOAT_TOL


# --------------------------------------------------------------------------------- claimed-false statements (must fail)
def test_claimed_false_exp29_brier_per_item_is_not_multiclass_brier():
    """Exp 29's brier_per_item = mean_k (q_k - p_k)^2 is NOT the unbiased per-sample multiclass Brier in [0, 2]."""
    q = np.array([[0.7, 0.2, 0.1]])
    p = np.array([[0.2, 0.5, 0.3]])
    exp29 = np.mean((q - p) ** 2, axis=1)[0]
    ours = L.item_score(L.onehot_scores(q, "brier"), p)[0]
    assert abs(exp29 - ours) > 0.1
    # the two differ by more than a constant factor: ours = K * exp29 + (1 - sum p^2)
    assert abs(ours - (3 * exp29 + 1 - (p ** 2).sum())) < FLOAT_TOL


def test_claimed_false_improper_scores_prefer_a_wrong_forecast():
    """An improper single-rating score (absolute error |q_y - 1| summed, i.e. the linear score) prefers a sharpened wrong
    forecast to the truth; the three proper rules never do (strict propriety on this law)."""
    p = np.array([0.6, 0.4])
    truth, sharp = p[None], np.array([[1 - 1e-6, 1e-6]])
    linear = lambda q: -(q * p).sum()                                            # noqa: E731  (improper: maximized at a vertex)
    assert linear(sharp) < linear(truth)                                         # the improper rule ranks the wrong forecast better
    for rule in L.RULES:
        s_t = L.item_score(L.onehot_scores(truth, rule), p[None])[0]
        s_s = L.item_score(L.onehot_scores(sharp, rule), p[None])[0]
        assert s_t < s_s


def test_claimed_false_ordinal_rps_matches_unordered_relabel():
    """nRPS is not invariant to relabeling (hence diagnostic only on unordered NLI); Brier and CE are."""
    q = np.array([[0.6, 0.1, 0.3]])
    p = np.array([[0.2, 0.3, 0.5]])
    perm = [1, 0, 2]
    for rule, invariant in (("brier", True), ("ce", True), ("nrps", False)):
        a = L.item_score(L.onehot_scores(q, rule), p)[0]
        b = L.item_score(L.onehot_scores(q[:, perm], rule), p[:, perm])[0]
        assert (abs(a - b) < FLOAT_TOL) == invariant


# ----------------------------------------------------------------------------------------------- budget accounting
@pytest.mark.parametrize("b_total,depth", [(16, 1), (32, 1), (64, 1), (1024, 1), (2048, 1), (80, 5), (320, 5), (1280, 5),
                                           (64, 2), (256, 2), (1024, 2)])
def test_actual_labels_used_exact(b_total, depth):
    n_tr, n_va, n_ca = (b_total // 2) // depth, (b_total // 4) // depth, (b_total // 4) // depth
    raw = depth * (n_tr + n_va)
    cal = depth * (n_tr + n_va + n_ca)
    assert cal == b_total and 4 * raw == 3 * b_total


def test_s3_job_label_counts_match_budget_rule():
    sys.path.insert(0, str(EXP / "scripts"))
    if not (EXP / "_build" / "exp29_bundle.json").exists():
        pytest.skip("rebuilt bundle absent: run scripts/fetch_and_verify_inputs.py first")
    import run_exp78 as R
    x = R.s3_job(("alpha2_qwen", 1, 16, 0))
    lab = dict(zip(R.s3_methods(R.s3_objs("alpha2_qwen", 1)), x["labels"]))
    assert lab["ce_raw"] == 12 and lab["pearson_raw"] == 12
    assert lab["ce_logit_cal"] == 16 and lab["pearson_logit_cal"] == 16 and lab["pearson_scalar_cal"] == 16
    assert lab["base_raw"] == 0 and lab["base_logit_cal"] == 4


# --------------------------------------------------------------------------------- copies of earlier experiments' code
def test_calibrator_copy_equals_experiment_29():
    e29 = _load(next((ROOT / "experiments").glob("29_four_objectives_*")) / "scripts" / "calibrate_and_score_exp29.py", "cs29t")
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 78, 3]))
    for K in (2, 3, 5):
        q_cal = rng.dirichlet(np.ones(K), size=16)
        p_cal = np.eye(K)[rng.integers(0, K, 16)]
        q_ev = rng.dirichlet(np.ones(K), size=20)
        for use_log in (False, True):
            a, ma = L.fit_and_apply_cv(q_cal, p_cal, q_ev, use_log)
            b, mb = e29.fit_and_apply_cv(q_cal, p_cal, q_ev, use_log)
            assert np.max(np.abs(a - b)) < FLOAT_TOL and ma["selected_lambda"] == mb["selected_lambda"]


def test_fixed_lambda_scalar_cal_matches_experiment_29_single_fit():
    e29 = _load(next((ROOT / "experiments").glob("29_four_objectives_*")) / "scripts" / "calibrate_and_score_exp29.py", "cs29u")
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 78, 4]))
    K = 3
    q = rng.dirichlet(np.ones(K), size=12)
    m = q @ np.arange(K)
    p = np.eye(K)[rng.integers(0, K, 12)]
    th, mu, sd, g = L.fit_scalar_fixed(m, p, 0.2)
    th29, _ = e29.fit_calibrator_single(None, (m - m.mean()) / (m.std() + 1e-6), p, 0.2, False)
    assert np.max(np.abs(th - th29)) < FLOAT_TOL
    q_ev = rng.dirichlet(np.ones(K), size=7)
    assert np.max(np.abs(L.apply_scalar_m(th, q_ev @ np.arange(K), mu, sd, K) - e29.apply_calibrator(th29, q_ev, mu, sd, False))) < FLOAT_TOL


def test_lib28_transforms_equal_exp26_transforms_at_k6():
    E = ROOT / "experiments"
    sys.path.insert(0, str(next(E.glob("28_public_rating_sets_*")) / "analysis"))
    l28 = _load(next(E.glob("28_public_rating_sets_*")) / "analysis" / "lib28.py", "lib28t")
    r26 = _load(next(E.glob("26_five_new_frontier_judges_*")) / "analysis" / "recheck.py", "r26t")
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 78, 5]))
    p = rng.dirichlet(np.ones(6), size=30)
    assert np.max(np.abs(l28.transforms(p) - r26.transforms(p))) < FLOAT_TOL


# ----------------------------------------------------------------------------------------------- tests and multiplicity
def test_pvalue_formula():
    b = np.array([1.0] * 3999 + [-1.0])
    pt, lo, hi, p = L.paired_summary(1.0, b)
    assert p == pytest.approx(2 * (1 + 1) / 4001)
    pt, lo, hi, p = L.paired_summary(0.0, np.zeros(4000))
    assert p == 1.0                                                   # ties count on both sides


def test_holm_against_brute_force():
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 78, 6]))
    p = rng.uniform(0, 0.1, size=25)
    adj = L.holm(p)
    order = np.argsort(p)
    m = len(p)
    brute = np.empty(m)
    for i, j in enumerate(order):
        brute[j] = min(1.0, max((m - k) * p[order[k]] for k in range(i + 1)))
    assert np.allclose(adj, brute, rtol=0, atol=1e-15)


def test_beats_requires_all_three_conditions():
    assert L.beats(0.01, 0.001, 0.02, 0.01) == (True, False)
    assert L.beats(0.01, -0.001, 0.02, 0.01) == (False, False)     # interval touches 0
    assert L.beats(0.01, 0.001, 0.02, 0.06) == (False, False)      # Holm p too large
    assert L.beats(-0.01, -0.02, -0.001, 0.01) == (False, True)


def test_cluster_ratio_boot_point_is_item_mean():
    inv = np.array([0, 0, 1, 2, 2, 2])
    sizes = np.bincount(inv).astype(float)
    x = np.arange(6.0)
    gs = L.group_sums(x, inv, 3)
    ones = np.ones((1, 3))
    assert L.cluster_ratio_boot(gs, ones, sizes)[0] == pytest.approx(x.mean(), abs=FLOAT_TOL)


# ------------------------------------------------------------------------------------------------------ run artifacts
RES = EXP / "results"


def _need(path):
    if not path.exists():
        pytest.skip(f"{path.name} absent: run scripts/run_exp78.py first")


def test_input_receipt_pins():
    _need(RES / "input_sha256.json")
    rec = json.loads((RES / "input_sha256.json").read_text())
    bad = [r["file"] for r in rec["rows"] if not r["ok"]]
    # the only tolerated failures are the Exp 29 bundle byte pins, which the functional-equivalence gate must then pass
    assert set(bad) <= {r["file"] for r in rec["rows"] if r["file"].startswith(("_build/exp29_bundle.json", "data_manifest.json"))}
    if bad:
        assert json.loads((RES / "exp29_bundle_equivalence.json").read_text())["pass"] is True


def test_family_sizes_match_protocol():
    _need(RES / "run_summary.json")
    s = json.loads((RES / "run_summary.json").read_text())
    assert s["family_sizes"] == {"F1": 350, "F2": 70, "F3": 94, "F4": 205, "F5": 47}
    assert s["n_tests_total_families"] == 766


def test_hypothesis_denominators_match_protocol():
    _need(RES / "hypotheses.json")
    h = json.loads((RES / "hypotheses.json").read_text())
    assert h["H78-1"]["settings"] == 161
    assert h["H78-2"]["clauses"]["splitB"]["settings"] == 75 and h["H78-2"]["clauses"]["sameB"]["settings"] == 75
    assert h["H78-3"]["settings"] == 108


def test_rerun_byte_identical():
    rerun = EXP / "_build" / "rerun"
    _need(rerun / "tests.csv")
    for p in sorted(RES.glob("*")):
        if p.suffix in (".csv", ".json") and p.name not in ("input_sha256.json", "exp29_bundle_equivalence.json", "rerun_check.json", "parity_check.json"):
            q = rerun / p.name
            assert q.exists(), p.name
            assert hashlib.sha256(p.read_bytes()).hexdigest() == hashlib.sha256(q.read_bytes()).hexdigest(), p.name
