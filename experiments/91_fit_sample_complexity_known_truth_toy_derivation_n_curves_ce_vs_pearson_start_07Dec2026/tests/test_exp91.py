"""Sanity tests for Exp 91 (run: python3 -m pytest tests/ or python3 tests/test_exp91.py). Claude Code (claude-sonnet-5-5), CPU."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import toy91

def test_truth_normalised_and_s2_mean_insufficient():
    x = np.linspace(-1, 1, 201)
    for s in ("S1", "S2", "S3"):
        P = toy91.truth(s, x); assert np.allclose(P.sum(1), 1) and (P >= 0).all()
    P = toy91.truth("S2", x); m = P @ toy91.V
    assert np.allclose(m, m[::-1], atol=1e-9)                 # even mean: x and -x share a mean ...
    assert np.abs(P - P[::-1]).sum(1).max() > 0.1              # ... but have different distributions (mean-insufficient)

def test_s1_in_class_zero_excess_at_truth():
    G = toy91.GRID; P = toy91.truth("S1", G)
    c, n, t, *_ = toy91.metrics(P, P); assert abs(c) < 1e-12 and abs(n) < 1e-12 and abs(t) < 1e-12

def test_theory_constants():
    t = json.load(open(os.path.join(os.path.dirname(__file__), "..", "results", "theory_S1.json")))
    assert t["rank"] == 16 and abs(t["a_ce"] - 8) < 1e-6 and abs(t["a_nrps"] - 0.5390) < 1e-3 and abs(t["a_tvd"] - 1.3778) < 1e-3

def test_one_cell_runs_and_is_reproducible():
    a = toy91.one_cell(("S1", 64, 5000)); b = toy91.one_cell(("S1", 64, 5000))
    assert a == b or all(np.allclose(np.array(x[4:], float), np.array(y[4:], float), equal_nan=True) for x, y in zip(a, b))

if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"): v(); print("ok", k)
