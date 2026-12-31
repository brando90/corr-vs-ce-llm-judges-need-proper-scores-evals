"""Offline feasibility gate. Reads assignment metadata and aggregate pilot losses."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import random
from statistics import NormalDist, stdev
import sys


SPLITS = ("calibration", "pilot_selection", "pilot_evaluation", "validation", "test")
IDENTITIES = ("item_id", "prompt_family", "rater_pool", "rater_id")
VALIDATION_VOTES = 100
PILOT_DRAWS = 4_000
PILOT_SEED = 15_001
MIN_EFFECTIVE_BLOCKS = 30
MIN_POWER = 0.80
ZERO_SCALE_TOLERANCE = 1e-12
NORMAL = NormalDist()
CRITICAL = NORMAL.inv_cdf(1 - 0.05 / 4)
SCENARIOS = {
    "detect_at_one_point": (1.0, 1.0, 0.0),
    "declare_at_one_point": (1.0, 1.0, 1.0),
    "declare_at_two_points": (2.0, 1.0, 1.0),
    "pilot_plugin": (None, None, 1.0),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def strict_object(value, keys, label):
    check(isinstance(value, dict) and value.keys() == set(keys.split()),
          f"{label}: unexpected or missing fields")


def identifier(value, label):
    check(isinstance(value, str) and 0 < len(value) <= 300 and value == value.strip()
          and not any(ord(char) < 32 for char in value), f"{label}: invalid identifier")
    return value


def positive_int(value):
    return type(value) is int and value > 0


def vector(value, width, maximum, label):
    check(isinstance(value, list) and len(value) == width, f"{label}: wrong vector width")
    check(all(type(x) in (float, int) and 0 <= x <= maximum for x in value),
          f"{label}: values outside allowed range")
    return value


def unique_object(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "JSON contains duplicate keys")
    return result


def read_json(path):
    payload = path.read_bytes()
    return json.loads(payload, object_pairs_hook=unique_object), sha256(payload).hexdigest()


def make_blocks(rows):
    """Use the lexically first family in each prompt-family/rater component as its ID."""
    parent = {row["prompt_family"]: row["prompt_family"] for row in rows}
    first_family = {}

    def root(family):
        while family != parent[family]:
            parent[family] = parent[parent[family]]
            family = parent[family]
        return family

    for row in rows:
        family = row["prompt_family"]
        first = first_family.setdefault(row["rater_id"], family)
        left, right = sorted((root(first), root(family)))
        parent[right] = left
    return dict(sorted(Counter(root(family) for family in parent).items()))


def block_stats(blocks):
    weights = blocks.values()
    total = sum(weights)
    effective = total ** 2 / sum(weight ** 2 for weight in weights) if total else 0.0
    return {"blocks": len(blocks), "effective_blocks": effective,
            "largest_block_families": max(weights, default=0)}


def split_audit(manifest):
    strict_object(manifest, "kind source revision rubric grade_count attestations roster assignments",
                  "manifest")
    check(manifest["kind"] in ("synthetic", "authorized_metadata"), "invalid manifest kind")
    for key in ("source", "revision", "rubric"):
        identifier(manifest[key], key)
    grade_count = manifest["grade_count"]
    check(positive_int(grade_count) and grade_count >= 3, "need at least three ordinal grades")
    attestations = manifest["attestations"]
    strict_object(attestations, "authorized ordinal_answer_quality unexposed canonical_ids independent_blocks",
                  "source attestations")
    check(all(type(value) is bool for value in attestations.values()), "nonboolean source attestation")
    blockers = [f"unverified source attestation: {name}"
                for name, value in sorted(attestations.items()) if not value]

    roster = manifest["roster"]
    check(isinstance(roster, list), "roster must be a list")
    judges = set()
    families = set()
    for member in roster:
        strict_object(member, "judge_id family_id frozen_ref", "roster entry")
        judge = identifier(member["judge_id"], "judge_id")
        check(judge not in judges, "duplicate roster judge")
        judges.add(judge)
        families.add(identifier(member["family_id"], "family_id"))
        identifier(member["frozen_ref"], "frozen_ref")
    if len(families) < 3:
        blockers.append("fewer than three frozen judge families")

    assignments = manifest["assignments"]
    check(isinstance(assignments, list), "assignments must be a list")
    rows = {split: [] for split in SPLITS}
    owners = {key: defaultdict(set) for key in IDENTITIES}
    item_family = defaultdict(set)
    people_pools = defaultdict(set)
    pairs = set()
    for row in assignments:
        strict_object(row, "split item_id prompt_family rater_pool rater_id", "assignment")
        split = row["split"]
        check(isinstance(split, str) and split in rows, "unknown split")
        for name in IDENTITIES:
            owners[name][identifier(row[name], name)].add(split)
        item = row["item_id"]
        rater = row["rater_id"]
        check((item, rater) not in pairs, "duplicate answer/rater assignment")
        pairs.add((item, rater))
        item_family[item].add(row["prompt_family"])
        people_pools[rater].add(row["rater_pool"])
        rows[split].append(row)
    check(all(len(group) == 1 for group in item_family.values()), "answer has multiple prompt families")
    overlap = {key: sum(len(parts) > 1 for parts in owners[key].values()) for key in IDENTITIES}
    for identity, count in overlap.items():
        if count:
            blockers.append(f"{identity} crosses splits ({count})")
    if any(len(pools) > 1 for pools in people_pools.values()):
        blockers.append("canonical rater appears in multiple recruited pools")

    counts = {}
    blocks = {}
    for split, group in rows.items():
        answers = Counter(row["item_id"] for row in group)
        family_count = len({row["prompt_family"] for row in group})
        rater_count = len({row["rater_id"] for row in group})
        counts[split] = {"assignments": len(group), "answers": len(answers),
                         "prompt_families": family_count, "raters": rater_count,
                         "rater_pools": len({row["rater_pool"] for row in group})}
        if split in ("validation", "pilot_selection"):
            if not len(group) == len(answers) == family_count == rater_count:
                blockers.append(f"{split}: require one vote per answer, family and rater")
        elif not answers or min(answers.values()) < 2:
            blockers.append(f"{split}: require two or more distinct raters per answer")
        if split in ("pilot_evaluation", "test"):
            blocks[split] = make_blocks(group)
            summary = block_stats(blocks[split])
            counts[split].update(summary)
            if summary["effective_blocks"] < MIN_EFFECTIVE_BLOCKS:
                blockers.append(f"{split}: fewer than {MIN_EFFECTIVE_BLOCKS} effective blocks")
    if len(rows["validation"]) != VALIDATION_VOTES:
        blockers.append("validation: require exactly 100 shared votes")
    if len(rows["pilot_selection"]) < 2 * VALIDATION_VOTES:
        blockers.append("pilot_selection: require at least 200 vote opportunities")
    pilot_size = counts["pilot_evaluation"]
    test_size = counts["test"]
    if pilot_size["blocks"] and test_size["blocks"]:
        pilot_fraction = pilot_size["effective_blocks"] / pilot_size["blocks"]
        test_fraction = test_size["effective_blocks"] / test_size["blocks"]
        if test_fraction + 1e-12 < pilot_fraction:
            blockers.append("test: effective-block fraction below pilot evaluation")
    return {"split_counts": counts, "cross_split_overlap": overlap, "blockers": blockers}, blocks


def score_forecast(probabilities, grade):
    """Individual-vote nRPS and expected-grade MSE. Used in synthetic replay."""
    check(isinstance(probabilities, list) and len(probabilities) >= 3, "invalid forecast width")
    width = len(probabilities)
    vector(probabilities, width, 1, "forecast")
    check(math.isclose(math.fsum(probabilities), 1, rel_tol=0, abs_tol=1e-10),
          "forecast probabilities must sum to one")
    check(type(grade) is int and 0 <= grade < width, "grade outside ordinal scale")
    cumulative, squared = 0.0, 0.0
    for threshold, probability in enumerate(probabilities[:-1]):
        cumulative += probability
        squared += (cumulative - (grade <= threshold)) ** 2
    mean = math.fsum(grade_index * p for grade_index, p in enumerate(probabilities))
    return squared / (width - 1), (mean - grade) ** 2


def selection_counts(slot_losses, judge_count, grade_count):
    """Summarize pilot-only paired losses in canonical item order for the receipt."""
    check(len(slot_losses) >= 2 * VALIDATION_VOTES, "too few pilot selection slots")
    check(positive_int(judge_count), "pilot needs a nonempty judge roster")
    check(positive_int(grade_count) and grade_count >= 3, "invalid pilot grade count")
    max_mse = (grade_count - 1) ** 2
    for slot in slot_losses:
        check(isinstance(slot, (tuple, list)) and len(slot) == judge_count,
              "incomplete pilot selection slot")
        for loss in slot:
            check(isinstance(loss, (tuple, list)) and len(loss) == 2, "invalid pilot loss pair")
            rps, mse = loss
            check(type(rps) in (int, float) and 0 <= rps <= 1
                  and type(mse) in (int, float) and 0 <= mse <= max_mse,
                  "pilot selection loss outside score range")
    rng = random.Random(PILOT_SEED)
    counts = [[0] * judge_count for _ in range(judge_count)]
    for _ in range(PILOT_DRAWS):
        totals_rps = [0.0] * judge_count
        totals_mse = [0.0] * judge_count
        for slot in rng.choices(slot_losses, k=VALIDATION_VOTES):
            for judge, (rps, mse) in enumerate(slot):
                totals_rps[judge] += rps
                totals_mse[judge] += mse
        proper = min(range(judge_count), key=totals_rps.__getitem__)
        mean = min(range(judge_count), key=totals_mse.__getitem__)
        counts[proper][mean] += 1
    return counts


def pilot_check(receipt, manifest, manifest_digest, blocks):
    strict_object(receipt, "kind manifest_sha256 receipt_id calibration_split calibration_ref "
                  "complete_panel paired_selection_votes selection_draws selection_seed "
                  "selection_counts evaluation_blocks", "pilot receipt")
    check(receipt["kind"] == manifest["kind"], "pilot and manifest kinds differ")
    check(receipt["manifest_sha256"] == manifest_digest, "pilot is bound to a different manifest")
    identifier(receipt["receipt_id"], "receipt_id")
    identifier(receipt["calibration_ref"], "calibration_ref")
    check(receipt["calibration_split"] == "calibration", "pilot calibration split must be calibration")
    check(receipt["complete_panel"] is True, "pilot forecast or calibration failures remain")
    check(type(receipt["paired_selection_votes"]) is int
          and receipt["paired_selection_votes"] == VALIDATION_VOTES
          and type(receipt["selection_draws"]) is int and receipt["selection_draws"] == PILOT_DRAWS
          and type(receipt["selection_seed"]) is int and receipt["selection_seed"] == PILOT_SEED,
          "pilot selection recipe mismatch")
    judges = manifest["roster"]
    n = len(judges)
    counts = receipt["selection_counts"]
    check(isinstance(counts, list) and len(counts) == n, "pilot selection matrix has wrong height")
    for row in counts:
        vector(row, n, PILOT_DRAWS, "pilot selection matrix")
        check(all(type(cell) is int for cell in row), "pilot selection counts must be integers")
    check(sum(map(sum, counts)) == PILOT_DRAWS, "pilot selection counts do not sum to registered draws")
    losses = receipt["evaluation_blocks"]
    check(isinstance(losses, dict) and losses.keys() == blocks.keys(),
          "pilot evaluation blocks do not match manifest")
    losses = [vector(losses[key], n + 1, size, "pilot block losses") for key, size in blocks.items()]
    totals = [math.fsum(column) for column in zip(*losses)]
    constant = totals[-1]
    check(constant > 0, "pilot constant has zero risk")
    skills = [100 * (constant - judge) / constant for judge in totals[:-1]]
    families = {judge["family_id"] for judge, skill in zip(judges, skills) if skill > 0}
    return counts, losses, skills, len(families), constant / sum(blocks.values())


def ratio_moments(losses, comparison, proper):
    """Point gain and block-scale standard errors, including denominator variation."""
    differences = [row[comparison] - row[proper] for row in losses]
    constants = [row[-1] for row in losses]
    total_constant = math.fsum(constants)
    ratio = math.fsum(differences) / total_constant
    influence = [diff - ratio * constant for diff, constant in zip(differences, constants)]
    scale = 100 * stdev(influence) / (total_constant / len(losses))
    return 100 * ratio, scale


def marginal_power(effect, scale, blocks, margin):
    if scale <= ZERO_SCALE_TOLERANCE:
        return 0.0, 1.0
    stderr = scale / math.sqrt(blocks)
    cutoff = max(CRITICAL * stderr, margin)
    value = NORMAL.cdf((effect - cutoff) / stderr)
    return value, value


def pair_moments(counts, losses):
    pairs = []
    for proper, votes in enumerate(counts):
        for mean, count in enumerate(votes):
            if proper != mean and count:
                pairs.append((count / PILOT_DRAWS, ratio_moments(losses, mean, proper),
                              ratio_moments(losses, -1, proper)))
    return pairs


def power_bounds(pairs, blocks, scenario):
    mse_effect, constant_effect, margin = SCENARIOS[scenario]
    lower, upper = 0.0, 0.0
    for weight, (pilot_mse, mse_scale), (pilot_constant, constant_scale) in pairs:
        mse = marginal_power(pilot_mse if mse_effect is None else mse_effect, mse_scale, blocks, margin)
        constant = marginal_power(pilot_constant if constant_effect is None else constant_effect,
                                  constant_scale, blocks, 0)
        lower += weight * max(0.0, mse[0] + constant[0] - 1)
        upper += weight * min(mse[1], constant[1])
    return {"lower": lower, "upper": upper}


def power_gate(pairs, blocks):
    scenarios = {key: power_bounds(pairs, blocks, key) for key in SCENARIOS}
    passed = all(scenarios[key]["lower"] >= MIN_POWER
                 for key in ("detect_at_one_point", "declare_at_two_points"))
    return {"planned_test_blocks": blocks, "disagreement_ceiling": math.fsum(p[0] for p in pairs),
            "scenarios": scenarios, "passed": passed}


def evaluate(manifest, digest, pilot_path):
    report, blocks = split_audit(manifest)
    report.update(status="BLOCKED", kind=manifest["kind"], manifest_sha256=digest)
    if report["blockers"]:
        return report
    if pilot_path is None:
        report["blockers"].append("missing independent aggregate pilot receipt")
        return report
    pilot, receipt_digest = read_json(pilot_path)
    counts, losses, skills, families, constant = pilot_check(
        pilot, manifest, digest, blocks["pilot_evaluation"]
    )
    report["pilot"] = {"receipt_sha256": receipt_digest, "selection_draws": PILOT_DRAWS,
                       "positive_judge_families": families, "constant_nrps": constant,
                       "judge_skill_points_in_roster_order": skills}
    if families < 3:
        report["blockers"].append("fewer than three calibrated judge families with positive pilot skill")
    report["power"] = power_gate(pair_moments(counts, losses), len(blocks["test"]))
    if not report["power"]["passed"]:
        report["blockers"].append("proposed capacity fails the 80% joint power screen")
    if not report["blockers"]:
        report["status"] = ("SYNTHETIC_PASS" if manifest["kind"] == "synthetic"
                            else "METADATA_AND_POWER_PASS")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, help="label-free assignment metadata JSON")
    parser.add_argument("--pilot", type=Path, help="authorized aggregate pilot JSON")
    args = parser.parse_args(argv)
    if args.pilot and not args.manifest:
        parser.error("--pilot requires --manifest")
    try:
        if args.manifest:
            manifest, digest = read_json(args.manifest)
            report = evaluate(manifest, digest, args.pilot)
        else:
            report, _ = read_json(Path(__file__).with_name("receipts_12-31-2026.json"))
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        print(f"Input rejected: {exc}", file=sys.stderr)
        return 1
    return 2 if report["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    sys.exit(main())
