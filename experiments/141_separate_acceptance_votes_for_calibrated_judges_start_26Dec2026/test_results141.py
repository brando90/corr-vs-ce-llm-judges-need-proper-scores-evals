"""Aggregate-only checks of the complete six-panel result."""
import hashlib
import json
from pathlib import Path
import unittest

FILE = Path(__file__).with_name("results141.json").read_bytes()
D = json.loads(FILE)
PANELS = D["panels"]
KEYS = ("separate60_40", "reuse100", "constant100", "always60")


class AggregateReplay(unittest.TestCase):
    def test_complete_record(self):
        self.assertEqual(hashlib.sha256(FILE).hexdigest(),
                         "4fc91a75f89910a2434e080e854f631e36a3642d87949ca625c4c34e33a171f4")
        expected = {94: (516, 1514), 112: (10, 240), 117: (40, 240), 113: (99, 297),
                    100: (198, 747), 109: (99, 495)}
        self.assertEqual(len(PANELS), 6)
        self.assertEqual({p["source"]: (p["test_groups"], p["test_items"]) for p in PANELS.values()}, expected)
        self.assertEqual(D["config"]["policies"], list(KEYS))
        self.assertEqual((D["config"]["choice_votes"], D["config"]["acceptance_votes"]), (60, 40))

    def test_action_counts(self):
        for panel in PANELS.values():
            p = panel["policies"]
            target = p[KEYS[0]]
            for key, policy in p.items():
                self.assertEqual(policy["deployed"]+policy["fallback"], 2000)
                self.assertLessEqual(policy["target_helps"]+policy["target_harms"], policy["action_differs"])
                if key != "constant100":
                    for kind in ("judge", "map"):
                        self.assertEqual(sum(policy["selected_by_"+kind]), 2000)
                        self.assertEqual(sum(policy["deployed_by_"+kind]), policy["deployed"])
                    self.assertLessEqual(policy["deployed_worse"], policy["deployed"])
                    self.assertLessEqual(policy["rejected_better"], policy["fallback"])
            self.assertEqual(target["fallback"], p["always60"]["action_differs"])
            self.assertEqual(target["rejected_better"], p["always60"]["target_harms"])
            self.assertEqual(target["deployed_worse"], p["constant100"]["target_harms"])
            for kind in ("judge", "map"):
                self.assertEqual(target["selected_by_"+kind], p["always60"]["selected_by_"+kind])

    def test_loss_and_gains(self):
        for panel in PANELS.values():
            p = panel["policies"]
            base = p["constant100"]["loss"]["estimate"]
            for key in KEYS:
                loss = p[key]["loss"]["estimate"]
                self.assertTrue(0 < loss <= 1)
                self.assertAlmostEqual(p[key]["skill_sp"]["estimate"], 100*(1-loss/base), places=11)
                if key != KEYS[0]:
                    expected = 100*(loss-p[KEYS[0]]["loss"]["estimate"])/base
                    self.assertAlmostEqual(expected, panel["target_gain_sp"][key]["estimate"], places=11)

    def test_holm_and_sign(self):
        tests = [p["target_gain_sp"][k] for p in PANELS.values() for k in KEYS[1:]]
        self.assertEqual(len(tests), 18)
        high = 0
        for i, row in enumerate(sorted(tests, key=lambda x: x["p"])):
            high = max(high, min(1, (18-i)*row["p"]))
            self.assertAlmostEqual(row["p_holm"], high, places=12)
            self.assertEqual(row["positive"], row["estimate"] > 0 and high < .05)
        for name, p in PANELS.items():
            contrast = p["target_gain_sp"]["reuse100"]
            self.assertEqual(contrast["positive"], name == "xsumfaith")
            self.assertLess(contrast["p_holm"], .05)
        self.assertEqual(PANELS["helpsteer3"]["policies"]["always60"]["action_differs"], 1)


if __name__ == "__main__":
    unittest.main()
