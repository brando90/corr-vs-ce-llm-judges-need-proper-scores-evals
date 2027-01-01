"""Reconcile Experiment 149's aggregate choices and solve a fixed-skill counterfactual."""

import argparse
import json
import sys
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import ceil
from pathlib import Path


SOURCE = "b84b1dbd6ed85987dbaf253bc6b695b32f5d3bf3"
PANELS = 20_000
TOLERANCE = Fraction("1e-12")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def agree(reconstructed, recorded, label):
    require(type(recorded) in (int, Fraction), f"{label} must be numeric")
    residual = reconstructed - recorded
    require(abs(residual) <= TOLERANCE, f"{label} differs by {residual}")
    return residual


def risk(value):
    require(type(value) in (int, Fraction) and 0 <= value <= 1,
            "risks must be finite numbers in [0, 1]")
    return Fraction(value)


def margins(table):
    return [sum(row) for row in table], [sum(col) for col in zip(*table)]


def total_contrast(table, skills):
    rows, columns = margins(table)
    return sum((row - col) * skill for row, col, skill in zip(rows, columns, skills))


@dataclass(frozen=True)
class EditGroup:
    row: int
    column: int
    available: int
    improvement: Fraction


def budget_improvement(groups, budget):
    """Maximum total improvement with at most budget edits, in descending gain order."""
    total = Fraction(0)
    for group in groups:
        take = min(group.available, budget)
        total += take * group.improvement
        budget -= take
        if budget == 0:
            break
    return total


def redistribute(table, skills, target, *, disagreements_only=False):
    """Hold each MSE choice fixed and edit only the eligible nRPS choices."""
    _, columns = margins(table)
    panels = sum(columns)
    original = total_contrast(table, skills)
    target_total = target * panels
    best = max(range(len(skills)), key=skills.__getitem__)
    groups = [
        EditGroup(row, col, count, skills[best] - skills[row])
        for row, counts in enumerate(table)
        for col, count in enumerate(counts)
        if count and skills[row] < skills[best] and (row != col or not disagreements_only)
    ]
    groups.sort(key=lambda group: (-group.improvement, group.row, group.column))

    revised = [row.copy() for row in table]
    achieved = original
    moves = []
    for group in groups:
        if achieved >= target_total:
            break
        take = min(group.available, ceil((target_total - achieved) / group.improvement))
        revised[group.row][group.column] -= take
        revised[best][group.column] += take
        achieved += take * group.improvement
        moves.append({
            "from_nrps": group.row, "to_nrps": best, "fixed_mse": group.column,
            "count": take, "available": group.available,
            "improvement_per_panel": group.improvement,
        })

    edits = sum(move["count"] for move in moves)
    capacity = sum(group.available for group in groups)
    maximum = original + budget_improvement(groups, capacity)
    reached = achieved >= target_total
    previous = None
    if reached and edits:
        previous = original + budget_improvement(groups, edits - 1)
        require(previous < target_total, "one fewer edit already reaches the target")
    if not reached:
        require(maximum == achieved < target_total, "infeasibility check failed")
    require(margins(revised)[1] == columns, "an MSE marginal changed")
    require(all(count >= 0 for row in revised for count in row), "edit exceeds cell capacity")
    require(sum(abs(a - b) for old, new in zip(table, revised)
                for a, b in zip(old, new)) == 2 * edits, "edit accounting differs")
    require(total_contrast(revised, skills) == achieved, "revised table has the wrong gain")
    return {
        "target": target,
        "minimum_edits": edits if reached else None,
        "max_gain_one_fewer_edit": previous / panels if previous is not None else None,
        "max_gain_any_budget": maximum / panels,
        "improving_choice_capacity": capacity,
        "witness_gain": achieved / panels,
        "witness_edits": edits,
        "witness_moves": moves,
        "witness_table": revised,
    }


def pair_flows(table, skills, models):
    panels = sum(map(sum, table))
    for a, b in combinations(range(len(models)), 2):
        b_to_a, a_to_b = table[a][b], table[b][a]
        difference = skills[a] - skills[b]
        forward = b_to_a * difference / panels
        reverse = -a_to_b * difference / panels
        net_count = b_to_a - a_to_b
        net = net_count * difference / panels
        require(forward + reverse == net, "directed contributions do not match net flow")
        yield {
            "a": models[a], "b": models[b],
            "count_b_to_a": b_to_a, "count_a_to_b": a_to_b,
            "skill_a_minus_b": difference,
            "contribution_b_to_a": forward, "contribution_a_to_b": reverse,
            "gross_gain": max(forward, 0) + max(reverse, 0),
            "gross_loss": max(-forward, 0) + max(-reverse, 0),
            "net_count_b_to_a": net_count, "net_gain": net,
        }


