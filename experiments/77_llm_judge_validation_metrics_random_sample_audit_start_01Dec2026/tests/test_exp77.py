import csv, json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))
from stats_utils import wilson, fisher_greater, cohen_kappa

def test_wilson_zero_of_120():
    lo, hi = wilson(0, 120)
    assert lo == 0.0 and abs(hi - 0.0310) < 5e-4

def test_wilson_half():
    lo, hi = wilson(50, 100)
    assert abs(lo - 0.4038) < 5e-4 and abs(hi - 0.5962) < 5e-4

def test_fisher_known():
    assert abs(fisher_greater(1, 0, 0, 1) - 0.5) < 1e-12
    assert fisher_greater(0, 4, 0, 116) == 1.0

def test_kappa_perfect_and_chance():
    assert cohen_kappa(list("1100"), list("1100")) == 1.0
    assert abs(cohen_kappa(list("1010"), list("1100"))) < 1e-12

def test_analysis_deterministic_and_matches_summary():
    a = subprocess.run([sys.executable, str(HERE / "scripts" / "analyze.py")], capture_output=True, text=True).stdout
    b = subprocess.run([sys.executable, str(HERE / "scripts" / "analyze.py")], capture_output=True, text=True).stdout
    assert a == b
    s = json.loads(a)
    assert s["primary"]["H2"]["k"] == 0 and s["primary"]["H2"]["n"] == 120
    assert s["sensitivity"]["H2"]["k"] == 1

def test_claimed_false_statements_fail():
    s = json.load(open(HERE / "results" / "summary.json"))
    # "H3 was tested and supported" is false: it is underpowered
    assert s["primary"]["H3"]["underpowered"] is True
    # "every included paper was eligible on re-read" is false
    assert s["second_coding"]["eligible_by_second_coder"]["k"] < s["second_coding"]["n"]
