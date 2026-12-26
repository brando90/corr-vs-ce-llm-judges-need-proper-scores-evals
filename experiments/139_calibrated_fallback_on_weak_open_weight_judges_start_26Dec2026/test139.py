"""Portable consistency checks of the public aggregate record. No private inputs or third-party packages."""
import hashlib
import json
import math
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
DATA = (HERE/"results139.json").read_bytes()
D = json.loads(DATA)
TARGET = "calibrated_proper_fallback"
PANELS = D["panels"]
PRIMARY = ["calibrated_proper", "constant", "calibrated_mean_error_fallback",
           "calibrated_spearman_fallback", "calibrated_pearson_fallback"]


class PublicResults(unittest.TestCase):
    def test_receipt_and_design(self):
        self.assertEqual(hashlib.sha256(DATA).hexdigest(),
                         "f76be7e4b7a5a3dc288a65a6f6d4f44608f7c15d2e760eba0451e9e59d3299a1")
        self.assertEqual(D["target"], TARGET)
        self.assertEqual(D["primary"], PRIMARY)
        self.assertEqual((D["draws"], D["votes_per_draw"], D["folds"], D["bootstrap"]),
                         (2000, 100, 5, 10000))
        self.assertEqual(len(D["grid"]), 9)
        self.assertEqual(D["grid"][0], [1., 0.])
        self.assertEqual(D["holm_families"],
                         {"multi_vote": ["xsumfaith", "frank"], "single_vote_diagnostic": ["arena"]})

    def test_split_counts_and_complete_roster(self):
        expected = {"arena": (4800, 4800, 4800, 2400, 2400, 2400),
                    "xsumfaith": (1494, 396, 4473, 747, 198, 2235),
                    "frank": (990, 198, 2970, 495, 99, 1485)}
        self.assertEqual(set(PANELS), set(expected))
        for name, row in PANELS.items():
            totals = tuple(row["test_"+k]+row["validation_"+k] for k in ("items", "groups", "votes"))
            self.assertEqual((*totals, row["test_items"], row["test_groups"], row["test_votes"]), expected[name])
            self.assertEqual(row["votes"], totals[2])
            self.assertEqual(row["single_vote_diagnostic"], name == "arena")
            self.assertEqual(row["threshold"], 2 if name == "arena" else 1)
            self.assertEqual(row["judges"], PANELS["frank"]["judges"])
            self.assertEqual(set(row["judges"]), set(row["inputs_sha256"]["forecasts"]))
            self.assertEqual(row["missing"], [0]*7)
            self.assertEqual([sum(v) for v in row["validation_diagnostics"]["refit_map_counts_by_judge"]],
                             [2000]*7)

    def test_loss_skill_and_gain(self):
        for panel in PANELS.values():
            policies = panel["policies"]
            base = policies["constant"]["loss"]["estimate"]
            self.assertEqual(len(policies), 17)
            for p in policies.values():
                loss = p["loss"]["estimate"]
                self.assertTrue(0 <= loss <= 1)
                self.assertAlmostEqual(p["skill_sp"]["estimate"], 100*(1-loss/base), places=11)
                for k in ("loss", "skill_sp"):
                    lo, hi = p[k]["ci95"]
                    self.assertTrue(math.isfinite(lo) and math.isfinite(hi) and lo <= hi)
            for key, result in panel["target_gain_sp"].items():
                gain = 100*(policies[key]["loss"]["estimate"]-policies[TARGET]["loss"]["estimate"])/base
                self.assertAlmostEqual(result["estimate"], gain, places=11)
                self.assertEqual("p" in result, key in PRIMARY)
            for a, b in zip(panel["target_gain_sp"]["constant"]["ci95"], policies[TARGET]["skill_sp"]["ci95"]):
                self.assertAlmostEqual(a, b, places=10)

    def test_retention_and_action_counts(self):
        for panel in PANELS.values():
            for key, p in panel["policies"].items():
                active, fallback = p["deployed"], p["fallback"]
                self.assertEqual(active+fallback, 2000)
                self.assertEqual(p["retention"], active/2000)
                self.assertTrue(0 <= p["pass_error_pp"] <= 100)
                self.assertGreaterEqual(p["pass_error_pp"]+1e-10, abs(p["event_percent"]-panel["human_event_percent"]))
                self.assertLessEqual(abs(p["auc"]-.5), .5*p["retention"]+1e-12)
                if key == "constant":
                    self.assertEqual(active, 0)
                    continue
                self.assertEqual(sum(p["selected_by_judge"]), 2000)
                self.assertEqual(sum(p["deployed_by_judge"]), active)
                self.assertEqual(sum(p["deployed_by_map"]), active)
                self.assertLessEqual(p["switching_from_proper_helps"]+p["switching_from_proper_harms"],
                                     p["action_differs_from_proper"])
                self.assertLessEqual(p["deployed_worse_than_constant"], active)
                self.assertLessEqual(p["rejected_better_than_constant"], fallback)
                if key.endswith("_fallback"):
                    unguarded = panel["policies"][key.removesuffix("_fallback")]
                    self.assertEqual(p["selected_by_judge"], unguarded["selected_by_judge"])
                    self.assertLessEqual(abs(p["auc"]-unguarded["auc"]), .5*fallback/2000+1e-12)
                else:
                    self.assertEqual(active, 2000)

    def test_independent_holm(self):
        for names in (("xsumfaith", "frank"), ("arena",)):
            tests = [PANELS[name]["target_gain_sp"][key] for name in names for key in PRIMARY]
            high = 0.
            for i, result in enumerate(sorted(tests, key=lambda x: x["p"])):
                p = result["p"]
                self.assertTrue(0 < p <= 1)
                if p < 1:
                    self.assertAlmostEqual(p*10001/2, round(p*10001/2), places=9)
                high = max(high, min(1, (len(tests)-i)*p))
                self.assertAlmostEqual(result["p_holm"], high, places=12)
                self.assertEqual(result["positive"], high < .05 and result["estimate"] > 0)

    def test_binary_controls_agree(self):
        for name in ("xsumfaith", "frank"):
            panel = PANELS[name]
            for mode in ("raw", "calibrated"):
                for suffix in ("", "_fallback"):
                    self.assertEqual(panel["policies"][mode+"_proper"+suffix],
                                     panel["policies"][mode+"_mean_error"+suffix])

    def test_adverse_results_and_no_general_fallback_advantage(self):
        for name, expected in {"xsumfaith": (1364, 1339, 42), "frank": (1945, 13, 55),
                               "arena": (223, 222, 9)}.items():
            p = PANELS[name]["policies"][TARGET]
            self.assertEqual((p["deployed"], p["deployed_worse_than_constant"],
                              p["rejected_better_than_constant"]), expected)
        frank = PANELS["frank"]["target_gain_sp"]
        self.assertLess(frank["calibrated_proper"]["ci95"][1], 0)
        self.assertLess(frank["calibrated_proper"]["p_holm"], .05)
        self.assertTrue(frank["constant"]["positive"])
        xsum = PANELS["xsumfaith"]["target_gain_sp"]["constant"]
        self.assertLess(xsum["ci95"][1], 0)
        self.assertGreater(xsum["p_holm"], .05)
        arena = PANELS["arena"]["target_gain_sp"]
        for key in PRIMARY[1:]:
            self.assertLess(arena[key]["estimate"], 0)
            self.assertLess(arena[key]["p_holm"], .05)


if __name__ == "__main__":
    unittest.main()
