"""Deterministic pytest checks for scripts/rank_correlation_counterexample.py (Experiment 66).

Run from the repository root:  python3 -B -m pytest -q -p no:cacheprovider experiments/66_*/tests
Every statement that the script finds false is tested as a failing case (the assertion is that the claim fails).
"""
import importlib.util
import math
import pathlib
import random
from fractions import Fraction as F

import pytest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "rank_correlation_counterexample.py"
_spec = importlib.util.spec_from_file_location("rank_correlation_counterexample", SCRIPT)
r = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r)


def run_main():
    lines = []
    code = r.main(out=lines.append)
    return code, lines


def test_exact_fractions_of_the_counterexample():
    means = r.item_means(r.ITEMS)
    assert means == {"A": F(1), "B": F(6, 5)}
    rho, cov = r.rho_item(r.ITEMS)
    assert rho == F(1, 109)  # Var(item mean) / Var(Y)
    assert cov == F(1, 100)  # Cov(item mean, Y) = Var(item mean)


def test_pearson_sampled_is_rho_and_item_mean_is_sqrt_rho():
    rho, _ = r.rho_item(r.ITEMS)
    assert r.pearson(r.joint_sampled_vs_rating(r.ITEMS)) == pytest.approx(float(rho), abs=1e-12)
    assert r.pearson(r.joint_mean_vs_rating(r.ITEMS)) == pytest.approx(math.sqrt(float(rho)), abs=1e-12)
    assert r.pearson(r.joint_sampled_vs_rating(r.ITEMS)) < r.pearson(r.joint_mean_vs_rating(r.ITEMS))


def test_claimed_false_sampled_is_lower_for_rank_correlations():
    sampled, mean = r.joint_sampled_vs_rating(r.ITEMS), r.joint_mean_vs_rating(r.ITEMS)
    assert r.spearman(sampled) == pytest.approx(0.0357142857, abs=1e-9)
    assert r.spearman(mean) == pytest.approx(-0.1889822365, abs=1e-9)
    assert r.kendall(sampled)[0] == pytest.approx(0.02, abs=1e-12)
    assert r.kendall(mean)[0] == pytest.approx(-0.1, abs=1e-12)
    assert r.kendall(sampled)[1] == pytest.approx(0.0322580645, abs=1e-9)
    assert r.kendall(mean)[1] == pytest.approx(-0.1796053020, abs=1e-9)
    # the claim "the sampled score has LOWER rank correlation than the item mean" is false on all three
    assert not (r.spearman(sampled) < r.spearman(mean))
    assert not (r.kendall(sampled)[0] < r.kendall(mean)[0])
    assert not (r.kendall(sampled)[1] < r.kendall(mean)[1])


def test_pearson_theorem_exact_on_random_finite_laws():
    rng = random.Random(20261128)
    checked = 0
    for _ in range(400):
        items = r.random_items(rng, rng.randint(2, 4), rng.randint(2, 5))
        sampled, mean = r.joint_sampled_vs_rating(items), r.joint_mean_vs_rating(items)
        cov_s, var_s, var_y = r.pearson_parts(sampled)
        cov_m, var_m, var_y2 = r.pearson_parts(mean)
        assert var_y == var_y2 and var_s == var_y  # the sampled score has the rating's own marginal law
        assert cov_s == var_m and cov_m == var_m  # both covariances equal Var(item mean)
        if var_m == 0 or var_y == 0:
            continue
        rho = var_m / var_y
        assert (cov_s * cov_s) / (var_s * var_y) == rho * rho  # r(sampled)^2 = rho^2 exactly
        assert (cov_m * cov_m) / (var_m * var_y) == rho  # r(item mean)^2 = rho exactly
        within = var_y - var_m  # E Var(Y | item) > 0 exactly when rho < 1
        assert (rho < 1) == (within > 0)
        if within > 0:
            assert r.pearson(sampled) < r.pearson(mean)
        checked += 1
    assert checked > 200


def test_seeded_search_finds_further_rank_reversals():
    valid, higher, equal = r.reversal_search(seed=77, draws=3000)
    assert valid > 2500
    assert higher >= 10  # the Pearson ordering does not carry over to Spearman on small laws (rare, but not unique)
    assert higher + equal < valid  # and on most laws the sampled score is lower, so the example is an exception, not the rule


def test_script_identity_check_agrees_with_the_inline_check():
    checked, ok = r.identity_check()
    assert ok and checked > 200


def test_scipy_agrees_with_the_exact_population_values():
    stats = pytest.importorskip("scipy.stats")
    for joint in (r.joint_sampled_vs_rating(r.ITEMS), r.joint_mean_vs_rating(r.ITEMS)):
        rows = []
        for (a, b), p in joint.items():
            count = p * 50
            assert count.denominator == 1
            rows += [(float(a), float(b))] * int(count)
        x, y = [a for a, _ in rows], [b for _, b in rows]
        assert stats.spearmanr(x, y).statistic == pytest.approx(r.spearman(joint), abs=1e-12)
        assert stats.kendalltau(x, y).statistic == pytest.approx(r.kendall(joint)[1], abs=1e-12)


def test_output_is_deterministic_and_exit_code_zero():
    code1, lines1 = run_main()
    code2, lines2 = run_main()
    assert code1 == 0 and code2 == 0
    assert lines1 == lines2
    assert lines1[-1] == "ALL CHECKS PASS (every check ran)"


def test_main_returns_one_when_a_check_fails(monkeypatch):
    # a law where the item mean is NOT reversed (item means 0 and 3/2 order the items as the ratings do):
    # the claimed-false statement then holds and the script must exit with code 1
    monkeypatch.setattr(r, "ITEMS", {"A": (F(1, 2), {0: F(1)}), "B": (F(1, 2), {1: F(1, 2), 2: F(1, 2)})})
    code, lines = run_main()
    assert code == 1
    assert any(line.startswith("FAIL ") for line in lines)
    assert lines[-1].startswith("FAILED: ")
