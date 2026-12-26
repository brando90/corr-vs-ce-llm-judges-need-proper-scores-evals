import importlib.util
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("combine", HERE / "combine.py")
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)


def test_holm_order_ties_and_clipping():
    assert analysis.holm([.011, .01, .01, .9]) == [.04, .04, .04, .9]
    assert analysis.holm([.67, .8, .01]) == [1., 1., .03]
    for values in ([], [float("nan")], [-.1], [1.2]):
        with pytest.raises(ValueError):
            analysis.holm(values)


def test_four_primary_only():
    a, b = [json.loads((HERE / f"results_{s}.json").read_text()) for s in "ab"]
    rows = analysis.combine(a, b)
    assert rows == json.loads((HERE / "primary.json").read_text())
    assert len(rows) == 4
    assert [r["p_holm"] for r in rows] == [8/1001, 8/1001, 1., 1.]
    assert [r["supports_positive_gain"] for r in rows] == [True, True, False, False]
    b["all"]["invalid_draws"] = 1
    with pytest.raises(ValueError):
        analysis.combine(a, b)
