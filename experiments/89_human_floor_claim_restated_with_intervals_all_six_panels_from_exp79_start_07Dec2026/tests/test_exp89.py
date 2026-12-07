"""Exp 89 synthetic checks: the status rule at the interval edges. Run: python3 test_exp89.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from restate89 import status_vs
assert status_vs(0.75, 0.9, 0.75, "up") == "reached"
assert status_vs(0.74, 0.9, 0.75, "up") == "unresolved"
assert status_vs(0.6, 0.7499, 0.75, "up") == "missed"
assert status_vs(0.3, 0.5499, 0.55, "down") == "below"
assert status_vs(0.55, 0.7, 0.55, "down") == "above"
assert status_vs(0.5, 0.6, 0.55, "down") == "unresolved"
print("PASS")
