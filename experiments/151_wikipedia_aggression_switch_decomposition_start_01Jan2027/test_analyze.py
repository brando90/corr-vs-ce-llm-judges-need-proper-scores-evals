"""Synthetic input checks and exhaustive comparisons with direct assignments."""

import copy
import itertools
import unittest
from fractions import Fraction as F

from analyze import analyze, pair_flows, redistribute


def tiny_tables(size, max_panels):
    for panels in range(1, max_panels + 1):
        for indices in itertools.combinations_with_replacement(range(size ** 2), panels):
            table = [[0] * size for _ in range(size)]
            for index in indices:
                row, col = divmod(index, size)
                table[row][col] += 1
            yield table


def enumerate_frontier(table, skills, disagreements_only):
    """Try every joint assignment, including replacements other than the best judge."""
    panels = [(i, j) for i, row in enumerate(table) for j, n in enumerate(row) for _ in range(n)]
    choices = [([i] if disagreements_only and i == j else range(len(skills))) for i, j in panels]
    frontier = [None] * (len(panels) + 1)
    for picks in itertools.product(*choices):
        changes = sum(pick != i for pick, (i, _) in zip(picks, panels))
        score = sum(skills[pick] - skills[j] for pick, (_, j) in zip(picks, panels)) / len(panels)
        if frontier[changes] is None or score > frontier[changes]:
            frontier[changes] = score
    for budget in range(1, len(frontier)):
        if frontier[budget] is None or frontier[budget - 1] > frontier[budget]:
            frontier[budget] = frontier[budget - 1]
    return frontier


def fixture():
    return {
        "models": ["A", "B", "C", "D"],
        "models_test": {
            model: {"nrps": F(value), "skill": skill}
            for model, value, skill in zip("ABCD", (".125", ".25", ".375", ".5"), (75, 50, 25, 0))
        },
        "constant": F("0.5"),
        "splits": {"test": {"items": 8, "votes": 17}, "validation": {"items": 16}},
        "paired_table": [[3000, 7000, 0, 0], [1000, 9000, 0, 0], [0] * 4, [0] * 4],
        "selection": {
            "nRPS": {"counts": [10000, 10000, 0, 0], "nrps": F(".1875"), "skill": F("62.5")},
            "MSE": {"counts": [4000, 16000, 0, 0], "nrps": F(".225"), "skill": 55},
        },
        "same": 12000, "better": 7000, "worse": 1000,
        "contrast": {"MSE": {"gain": F("7.5"), "simultaneous": [7, 8]},
                     "constant": {"gain": F("62.5")}},
    }


