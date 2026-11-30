"""pytest for experiment 69 (parts 1 and 2)."""
import json
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
import adversarial_laws as A  # noqa: E402


def test_ls_recovers_conditional_mean_exactly():
    px = [F(1, 3), F(1, 6), F(1, 2)]
    P = [[F(1, 2), F(1, 4), F(1, 4)], [F(0), F(1), F(0)], [F(1, 5), F(1, 5), F(3, 5)]]
    m = [sum(F(v) * a for v, a in enumerate(r)) for r in P]
    g = [F(7, 3) * x - 5 for x in m]
    mhat, _ = A.ls_recalibrate(px, P, g, 3)
    assert mhat == m


def test_binomial_decoder_matches_only_in_family():
    assert A.binomial(F(1), 3) == [F(1, 4), F(1, 2), F(1, 4)]
    assert A.binomial(F(1), 3) != [F(1, 2), F(0), F(1, 2)]  # same mean, different law


def test_adversarial_results_shape_and_determinism():
    out = HERE / "results" / "adversarial_laws.json"
    subprocess.run([sys.executable, str(HERE / "scripts" / "adversarial_laws.py")], check=True, capture_output=True)
    a = out.read_text()
    subprocess.run([sys.executable, str(HERE / "scripts" / "adversarial_laws.py")], check=True, capture_output=True)
    assert out.read_text() == a
    r = json.loads(a)["families"]
    k2 = r["random_K2_control"]
    assert k2["decoders"]["bernoulli"]["match_brier"] == k2["n_laws"]
    for K in (4, 5):
        for dec in ("binomial", "maxent"):
            assert r[f"random_K{K}"]["decoders"][dec]["match_brier"] == 0
    assert r["mean_ties_K3_adversarial"]["decoders"]["oracle_by_mean"]["match_brier"] == 0


def test_tilt_matches_target_mean():
    pytest.importorskip("scipy")
    import real_data_fit as R
    q = np.array([[0.2, 0.5, 0.3], [0.6, 0.3, 0.1]])
    t = R.tilt_to_mean(q, np.array([1.4, 0.2]))
    assert np.allclose(t @ np.arange(3), [1.4, 0.2], atol=1e-6)