def analyze(data):
    models = data["models"]
    require(isinstance(models, list) and len(models) == 4
            and all(isinstance(model, str) and model for model in models)
            and len(set(models)) == 4, "expected an ordered roster of four distinct judges")
    require(set(data["models_test"]) == set(models), "test judge skills do not match the roster")

    table = data["paired_table"]
    require(isinstance(table, list) and len(table) == 4 and all(
        isinstance(row, list) and len(row) == 4
        and all(type(count) is int and count >= 0 for count in row)
        for row in table
    ), "expected a 4 by 4 nonnegative integer table")
    rows, columns = margins(table)
    require(sum(rows) == PANELS, f"expected {PANELS} panels")

    constant = risk(data["constant"])
    require(constant > 0, "constant test risk must be positive")
    test = data["models_test"]
    risks = [risk(test[model]["nrps"]) for model in models]
    skills = [100 * (1 - value / constant) for value in risks]
    residuals = {
        f"judge {model} skill": agree(skill, test[model]["skill"], f"{model} skill")
        for model, skill in zip(models, skills)
    }

    rules = {}
    for name, counts in (("nRPS", rows), ("MSE", columns)):
        saved = data["selection"][name]
        require(isinstance(saved["counts"], list)
                and all(type(count) is int for count in saved["counts"])
                and counts == saved["counts"], f"{name} marginal does not match")
        selected_risk = sum(count * value for count, value in zip(counts, risks)) / PANELS
        selected_skill = 100 * (1 - selected_risk / constant)
        residuals[f"{name} risk"] = agree(selected_risk, saved["nrps"], f"{name} risk")
        residuals[f"{name} skill"] = agree(selected_skill, saved["skill"], f"{name} skill")
        rules[name] = {"counts": counts, "risk": selected_risk, "skill": selected_skill}

    same = sum(table[i][i] for i in range(len(models)))
    better = sum(count for i, row in enumerate(table) for j, count in enumerate(row)
                 if skills[i] > skills[j])
    worse = sum(count for i, row in enumerate(table) for j, count in enumerate(row)
                if skills[i] < skills[j])
    tied_switches = PANELS - same - better - worse
    for key, count in (("same", same), ("better", better), ("worse", worse)):
        require(type(data[key]) is int and data[key] == count, f"{key} panel count does not match")

    pairs = list(pair_flows(table, skills, models))
    gross_gain = sum(pair["gross_gain"] for pair in pairs)
    gross_loss = sum(pair["gross_loss"] for pair in pairs)
    net = sum(pair["net_gain"] for pair in pairs)
    require(net == gross_gain - gross_loss == total_contrast(table, skills) / PANELS
            == rules["nRPS"]["skill"] - rules["MSE"]["skill"], "gain reconstruction differs")
    saved_skills = [test[model]["skill"] for model in models]
    saved_skill_net = Fraction(total_contrast(table, saved_skills), PANELS)
    residuals["gain from saved judge skills"] = agree(
        net, saved_skill_net, "gain from saved judge skills"
    )
    contrast = data["contrast"]["MSE"]
    interval = contrast["simultaneous"]
    require(isinstance(interval, list) and len(interval) == 2
            and all(type(endpoint) in (int, Fraction) for endpoint in interval)
            and interval[0] <= interval[1], "invalid source simultaneous interval")
    residuals["MSE contrast"] = agree(net, contrast["gain"], "MSE contrast")
    residuals["constant contrast"] = agree(
        rules["nRPS"]["skill"], data["contrast"]["constant"]["gain"], "constant contrast"
    )
    return {
        "expected_source_commit": SOURCE,
        "rational_encoding": "exact fractions of the source JSON decimals, stored as strings",
        "panels": PANELS,
        "constant_risk": constant,
        "test_comments": data["splits"]["test"]["items"],
        "test_votes": data["splits"]["test"]["votes"],
        "validation_comments": data["splits"]["validation"]["items"],
        "models": models,
        "judge_risks": risks,
        "judge_skills": skills,
        "paired_table": table,
        "selection": rules,
        "same_judge": same,
        "better_nrps": better,
        "worse_nrps": worse,
        "tied_skill_switches": tied_switches,
        "pairs": pairs,
        "gross_gain": gross_gain,
        "gross_loss": gross_loss,
        "net_gain": net,
        "source_gain": contrast["gain"],
        "net_from_saved_judge_skills": saved_skill_net,
        "source_simultaneous_interval": interval,
        "source_residuals": residuals,
        "all_panels": redistribute(table, skills, Fraction(1)),
        "original_disagreements_only": redistribute(table, skills, Fraction(1),
                                                    disagreements_only=True),
    }


def reject_constant(value):
    raise ValueError(f"invalid JSON number {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", nargs="?", type=Path,
                        help="published Experiment 149 results.json (default: standard input)")
    args = parser.parse_args()
    try:
        source = args.results.read_text(encoding="utf-8") if args.results else sys.stdin.read()
        data = json.loads(source, parse_float=Fraction,
                          parse_constant=reject_constant)
        report = analyze(data)
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.exit(1, f"aggregate verification failed: {error}\n")
    print(json.dumps(report, default=str, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