class AggregateTests(unittest.TestCase):
    def test_exact_reconstruction_and_interval_passthrough(self):
        result = analyze(fixture())
        self.assertEqual(result["net_gain"], F("7.5"))
        self.assertEqual(result["gross_gain"], F("8.75"))
        self.assertEqual(result["gross_loss"], F("1.25"))
        self.assertEqual(result["source_simultaneous_interval"], [7, 8])
        self.assertEqual(len(result["pairs"]), 6)
        self.assertEqual(set(result["source_residuals"].values()), {0})

    def test_every_direction_and_tied_skills(self):
        table = [[4, 2, 3], [1, 4, 5], [2, 3, 1]]
        ab, ac, bc = pair_flows(table, [F(0), F(2), F(2)], "ABC")
        self.assertEqual(ab["contribution_b_to_a"], F(-4, 25))
        self.assertEqual(ab["contribution_a_to_b"], F(2, 25))
        self.assertEqual(ab["net_count_b_to_a"], 1)
        self.assertEqual(ab["net_gain"], F(-2, 25))
        self.assertEqual(ac["gross_gain"], F(4, 25))
        self.assertEqual(bc["net_count_b_to_a"], 2)
        self.assertEqual((bc["gross_gain"], bc["gross_loss"]), (0, 0))

    def test_wrong_marginal_rejected(self):
        data = fixture()
        data["selection"]["MSE"]["counts"][0] += 1
        with self.assertRaisesRegex(ValueError, "MSE marginal"):
            analyze(data)

    def test_transpose_rejected(self):
        data = fixture()
        data["paired_table"] = list(map(list, zip(*data["paired_table"])))
        with self.assertRaisesRegex(ValueError, "nRPS marginal"):
            analyze(data)

    def test_bad_matrix_rejected(self):
        for bad in (-1, True, F(3000)):
            with self.subTest(bad=bad):
                data = fixture()
                data["paired_table"][0][0] = bad
                with self.assertRaisesRegex(ValueError, "nonnegative integer table"):
                    analyze(data)

    def test_wrong_panel_total_rejected(self):
        data = fixture()
        data["paired_table"][0][0] += 1
        with self.assertRaisesRegex(ValueError, "expected 20000 panels"):
            analyze(data)

    def test_wrong_disagreement_count_rejected(self):
        data = fixture()
        data["worse"] += 1
        with self.assertRaisesRegex(ValueError, "worse panel count"):
            analyze(data)

    def test_wrong_saved_contrast_rejected(self):
        data = fixture()
        data["contrast"]["MSE"]["gain"] += F("1e-10")
        with self.assertRaisesRegex(ValueError, "MSE contrast"):
            analyze(data)

    def test_zero_constant_rejected(self):
        data = fixture()
        data["constant"] = 0
        with self.assertRaisesRegex(ValueError, "must be positive"):
            analyze(data)


class RedistributionTests(unittest.TestCase):
    def test_witness_preserves_input_and_column_marginal(self):
        table = [[1, 0, 0], [3, 0, 1], [1, 0, 0]]
        original = copy.deepcopy(table)
        result = redistribute(table, [F(4), F(3), F(0)], F(1, 3))
        self.assertEqual(table, original)
        self.assertEqual(result["minimum_edits"], 3)
        self.assertEqual(result["witness_gain"], F(1, 3))
        self.assertEqual(result["max_gain_one_fewer_edit"], F(1, 6))
        self.assertEqual(result["witness_table"], [[4, 0, 0], [1, 0, 1], [0, 0, 0]])

    def test_tied_best_uses_roster_order(self):
        result = redistribute([[0, 0, 0], [0, 0, 0], [0, 0, 2]],
                              [F(2), F(2), F(0)], F(1))
        self.assertEqual(result["minimum_edits"], 1)
        self.assertEqual(result["witness_moves"][0]["to_nrps"], 0)

    def test_two_judge_exhaustive_optima(self):
        self.compare_exhaustive(2, 4, ((0, 0), (0, 1), (2, -1), (-2, 3)), 552)

    def test_three_judge_exhaustive_optima(self):
        self.compare_exhaustive(3, 3, (
            (0, 0, 0), (0, 2, 2), (2, 0, 2), (2, 1, 0), (-2, 5, 0), (0, -1, 4)
        ), 2628)

    def compare_exhaustive(self, size, max_panels, skill_vectors, expected_cases):
        cases = 0
        for table in tiny_tables(size, max_panels):
            for values in skill_vectors:
                skills = tuple(F(v) for v in values)
                for restricted in (False, True):
                    cases += 1
                    frontier = enumerate_frontier(table, skills, restricted)
                    cutoffs = set(frontier) | {value + F(1, 10) for value in frontier}
                    for target in cutoffs:
                        with self.subTest(table=table, skills=skills, restricted=restricted, target=target):
                            result = redistribute(table, skills, target, disagreements_only=restricted)
                            minimum = next((k for k, gain in enumerate(frontier) if gain >= target), None)
                            self.assertEqual(result["minimum_edits"], minimum)
                            self.assertEqual(result["max_gain_any_budget"], frontier[-1])
                            self.assertEqual(result["witness_gain"], frontier[-1 if minimum is None else minimum])
                            self.assertEqual(result["max_gain_one_fewer_edit"],
                                             frontier[minimum - 1] if minimum else None)
        self.assertEqual(cases, expected_cases)
