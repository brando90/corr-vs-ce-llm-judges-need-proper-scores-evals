"""Deterministic implementation checks using synthetic forecasts and slots."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import feasibility as f


HERE = Path(__file__).resolve().parent


def synthetic_manifest():
    manifest = {
        "kind": "synthetic",
        "source": "Synthetic answer slots",
        "revision": "fixture-v1",
        "rubric": "three ordered grades",
        "grade_count": 3,
        "attestations": dict.fromkeys(
            ("authorized", "ordinal_answer_quality", "unexposed", "canonical_ids",
             "independent_blocks"), True
        ),
        "roster": [
            {"judge_id": str(i), "family_id": f"family-{i}", "frozen_ref": f"fixture-{i}"}
            for i in range(3)
        ],
        "assignments": [],
    }
    sizes = (3, 200, 40, 100, 64)
    for split, size in zip(f.SPLITS, sizes):
        raters = 1 if split in ("pilot_selection", "validation") else 2
        for i in range(size):
            for j in range(raters):
                manifest["assignments"].append({
                    "split": split,
                    "item_id": f"{split}-answer-{i}",
                    "prompt_family": f"{split}-family-{i}",
                    "rater_id": f"{split}-rater-{i}-{j}",
                    "rater_pool": split,
                })
    return manifest


def synthetic_receipt(manifest_digest, blocks):
    # Both selectors see the same synthetic grades and the same calibrated forecast vectors.
    forecasts = ([0.05, 0.70, 0.25], [0.40, 0.20, 0.40], [0.10, 0.55, 0.35])
    slot = [f.score_forecast(forecast, 1) for forecast in forecasts]
    matrix = f.selection_counts([slot] * 200, len(forecasts), 3)

    def mean_rps(endpoint_mass):
        p = [endpoint_mass, 1 - 2 * endpoint_mass, endpoint_mass]
        return sum(f.score_forecast(p, grade)[0] for grade in (0, 2)) / 2

    sums = {}
    for i, (block, family_count) in enumerate(blocks.items()):
        shift = ((i % 5) - 2) / 500
        sums[block] = [family_count * mean_rps(mass)
                       for mass in (0.48 + shift, 0.36 - shift, 0.40 + shift, 1 / 3)]
    return {
        "kind": "synthetic", "manifest_sha256": manifest_digest, "receipt_id": "fixture-pilot",
        "calibration_split": "calibration", "calibration_ref": "fixture-calibration",
        "complete_panel": True, "paired_selection_votes": 100, "selection_draws": f.PILOT_DRAWS,
        "selection_seed": f.PILOT_SEED, "selection_counts": matrix, "evaluation_blocks": sums,
    }


class SplitTests(unittest.TestCase):
    def setUp(self):
        self.manifest = synthetic_manifest()

    def test_complete_split(self):
        report, blocks = f.split_audit(self.manifest)
        self.assertEqual(report["blockers"], [])
        self.assertEqual(report["split_counts"]["validation"]["assignments"], 100)
        self.assertEqual(report["cross_split_overlap"], dict.fromkeys(f.IDENTITIES, 0))
        self.assertEqual(len(blocks["test"]), 64)

    def test_family_overlap(self):
        rows = self.manifest["assignments"]
        rows[-2]["prompt_family"] = rows[-1]["prompt_family"] = rows[0]["prompt_family"]
        audit, _ = f.split_audit(self.manifest)
        self.assertEqual(audit["cross_split_overlap"]["prompt_family"], 1)

    def test_canonical_rater_overlap_under_different_pool_names(self):
        rows = self.manifest["assignments"]
        rows[-1]["rater_id"] = rows[0]["rater_id"]
        audit, _ = f.split_audit(self.manifest)
        self.assertEqual(audit["cross_split_overlap"]["rater_id"], 1)

    def test_pool_overlap_even_with_different_ids(self):
        rows = self.manifest["assignments"]
        rows[-1]["rater_pool"] = rows[0]["rater_pool"]
        audit, _ = f.split_audit(self.manifest)
        self.assertEqual(audit["cross_split_overlap"]["rater_pool"], 1)

    def test_duplicate_vote_rejected(self):
        self.manifest["assignments"] += [self.manifest["assignments"][0]]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            f.split_audit(self.manifest)

    def test_unknown_field_rejects_label_bearing_input(self):
        self.manifest["assignments"][0]["grade"] = 2
        with self.assertRaisesRegex(ValueError, "unexpected"):
            f.split_audit(self.manifest)

    def test_one_shared_validation_budget(self):
        self.manifest["assignments"] = [row for row in self.manifest["assignments"]
                                        if row["item_id"] != "validation-answer-0"]
        audit, _ = f.split_audit(self.manifest)
        self.assertIn("validation: require exactly 100 shared votes", audit["blockers"])

    def test_pilot_selection_budget(self):
        self.manifest["assignments"] = [row for row in self.manifest["assignments"]
                                        if row["item_id"] != "pilot_selection-answer-0"]
        audit, _ = f.split_audit(self.manifest)
        self.assertIn("pilot_selection: require at least 200 vote opportunities", audit["blockers"])

    def test_repeated_validation_rater_does_not_count_as_independent(self):
        validation = [row for row in self.manifest["assignments"] if row["split"] == "validation"]
        validation[-1]["rater_id"] = validation[0]["rater_id"]
        audit, _ = f.split_audit(self.manifest)
        self.assertIn("validation: require one vote per answer, family and rater", audit["blockers"])

    def test_single_test_rater_can_link_all_families(self):
        for row in self.manifest["assignments"]:
            if row["split"] == "test" and row["rater_id"].endswith("-0"):
                row["rater_id"] = "test-common"
        audit, _ = f.split_audit(self.manifest)
        self.assertEqual(audit["split_counts"]["test"]["blocks"], 1)
        self.assertIn("test: fewer than 30 effective blocks", audit["blockers"])

    def test_two_distinct_raters_per_test_answer(self):
        self.manifest["assignments"].pop()
        audit, _ = f.split_audit(self.manifest)
        self.assertTrue(any("test: require two" in reason for reason in audit["blockers"]))

    def test_linked_families_are_one_cluster(self):
        rows = [{"prompt_family": family, "rater_id": rater}
                for family, rater in (("c", "r1"), ("b", "r1"), ("b", "r2"), ("a", "r2"),
                                      ("d", "r3"))]
        self.assertEqual(f.make_blocks(rows), {"a": 3, "d": 1})
        self.assertEqual(f.make_blocks(list(reversed(rows))), {"a": 3, "d": 1})
        self.assertAlmostEqual(f.block_stats({"a": 3, "d": 1})["effective_blocks"], 1.6)

    def test_more_concentrated_test_is_blocked(self):
        rows = self.manifest["assignments"]
        rows[-1]["rater_id"] = rows[-3]["rater_id"]
        audit, _ = f.split_audit(self.manifest)
        self.assertIn("test: effective-block fraction below pilot evaluation", audit["blockers"])

    def test_power_refuses_pilot_path_until_split_passes(self):
        self.manifest["attestations"]["unexposed"] = False
        result = f.evaluate(self.manifest, "digest", HERE / "intentionally-nonexistent.json")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("unverified source attestation: unexposed", result["blockers"])


class PilotAndPowerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = synthetic_manifest()
        _, cls.blocks = f.split_audit(cls.manifest)
        cls.manifest_bytes = json.dumps(cls.manifest).encode()
        cls.digest = sha256(cls.manifest_bytes).hexdigest()
        cls.receipt = synthetic_receipt(cls.digest, cls.blocks["pilot_evaluation"])

    def test_forecast_scores_and_signed_order(self):
        self.assertEqual(f.score_forecast([1, 0, 0], 0), (0.0, 0.0))
        self.assertEqual(f.score_forecast([1, 0, 0], 2), (1.0, 4.0))
        self.assertEqual(f.score_forecast([0.5, 0, 0.5], 1), (0.25, 0.0))
        self.assertAlmostEqual(f.score_forecast([0.05, 0.70, 0.25], 1)[0], 0.0325)
        self.assertEqual(self.receipt["selection_counts"][0][1], f.PILOT_DRAWS)

    def test_invalid_forecasts(self):
        for probabilities, grade in (([0.4, 0.5, 0.5], 1), ([0.4, -0.1, 0.7], 1),
                                     ([1, 0, 0], 3), ([float("nan"), 0, 1], 0)):
            with self.subTest(probabilities=probabilities, grade=grade):
                with self.assertRaises(ValueError):
                    f.score_forecast(probabilities, grade)

    def audit_pilot(self, receipt, manifest=None):
        return f.pilot_check(receipt, manifest or self.manifest, self.digest,
                             self.blocks["pilot_evaluation"])

    def test_incomplete_or_invalid_pilot_cannot_choose_missing_judge(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            f.selection_counts([[(0.2, 0.5)]] * 200, 3, 3)
        with self.assertRaisesRegex(ValueError, "outside score range"):
            f.selection_counts([[(0.2, 5.0)] * 3] * 200, 3, 3)

    def test_pilot_counts_competent_distinct_families(self):
        _, _, skills, positive, constant = self.audit_pilot(self.receipt)
        self.assertEqual(positive, 3)
        self.assertTrue(all(skill > 0 for skill in skills))
        self.assertAlmostEqual(constant, 5 / 18)
        manifest = deepcopy(self.manifest)
        manifest["roster"][2]["family_id"] = manifest["roster"][1]["family_id"]
        self.assertEqual(self.audit_pilot(self.receipt, manifest)[3], 2)

    def test_negative_and_tied_skill_do_not_count(self):
        pilot = deepcopy(self.receipt)
        for row in pilot["evaluation_blocks"].values():
            row[1], row[2] = row[-1], row[-1] + 0.1
        self.assertEqual(self.audit_pilot(pilot)[3], 1)

    def test_pilot_requires_exact_manifest(self):
        pilot = deepcopy(self.receipt)
        pilot["manifest_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "different manifest"):
            self.audit_pilot(pilot)

    def test_pilot_kind_and_calibration_partition_must_match(self):
        for key, value, message in (
            ("kind", "authorized_metadata", "kinds differ"),
            ("calibration_split", "pilot_evaluation", "calibration split"),
            ("complete_panel", False, "failures remain"),
            ("paired_selection_votes", 99, "recipe mismatch"),
            ("selection_seed", f.PILOT_SEED + 1, "recipe mismatch"),
        ):
            with self.subTest(key=key):
                pilot = deepcopy(self.receipt)
                pilot[key] = value
                with self.assertRaisesRegex(ValueError, message):
                    self.audit_pilot(pilot)

    def test_pilot_requires_exact_blocks(self):
        pilot = deepcopy(self.receipt)
        removed = pilot["evaluation_blocks"].popitem()
        pilot["evaluation_blocks"]["other-family"] = removed[1]
        with self.assertRaisesRegex(ValueError, "blocks do not match"):
            self.audit_pilot(pilot)

    def test_pilot_counts_cannot_drop_draws(self):
        pilot = deepcopy(self.receipt)
        pilot["selection_counts"][0][1] -= 1
        with self.assertRaisesRegex(ValueError, "do not sum"):
            self.audit_pilot(pilot)

    def test_pilot_requires_positive_constant(self):
        pilot = deepcopy(self.receipt)
        for row in pilot["evaluation_blocks"].values():
            row[-1] = 0
        with self.assertRaisesRegex(ValueError, "zero risk"):
            self.audit_pilot(pilot)

    def test_ratio_variation_includes_constant(self):
        estimate, scale = f.ratio_moments([[0.2, 0.3, 0.25], [0.4, 0.6, 0.5]], 1, 0)
        self.assertAlmostEqual(estimate, 40)
        self.assertAlmostEqual(scale, 0)

    def test_ratio_variation_and_scale_against_manual_calculation(self):
        estimate, scale = f.ratio_moments([[0.2, 0.3, 0.25], [0.4, 0.6, 0.25]], 1, 0)
        self.assertAlmostEqual(estimate, 60)
        self.assertAlmostEqual(scale, 100 * (0.1 / 2 ** 0.5) / 0.25)

    def test_power_bounds_and_increasing_capacity(self):
        pairs = [(1.0, (2.0, 2.0), (2.0, 2.0))]
        self.assertFalse(f.power_gate(pairs, 30)["passed"])
        self.assertTrue(f.power_gate(pairs, 100)["passed"])
        boundary = f.power_bounds(pairs, 4_000, "declare_at_one_point")
        self.assertAlmostEqual(boundary["upper"], 0.5)
        self.assertLessEqual(boundary["lower"], boundary["upper"])

    def test_selection_agreement_caps_joint_power(self):
        pairs = [(0.4, (2.0, 2.0), (2.0, 2.0))]
        result = f.power_gate(pairs, 100_000)
        self.assertFalse(result["passed"])
        self.assertAlmostEqual(result["disagreement_ceiling"], 0.4)
        self.assertLessEqual(result["scenarios"]["detect_at_one_point"]["upper"], 0.4)
        self.assertEqual(f.power_bounds([], 1_000, "detect_at_one_point"), {"lower": 0, "upper": 0})

    def test_zero_variance_cannot_pass_screen(self):
        result = f.power_gate([(1.0, (2, 0), (2, 1))], 10_000)
        self.assertFalse(result["passed"])
        self.assertEqual(result["scenarios"]["detect_at_one_point"]["lower"], 0)

    def test_cli_reports_missing_pilot_then_synthetic_pass(self):
        with tempfile.TemporaryDirectory(dir=HERE) as location:
            manifest = Path(location) / "manifest.json"
            pilot = Path(location) / "pilot.json"
            manifest.write_bytes(self.manifest_bytes)
            pilot.write_text(json.dumps(self.receipt))
            command = [sys.executable, "-B", str(HERE / "feasibility.py"), "--manifest", str(manifest)]
            missing = subprocess.run(command, check=False, capture_output=True, text=True)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("missing independent aggregate pilot receipt", missing.stdout)
            full = subprocess.run(command + ["--pilot", str(pilot)], check=True, capture_output=True)
            repeat = subprocess.run(command + ["--pilot", str(pilot)], check=True, capture_output=True)
            self.assertEqual(full.stdout, repeat.stdout)
            self.assertEqual(json.loads(full.stdout)["status"], "SYNTHETIC_PASS")

    def test_end_to_end_stops_for_incompetent_pilot(self):
        pilot = deepcopy(self.receipt)
        for row in pilot["evaluation_blocks"].values():
            row[2] = row[-1]
        with tempfile.TemporaryDirectory(dir=HERE) as location:
            path = Path(location) / "pilot.json"
            path.write_text(json.dumps(pilot))
            report = f.evaluate(self.manifest, self.digest, path)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["pilot"]["positive_judge_families"], 2)
        self.assertTrue(report["power"]["passed"])

    def test_dated_receipt_cli_blocks(self):
        run = subprocess.run([sys.executable, "-B", str(HERE / "feasibility.py")],
                             check=False, capture_output=True)
        self.assertEqual(run.returncode, 2)
        receipt = json.loads(run.stdout)
        self.assertEqual(receipt["eligible_sources"], 0)
        self.assertEqual(receipt["screened_sources"], len(receipt["screen"]))


if __name__ == "__main__":
    unittest.main()
