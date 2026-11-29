"""Deterministic pytest checks for scripts/recompute_elangovan_table6.py (Experiment 65).

Run from the repository root:  python3 -B -m pytest -q -p no:cacheprovider experiments/65_*/tests
Every statement that the script finds false in the paper is tested as a failing case (the assertion is that the claim fails).
"""
import importlib.util
import math
import pathlib

import pytest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "recompute_elangovan_table6.py"
_spec = importlib.util.spec_from_file_location("recompute_elangovan_table6", SCRIPT)
r = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r)


def run_main():
    lines = []
    code = r.main(out=lines.append)
    return code, lines


def test_kendall_and_spearman_reproduce_the_printed_values():
    assert r.kendall_tau_b(r.T5_MEDIAN, r.T5_GOOD) == pytest.approx(0.00, abs=5e-3)
    assert r.kendall_tau_b(r.T5_MEDIAN, r.T5_POOR) == pytest.approx(0.82, abs=5e-3)
    assert r.spearman_rho(r.T5_MEDIAN, r.T5_GOOD) == pytest.approx(0.00, abs=5e-3)
    assert r.spearman_rho(r.T5_MEDIAN, r.T5_POOR) == pytest.approx(0.87, abs=5e-3)


def test_constant_ranks_have_undefined_correlation():
    constant = [2, 2, 2]
    assert math.isnan(r.spearman_rho(r.T5_MEDIAN, constant))
    assert math.isnan(r.kendall_tau_b(r.T5_MEDIAN, constant))


def test_printed_binned_values_are_the_natural_log_square_root_distance():
    good = r.table6_row(r.T5_GOOD)
    poor = r.table6_row(r.T5_POOR)
    assert good["jsb_sqrt_natural_log"] == pytest.approx(0.56, abs=5e-3)
    assert poor["jsb_sqrt_natural_log"] == pytest.approx(0.65, abs=5e-3)


def test_claimed_false_printed_binned_values_are_eq2_base2():
    good = r.table6_row(r.T5_GOOD)
    poor = r.table6_row(r.T5_POOR)
    # Eq. 2 (base-2 divergence) gives 0.46 and 0.64, so the claim "the printed 0.56 and 0.65 are Eq. 2" fails.
    assert good["jsb_base2_divergence"] == pytest.approx(0.46, abs=5e-3)
    assert poor["jsb_base2_divergence"] == pytest.approx(0.64, abs=5e-3)
    assert abs(good["jsb_base2_divergence"] - 0.56) > 0.05


def test_claimed_false_printed_alpha_is_reproduced():
    # The printed alpha is -0.06 for both judges. No arrangement and no metric gives it for both judges.
    for label in r.alpha_arrangements(r.T5_GOOD):
        for metric in ("nominal", "ordinal", "interval"):
            values = [r.krippendorff_alpha(r.alpha_arrangements(m)[label], metric) for m in (r.T5_GOOD, r.T5_POOR)]
            assert not all(abs(v + 0.06) < 0.005 for v in values), (label, metric, values)


def test_alpha_values_quoted_in_the_note_and_the_supplement():
    # docs/notes/elangovan_li_summary_27Nov2026.md quotes these six values for each judge paired with the human medians.
    good = r.table6_row(r.T5_GOOD)
    poor = r.table6_row(r.T5_POOR)
    assert (good["alpha_nominal"], good["alpha_ordinal"], good["alpha_interval"]) == pytest.approx((-0.3636, 0.0833, 0.1176), abs=5e-5)
    assert (poor["alpha_nominal"], poor["alpha_ordinal"], poor["alpha_interval"]) == pytest.approx((-0.1538, 0.5707, 0.5455), abs=5e-5)


def test_alpha_implementation_on_independent_known_cases():
    # Perfect agreement gives alpha = 1 for every metric.
    for metric in ("nominal", "ordinal", "interval"):
        assert r.krippendorff_alpha([[1, 1], [2, 2], [3, 3]], metric) == pytest.approx(1.0)
    # Hand derivation: two units [1,2] and [2,1] give coincidences o12 = o21 = 2, n = 4, D_o = 1, D_e = 8/12, alpha = -1/2 (nominal).
    assert r.krippendorff_alpha([[1, 2], [2, 1]], "nominal") == pytest.approx(-0.5)
    # Krippendorff (2011), "Computing Krippendorff's alpha-reliability": four coders, twelve units, missing values dropped.
    data = {
        "A": [1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None],
        "B": [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3],
        "C": [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None],
        "D": [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None],
    }
    units = [[data[c][u] for c in "ABCD" if data[c][u] is not None] for u in range(12)]
    assert r.krippendorff_alpha(units, "nominal") == pytest.approx(0.743, abs=5e-4)
    assert r.krippendorff_alpha(units, "ordinal") == pytest.approx(0.815, abs=5e-4)
    assert r.krippendorff_alpha(units, "interval") == pytest.approx(0.849, abs=5e-4)


def test_js_functions_match_scipy():
    scipy_distance = pytest.importorskip("scipy.spatial.distance")
    pairs = [
        ([1 / 6, 4 / 6, 1 / 6], [2 / 4, 1 / 4, 1 / 4]),
        ([0, 1 / 3, 2 / 3], [0, 1, 0]),
        ([0.2, 0.5, 0.3, 0.0], [0.1, 0.1, 0.4, 0.4]),
    ]
    for p, q in pairs:
        assert math.sqrt(r.js_divergence(p, q, math.log)) == pytest.approx(scipy_distance.jensenshannon(p, q), abs=1e-12)
        assert r.js_divergence(p, q, math.log2) == pytest.approx(scipy_distance.jensenshannon(p, q, base=2) ** 2, abs=1e-12)


def test_a7_worked_example():
    ex = r.a7_example()
    assert ex["sqrt_bins"][2] == pytest.approx(0.311335, abs=5e-7)
    assert ex["sqrt_bins"][3] == pytest.approx(0.564143, abs=5e-7)
    assert ex["sqrt_total"] == pytest.approx(0.395605, abs=5e-7)
    assert ex["base2_total"] == pytest.approx(0.246276, abs=5e-7)
    # The printed 0.39 is the weighted sum of the rounded bin values (0.3933); the unrounded total rounds to 0.40.
    assert 2 / 3 * 0.31 + 1 / 3 * 0.56 == pytest.approx(0.3933, abs=5e-5)
    assert round(ex["sqrt_total"], 2) == 0.40


def test_the_script_output_is_identical_on_two_runs_and_exits_zero():
    code1, lines1 = run_main()
    code2, lines2 = run_main()
    assert code1 == 0 and code2 == 0
    assert lines1 == lines2
    assert lines1[-1] == "ALL CHECKS PASS (every check ran)"


@pytest.mark.parametrize(("field", "value"), [("bin2", 0.9), ("total", 0.40)])
def test_the_script_exits_nonzero_when_a_check_fails(monkeypatch, field, value):
    monkeypatch.setitem(r.A7_PRINTED, field, value)
    code, lines = run_main()
    assert code == 1
    assert any(line.startswith("FAIL ") for line in lines)
