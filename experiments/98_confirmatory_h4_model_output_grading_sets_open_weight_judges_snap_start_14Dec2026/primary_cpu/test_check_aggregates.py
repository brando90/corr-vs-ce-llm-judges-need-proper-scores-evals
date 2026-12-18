"""No model, human counts or resampling. Test the published gate and independent scores."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import check_aggregates as checks
import check_points


class TestAggregates(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parent / "results_12-17-2026"
        self.v = checks.read(self.base / "validation.json")

    def test_inventory(self):
        v, ready = checks.forecasts(self.base)
        self.assertTrue(ready)
        self.assertEqual(len(v["elicitation_gate"]["cells"]), 21)
        self.assertEqual(sum(c["n"] for c in v["elicitation_gate"]["cells"].values()), 25004)

    def reject(self):
        with TemporaryDirectory() as name:
            folder = Path(name)
            (folder / "validation.json").write_text(json.dumps(self.v))
            with self.assertRaises(ValueError):
                checks.forecasts(folder)

    def test_gate_failure_hidden(self):
        next(iter(self.v["elicitation_gate"]["cells"].values()))["median_cand_mass"] = .49
        self.reject()

    def test_excluded_cell(self):
        self.v["elicitation_gate"]["cells"].popitem()
        self.reject()

    def test_revision_change(self):
        self.v["judges"][next(iter(self.v["judges"]))] = "wrong"
        self.reject()

    def test_missing_download(self):
        self.v["sha256"].popitem()
        self.reject()

    def test_expected_single_rating_not_squared_histogram(self):
        p = np.array([[.75, .25], [.25, .75]])
        h = np.array([[.5, .5], [.25, .75]])
        scores = check_points.metrics(p, h)
        self.assertAlmostEqual(scores["rps"], .25)
        self.assertAlmostEqual(scores["ce"], -.625 * np.log(.75) - .375 * np.log(.25))
        self.assertAlmostEqual(scores["tvd"], .125)
        self.assertAlmostEqual(scores["pearson"], 1.)
        self.assertAlmostEqual(scores["spearman"], 1.)


if __name__ == "__main__":
    unittest.main()
