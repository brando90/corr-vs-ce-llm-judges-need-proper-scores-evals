"""Exact, seeded numerical checks for the statements in Certificate.lean."""

from fractions import Fraction
import json
import math
from pathlib import Path
import random
import unittest


HERE = Path(__file__).resolve().parent
SEED = 20270101
CASES = 20_000


def check(name, condition, example):
    if not condition:
        raise AssertionError(f"FAIL {name}, seed={SEED}, counterexample={example!r}")


def excess(groups, cutoff):
    return sum(cap * max(0, gain - cutoff) for cap, gain, _ in groups)


def search():
    """Try arbitrary integer gains, including losses, ties and empty lists."""
    rng = random.Random(SEED)
    group_count = negative = zero = empty = 0
    for case in range(CASES):
        ab, ba, a, b = (rng.randint(-10**18, 10**18) for _ in range(4))
        check("net_pair", ab * (a - b) + ba * (b - a) == (ab - ba) * (a - b), (ab, ba, a, b))
        best = max(a, b)
        check("best_replacement", a - ab <= best - ab, (ab, a, best))

        cutoff = 0 if case % 5 == 0 else rng.randint(-10**18, 10**18)
        negative += cutoff < 0
        zero += cutoff == 0
        groups = []
        for _ in range(rng.randrange(11)):
            cap = rng.randrange(101)
            gain = rng.choice((cutoff, 0, rng.randint(-10**18, 10**18)))
            edits = rng.choice((0, cap, rng.randrange(cap + 1)))
            group = (cap, gain, edits)
            check("group_bound", edits * gain <= cutoff * edits + excess([group], cutoff),
                  (group, cutoff))
            groups.append(group)
        group_count += len(groups)
        empty += not groups
        count = sum(edits for _, _, edits in groups)
        value = sum(edits * gain for _, gain, edits in groups)
        check("cutoff_bound", value <= cutoff * count + excess(groups, cutoff), (groups, cutoff))

        # Only budget_bound requires a nonnegative cutoff. Use both tight and slack budgets.
        budget = count + (rng.randrange(1, 101) if case % 2 else 0)
        c = abs(cutoff)
        check("budget_bound", value <= c * budget + excess(groups, c), (groups, c, budget))

    return [
        f"seed={SEED} integer_cases={CASES} empty_lists={empty}",
        f"cutoffs negative={negative} zero={zero} positive={CASES-negative-zero}",
        f"PASS net_pair: {CASES}",
        f"PASS best_replacement: {CASES}",
        f"PASS group_bound: {group_count}",
        f"PASS cutoff_bound: {CASES}",
        f"PASS budget_bound: {CASES}",
    ]


def wikipedia():
    """Recover the integer certificate from the published aggregate diagnostic."""
    data = json.loads((HERE / "diagnostic.json").read_text(encoding="utf-8"))
    table = data["paired_table"]
    skills = [Fraction(s) for s in data["judge_skills"]]
    scale = math.lcm(*(s.denominator for s in skills))
    units = [int(s * scale) for s in skills]
    observed = sum(n * (units[i] - units[j])
                   for i, row in enumerate(table) for j, n in enumerate(row))
    target = data["panels"] * scale
    order = sorted(range(4), key=units.__getitem__)
    best = order.pop()
    gains = [units[best] - units[i] for i in order]
    caps = [sum(table[i]) for i in order]
    restricted = [sum(table[i]) - table[i][i] for i in order]
    check("certificate inputs",
          scale == 3897945633055603 and caps == [464, 3205, 6316] and restricted == [125, 696, 1011]
          and gains == [35034055745842200, 13959295068245950, 7118158317015200]
          and Fraction(observed, target) == Fraction(data["net_gain"]),
          (scale, caps, restricted, gains, observed))

    moves = [464, 3205, 706]
    groups = list(zip(caps, gains, moves))
    cutoff = gains[-1]
    bound = observed + 4374 * cutoff + excess(groups, cutoff)
    witness = observed + sum(gain * edits for _, gain, edits in groups)
    saved = data["all_panels"]
    check("wikipedia_fewer_fails", bound < target and
          Fraction(bound, target) == Fraction(saved["max_gain_one_fewer_edit"]), bound)
    check("wikipedia_witness", all(0 <= n <= cap for cap, _, n in groups) and
          sum(moves) == 4375 and witness >= target and
          Fraction(witness, target) == Fraction(saved["witness_gain"]), witness)
    restricted_groups = list(zip(restricted, gains, restricted))
    ceiling = observed + excess(restricted_groups, 0)
    check("wikipedia_disagreements_ceiling",
          ceiling == observed + sum(n * gain for n, gain in zip(restricted, gains)) and
          Fraction(ceiling, target) == Fraction(data["original_disagreements_only"]["max_gain_any_budget"]),
          ceiling)
    check("wikipedia_disagreements_cannot_reach_target", ceiling < target, ceiling)
    return [
        f"PASS wikipedia_fewer_fails: {bound} < {target}",
        f"PASS wikipedia_witness: {witness} >= {target}",
        f"PASS wikipedia_disagreements_ceiling: {ceiling}",
        f"PASS wikipedia_disagreements_cannot_reach_target: {ceiling} < {target}",
    ]


def report():
    return "\n".join(search() + wikipedia()) + "\n"


class SwitchCertificateTests(unittest.TestCase):
    def test_saved_check(self):
        self.assertEqual(report(), (HERE / "numerical-check.txt").read_text(encoding="utf-8"))

    def test_budget_bound_can_fail_at_a_negative_cutoff(self):
        # Zero edits and a spare unit of budget with gain = cutoff = -1.
        groups = [(1, -1, 0)]
        self.assertGreater(0, -1 * 1 + excess(groups, -1))


if __name__ == "__main__":
    print(report(), end="")
