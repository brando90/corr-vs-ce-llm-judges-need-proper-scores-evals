#!/usr/bin/env python3
"""Build the review-only archive, independently of the full-record archive.

python3 scripts/build_review_supplement.py --paper-dir DIR --out FILE.zip
python3 scripts/build_review_supplement.py --scan FILE.zip
"""
from __future__ import annotations

import argparse
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import tempfile
import zipfile

import build_anonymous_supplement as base
import build_review_edition as edition

NEW = {
    137: "experiments/137_cross_validated_constant_fallback_start_26Dec2026",
    138: "experiments/138_full_text_individual_judges_start_26Dec2026",
    139: "experiments/139_calibrated_fallback_on_weak_open_weight_judges_start_26Dec2026",
    140: "experiments/140_twelve_judge_selection_with_validation_uncertainty_start_26Dec2026",
    141: "experiments/141_separate_acceptance_votes_for_calibrated_judges_start_26Dec2026",
    142: "experiments/142_calibrated_individual_judges_disjoint_replication_start_26Dec2026",
}
MODELS = tuple(f"{i:02}" for i in range(12))
MODELS142 = ("00", "06", "07", "09")
ADD = {
    137: ("PROTOCOL.md", "results137.json", "run137.py", "test137.py"),
    138: ("PROTOCOL.md", "ANALYSIS.md", "prepare.py", "partition.py", "fetch.py", "predict.py",
          "analyze.py", "test_analyze.py", "vote_hashes.json", "lock.json", "scores.json",
          "roster.json", "prep_manifest.json", "replay.py",
          *(f"predictions/{i}.{suffix}" for i in MODELS for suffix in ("json", "jsonl"))),
    139: ("PROTOCOL.md", "run139.py", "results139.json"),
    140: ("PROTOCOL.md", "analyze.py", "test_analyze.py", "scores.json", "lock_receipt.json", "verify_public.py"),
    141: ("PROTOCOL.md", "run141.py", "test141.py", "test_results141.py", "results141.json"),
    142: ("PROTOCOL.md", "prepare142.py", "predict142.py", "analyze142.py", "test142.py", "replay142.py", "verify_stability.py",
          "check_batch.py", "batch_check.json",
          "prep_manifest.json", "roster.json", "lock.json", "scores.json",
          *(f"predictions/{i}.{suffix}" for i in MODELS142 for suffix in ("json", "jsonl"))),
}
FORECASTS = (
    "anthropic__claude-opus-5-5", "anthropic__claude-sonnet-5-5",
    "google__gemini-4-carbon-low", "google__gemini-4-neon-low",
    "openai__gpt-6.2-astra", "openai__gpt-6.3-astra",
)
RED_FLAGS = ["codespec", "code_spec", "code-spec", "exp111", "experiment 111",
             "17 families", "8/8 agreement", "seven archive", "exp131b_oos",
             "/home/", "/private/var/", "docs.google.com/", "drive.google.com/"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def decode(data):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "Duplicate field")
        return dict(pairs)
    obj = json.loads(data, object_pairs_hook=unique)
    json.dumps(obj, allow_nan=False)
    return obj


def check_holm(rows, p_key, value_key, flag_key):
    largest = 0.
    for idx, row in enumerate(sorted(rows, key=lambda r: r["p"])):
        require(0 <= row["p"] <= 1, "Invalid tail probability")
        largest = min(1., max(largest, (len(rows) - idx) * row["p"]))
        require(math.isclose(row[p_key], largest, abs_tol=1e-12) and
                row[flag_key] == (largest < .05 and value_key(row) > 0), "Incorrect Holm decision")


def check_aggregate(value, field=""):
    """The largest permitted arrays are nine-map counts, never item rows."""
    if isinstance(value, dict):
        for key, child in value.items():
            require(key not in {"id", "task_id", "group_id", "item", "items", "records", "label", "labels",
                                "prompt", "response", "summary", "article", "text", "rater_id", "path",
                                "inventory", "inventories", "test_labels", "weights"},
                    "Unexpected item data in fallback aggregate")
            if key in {"votes", "test_votes", "validation_votes"}:
                require(type(child) is int, "Expected an aggregate vote count")
            check_aggregate(child, key)
    elif isinstance(value, list):
        require(len(value) <= 9 and field in {
            "grid", "multi_vote", "single_vote_diagnostic", "modes", "judges", "missing",
            "deployed_by_judge", "deployed_by_map", "ci95", "selected_by_judge",
            "refit_map_counts_by_judge", "selection_ties", "undefined_correlations", "primary", "selectors",
            "selection_ties_60_100", "fold_ties_60_100", "refit_ties_60_100", "selected_by_map", "policies",
        }, "Unexpected array in fallback aggregate")
        for item in value:
            check_aggregate(item, field)
    elif isinstance(value, str):
        require(field in {"multi_vote", "single_vote_diagnostic", "modes", "judges", "primary", "selectors",
                          "target", "policies"}
                or re.fullmatch("[0-9a-f]{64}", value), "Unexpected text in fallback aggregate")


def audit_fallback(d, number):
    """Cross-check from the registered panel definitions, never from the reported family sizes."""
    primary = ["calibrated_proper", "constant", "calibrated_mean_error_fallback",
               "calibrated_spearman_fallback", "calibrated_pearson_fallback"]
    require(d["primary"] == primary and d["target"] == "calibrated_proper_fallback",
            "Changed fallback target or comparators")
    # Items, source groups, judges, individual ratings
    if number == 137:
        sizes = {"humicroedit": (3024, 1031, 7, 15310), "helpsteer2": (480, 20, 5, 1692),
                 "helpsteer3": (480, 80, 6, 1440), "frank": (594, 198, 6, 1782)}
        families = {"primary": list(sizes)}
    else:
        require(number == 139, "Unknown fallback experiment")
        check_aggregate(d)
        sizes = {"xsumfaith": (1494, 396, 7, 4473), "frank": (990, 198, 7, 2970),
                 "arena": (4800, 4800, 7, 4800)}
        families = {"multi_vote": ["xsumfaith", "frank"], "single_vote_diagnostic": ["arena"]}
        require(d["holm_families"] == families, "Changed 139 Holm families")
    require(set(d["panels"]) == set(sizes) and d["draws"] == 2000 and d["votes_per_draw"] == 100
            and d["bootstrap"] == 10000 and d["folds"] == 5, "Incomplete fallback panels or budgets")
    for name, panel in d["panels"].items():
        totals = [panel["test_"+unit]+panel["validation_"+unit] for unit in ("items", "groups", "votes")]
        require((*totals[:2], len(set(panel["judges"])), totals[2]) == sizes[name] and totals[2] == panel["votes"],
                "Inconsistent fallback split totals")
        if number == 139:
            require(panel["single_vote_diagnostic"] == (name == "arena") and panel["missing"] == [0]*7 and
                    set(panel["inputs_sha256"]["forecasts"]) == set(panel["judges"]), "139 roster mismatch")
        policies = panel["policies"]
        reference = policies["constant"]["loss"]["estimate"]
        target = policies["calibrated_proper_fallback"]["loss"]["estimate"]
        require(set(primary) <= set(policies) and reference > 0, "Missing comparison or zero reference")
        for key, row in policies.items():
            require(row["deployed"]+row["fallback"] == 2000, "Inconsistent deployment count")
            loss = row["loss"]["estimate"]
            require(0 <= loss <= 1 and math.isclose(row["skill_sp"]["estimate"], 100*(1-loss/reference),
                    abs_tol=1e-9), "Inconsistent fallback skill")
            if key in primary:
                result = panel["target_gain_sp"][key]
                require(math.isclose(result["estimate"], 100*(loss-target)/reference, abs_tol=1e-9),
                        "Inconsistent fallback paired gain")
    for names in families.values():
        tests = [d["panels"][panel]["target_gain_sp"][key] for panel in names for key in primary]
        check_holm(tests, "p_holm", lambda row: row["estimate"], "positive")


def prediction_rows(blob, n):
    rows = []
    for line in blob.splitlines():
        row = decode(line)
        require(set(row) == {"id", "p", "mass", "tokens"} and re.fullmatch("[0-9a-f]{64}", row["id"]),
                "Unexpected prediction fields or identifier")
        p = row["p"]
        require(isinstance(p, list) and len(p) == 5 and all(type(v) in (int, float) and 0 <= v <= 1 for v in p)
                and abs(sum(p)-1) <= 1e-8 and type(row["mass"]) in (int, float) and 0 <= row["mass"] <= 1+1e-12
                and type(row["tokens"]) is int and row["tokens"] > 0, "Invalid forecast numeric data")
        rows.append(row)
    require(len({r["id"] for r in rows}) == len(rows) == n, "Missing or duplicate prediction")
    return rows


def forecast_hashes(files, lock, roster, item_hash, study):
    """Check forecast identity, context and elicitation summaries directly from all rows."""
    models, n = (MODELS, 600) if study == 138 else (MODELS142, 900)
    first, hashes = None, {}
    require(set(lock["elicitation"]) == set(models), "Wrong forecast roster")
    for i in models:
        raw = files[f"predictions/{i}.jsonl"]
        rows = prediction_rows(raw, n)
        ids = [row["id"] for row in rows]
        require(first is None or ids == first, "Prediction order differs across models")
        first = ids
        hashes[i] = digest(raw)
        meta = decode(files[f"predictions/{i}.json"])
        fields = ("pin model_index prompt_sha256 weights_manifest_sha256 torch transformers python "
                  "device accelerator threads peak_bytes batch template digit_ids context dtype seconds output_sha256")
        require(set(meta) == set(fields.split()) and meta["pin"] == roster[int(i)] and
                meta["model_index"] == int(i) and meta["output_sha256"] == hashes[i]
                and meta["prompt_sha256"] == item_hash and re.fullmatch("[0-9a-f]{64}", meta["weights_manifest_sha256"])
                and len(set(meta["digit_ids"])) == len(meta["digit_ids"]) == 5
                and all(type(x) is int for x in meta["digit_ids"]), "Unexpected forecast metadata")
        summary = {}
        for field in ("tokens", "mass"):
            values = [row[field] for row in rows]
            summary[field] = dict(min=min(values), max=max(values), median=statistics.median(values), n=n)
        require(summary["tokens"]["max"] <= meta["context"], "Forecast beyond recorded context")
        if study == 142:
            require(meta["device"] == "cuda" and meta["dtype"] == "bfloat16" and 0 < meta["batch"] <= 8,
                    "Experiment 142 inference settings differ from protocol")
            del summary["tokens"]["n"]
            summary["mass"]["below_half"] = sum(row["mass"] < .5 for row in rows)
        require(lock["elicitation"][i] == summary, "Inconsistent elicitation summary")
    return hashes


def audit138(files):
    def read(name):
        return decode(files[name])
    manifest, roster = read("prep_manifest.json"), read("roster.json")
    require(manifest["split_sizes"] == {"val": 100, "cal": 100, "test": 400}
            and manifest["prior_prompt_overlap"] == manifest["prior_response_overlap"] == 0,
            "Invalid 138 split manifest")
    require(len(roster) == len({r["id"] for r in roster}) == 12 and all(
        set(r) == {"id", "revision", "architecture", "license_tag"} and
        re.fullmatch("[0-9a-f]{40}", r["revision"]) for r in roster), "Unexpected 138 model roster")
    hashes = read("vote_hashes.json")
    require(set(hashes) == {"val.jsonl", "cal.jsonl", "test.jsonl"}
            and all(re.fullmatch("[0-9a-f]{64}", x) for x in hashes.values()), "Invalid vote digests")
    lock, scores = read("lock.json"), read("scores.json")
    require(set(lock) == {"experiment", "sha256", "seed", "sampled_indices_sha256",
                          "grid", "calibration", "budgets", "elicitation"}
            and set(scores) == {"experiment", "lock_sha256", "test_items", "draws", "seed",
                               "budgets", "primary"}, "Unexpected 138 report fields")
    expected = {k: digest(files[k]) for k in ("analyze.py", "roster.json", "prep_manifest.json", "vote_hashes.json")}
    expected.update({"items.jsonl": manifest["output_sha256"]["items.jsonl"], "vote_files": hashes,
                     "combined_votes": manifest["output_sha256"]["votes.jsonl"], "forecasts": {}})
    expected["forecasts"] = forecast_hashes(files, lock, roster, expected["items.jsonl"], 138)
    require(lock["sha256"] == expected and scores["lock_sha256"] == digest(files["lock.json"]),
            "Source, forecast or lock digest mismatch")
    require(lock["experiment"] == scores["experiment"] == 138 and lock["seed"] == scores["seed"]
            and scores["test_items"] == 400 and scores["draws"] == 10000 and
            set(lock["budgets"]) == set(scores["budgets"]) == {"100x1", "50x2"}, "Invalid 138 design")
    for budget in lock["budgets"]:
        pairs = lock["budgets"][budget]["pairs"]
        require(set(pairs) == set(map(str, range(6))), "Incomplete 138 model pairs")
        for k, pair in pairs.items():
            j = int(k)*2
            require(pair["roster"] == list(MODELS[j:j+2]) and
                    set(pair["selected"].values()) <= set(pair["roster"]), "Invalid selected model")
        for mode in ("raw", "recalibrated"):
            report = scores["budgets"][budget][mode]
            require(set(report["pairs"]) == set(pairs), "Incomplete 138 scored roster")
            pooled = report["all_pairs"]
            for method, record in pooled["policies"].items():
                value = sum(p["policies"][method]["rps"]["value"] for p in report["pairs"].values())/6
                require(0 <= value <= 1 and math.isclose(value, record["rps"]["value"], abs_tol=1e-12),
                        "Invalid pooled 138 risk")
    raw = scores["budgets"]["100x1"]["raw"]["all_pairs"]
    require(set(scores["primary"]) == {k+"_minus_rps" for k in ("spearman", "pearson", "mse", "constant")},
            "Incomplete 138 primary tests")
    for k, row in scores["primary"].items():
        left = k.split("_minus_")[0]
        risks = {s: r["rps"]["value"] for s, r in raw["policies"].items()}
        delta = risks[left] - risks["rps"]
        require(row["rps"] == raw["paired"][k]["rps"] and math.isclose(delta, row["rps"]["value"], abs_tol=1e-12)
                and math.isclose(100*delta/risks["constant"], row["rps_points"]["value"], abs_tol=1e-9),
                "Inconsistent 138 primary contrast")
    check_holm(list(scores["primary"].values()), "holm_p", lambda r: r["rps"]["value"], "positive_support")


RULES140 = ("rps", "spearman", "pearson", "mse")
DRAWS140 = (("fixed", "fixed_draw_descriptive", 2000), ("joint", "joint_stability", 10000))


def receipt140(data):
    """Recount the locked actions. Keep the 12,000 validation histograms outside the release."""
    lock = decode(data)
    require(lock["experiment"] == 140 and lock["seed"] == 202612260140
            and tuple(lock["candidate_order"]) == MODELS and tuple(lock["selector_order"]) == RULES140,
            "Unexpected experiment 140 decision design")
    receipt = dict(lock_sha256=digest(data), sha256=lock["sha256"])
    for key, _, n in DRAWS140:
        block = lock[key]
        hist, picks, gates = (block[k] for k in ("constant_counts", "chosen", "use_constant"))
        require(block["draws"] == len(hist) == len(picks) == len(gates) == n
                and all(len(row) == 5 and all(type(x) is int and x >= 0 for x in row) and sum(row) == 100
                        for row in hist)
                and all(len(row) == 4 and all(type(x) is int and 0 <= x < 12 for x in row) for row in picks)
                and all(len(row) == 4 and all(type(x) is bool for x in row) for row in gates),
                "Invalid experiment 140 lock rows")
        receipt[key] = {}
        for j, selected in enumerate(zip(*picks)):
            receipt[key][RULES140[j]] = dict(counts_by_model=[selected.count(i) for i in range(12)],
                                              fallback_fraction=sum(row[j] for row in gates)/n)
    return (json.dumps(receipt, indent=2, sort_keys=True)+"\n").encode()


def audit140(files, pins):
    scores, receipt = (decode(files[n]) for n in ("scores.json", "lock_receipt.json"))
    reject_private(scores)
    require(set(scores) == {"conditional", "draw_sha256", "experiment", "fixed_draw_descriptive",
                            "human_pass_rate", "joint_stability", "lock_sha256", "n_test", "primary",
                            "seed", "test_resamples"} and scores["experiment"] == 140
            and scores["seed"] == 202612260140 and scores["n_test"] == 400
            and scores["test_resamples"] == 10000, "Unexpected experiment 140 design")
    expected = dict(study138={k: pins[k] for k in ("analyze.py", "prep_manifest.json", "vote_hashes.json",
                                                  "roster.json")}, analysis140=digest(files["analyze.py"]),
                    items=pins["items.jsonl"], votes=pins["vote_files"], forecasts=pins["forecasts"])
    require(set(receipt) == {"lock_sha256", "sha256", "fixed", "joint"} and receipt["sha256"] == expected
            and re.fullmatch("[0-9a-f]{64}", scores["lock_sha256"])
            and scores["lock_sha256"] == receipt["lock_sha256"], "Inconsistent experiment 140 fingerprints")
    for key, section, n in DRAWS140:
        report = scores[section]
        require(report["draws"] == n and report["choices"] == receipt[key]
                and set(receipt[key]) == set(RULES140), "Incorrect experiment 140 selection counts")
        for row in receipt[key].values():
            counts = row["counts_by_model"]
            require(set(row) == {"counts_by_model", "fallback_fraction"} and len(counts) == 12
                    and all(type(x) is int and x >= 0 for x in counts) and sum(counts) == n
                    and 0 <= row["fallback_fraction"] <= 1, "Invalid experiment 140 aggregate")
    pairs = (("spearman", "rps"), ("pearson", "rps"), ("mse", "rps"),
             ("constant", "rps"), ("rps", "gated_rps"), ("constant", "gated_rps"))
    tests, report = scores["primary"], scores["conditional"]
    risks = {name: row["rps"]["value"] for name, row in report["policies"].items()}
    require(len(tests) == 6 and risks["constant"] > 0 and all(0 <= x <= 1 for x in risks.values()),
            "Invalid experiment 140 conditional risks")
    for left, right in pairs:
        key = left+"_minus_"+right
        row, delta = tests[key], risks[left]-risks[right]
        require(all(row[k] == report["paired"][key][k] for k in ("rps", "rps_points"))
                and math.isclose(delta, row["rps"]["value"], abs_tol=1e-12)
                and math.isclose(100*delta/risks["constant"], row["rps_points"]["value"], abs_tol=1e-9)
                and row["negative_support"] == (row["holm_p"] < .05 and row["rps"]["value"] < 0),
                "Inconsistent experiment 140 primary contrast")
    check_holm(list(tests.values()), "holm_p", lambda r: r["rps"]["value"], "positive_support")


def audit141(report, priors):
    check_aggregate(report)
    names = {"humicroedit": (137, 94), "helpsteer2": (137, 112), "helpsteer3": (137, 117),
             "frank_frontier": (137, 113), "xsumfaith": (139, 100), "frank_open": (139, 109)}
    policies = ["separate60_40", "reuse100", "constant100", "always60"]
    require(set(report) == {"config", "holm_tests", "panels"} and report["holm_tests"] == 18
            and set(report["panels"]) == set(names) and report["config"] == dict(
                seed=20261241, split_seed=20261231, draws=2000, bootstrap=10000, choice_votes=60,
                acceptance_votes=40, policies=policies), "Unexpected experiment 141 design")
    tests = []
    for name, (prior, source) in names.items():
        row = report["panels"][name]
        original = priors[prior]["panels"]["frank" if source in (109, 113) else name]
        require(row["source"] == source and all(row[k] == original[k] for k in (
            "judges", "missing", "threshold", "validation_groups", "test_groups", "validation_items",
            "test_items", "validation_votes", "test_votes")) and row["inputs_sha256"] == {
                k: original["inputs_sha256"][k] for k in ("forecasts", "counts", "validation_mask")},
                "Mismatched experiment 141 roster, split or inputs")
        results, gains = row["policies"], row["target_gain_sp"]
        require(set(results) == set(policies) and set(gains) == set(policies[1:]),
                "Missing experiment 141 comparison")
        target = results[policies[0]]["loss"]["estimate"]
        ref = results["constant100"]["loss"]["estimate"]
        for key, summary in results.items():
            risk = summary["loss"]["estimate"]
            require(summary["deployed"]+summary["fallback"] == 2000 and 0 < risk <= 1 and ref > 0
                    and math.isclose(summary["skill_sp"]["estimate"], 100*(1-risk/ref), abs_tol=1e-9),
                    "Inconsistent experiment 141 risk or deployment")
            if key != policies[0]:
                require(math.isclose(gains[key]["estimate"], 100*(risk-target)/ref, abs_tol=1e-9),
                        "Incorrect experiment 141 contrast")
                tests.append(gains[key])
    check_holm(tests, "p_holm", lambda row: row["estimate"], "positive")


def compact_batch142(data, predictions):
    """Verify the sensitivity sample and publish only one summary per judge."""
    records = decode(data)
    require(len(records) == 4 and {r["model"] for r in records} == set(MODELS142),
            "Incomplete batch check roster")
    output = []
    for record in sorted(records, key=lambda r: r["model"]):
        model = record["model"]
        rows = record.pop("rows")
        raw = predictions[f"predictions/{model}.jsonl"]
        tokens = [decode(row)["tokens"] for row in raw.splitlines()]
        expected = sorted(set(range(0, 900, 45)) | {tokens.index(max(tokens))})
        require([r["row"] for r in rows] == expected and len(rows) == record["n"]
                and record["input_digest"] == digest(raw), "Invalid batch check inputs or rows")
        require(all(set(r) == {"row", "argmax_change", "tvd", "max_abs", "mass_abs"}
                    and type(r["argmax_change"]) is bool and 0 <= r["mass_abs"] <= 1
                    and 0 <= r["max_abs"] <= r["tvd"] + 1e-12 <= 1+2e-12 for r in rows)
                and record["argmax_changes"] == sum(r["argmax_change"] for r in rows)
                and record["median_tvd"] == statistics.median(r["tvd"] for r in rows)
                and record["max_tvd"] == max(r["tvd"] for r in rows)
                and record["max_abs"] == max(r["max_abs"] for r in rows),
                "Inconsistent batch check summary")
        output.append(record)
    return (json.dumps(output, indent=2, sort_keys=True)+"\n").encode()


def audit142(files, previous):
    """Bind the four prediction streams to their earlier roster and both locked arms."""
    manifest, lock, scores = (decode(files[k]) for k in ("prep_manifest.json", "lock.json", "scores.json"))
    roster, models = decode(files["roster.json"]), set(MODELS142)
    require(roster == decode(previous["roster.json"]) and manifest["experiment"] == 142
            and manifest["earlier_manifest_sha256"] == digest(previous["prep_manifest.json"])
            and manifest["unique_prompts"] == manifest["unique_responses"] == 900
            and manifest["prior_prompt_overlap"] == manifest["prior_answer_overlap"] == 0
            and manifest["limit_bytes"] == 3000 and manifest["eligible"] >= 900,
            "Inconsistent experiment 142 manifest or roster")
    pins = manifest["output_sha256"]
    require(set(pins) == {"items.jsonl", "dev.jsonl", "test.jsonl"}
            and all(re.fullmatch("[a-f0-9]{64}", h) for h in pins.values()), "Invalid experiment 142 pins")
    expected = {k: digest(files[k]) for k in ("analyze142.py", "prepare142.py", "predict142.py",
                                               "prep_manifest.json", "roster.json")}
    expected.update(files=pins, forecasts=forecast_hashes(files, lock, roster, pins["items.jsonl"], 142))
    for i in MODELS142:
        metadata = f"predictions/{i}.json"
        current, prior = decode(files[metadata]), decode(previous[metadata])
        require(all(current[key] == prior[key] for key in (
            "pin", "weights_manifest_sha256", "torch", "transformers", "digit_ids", "template", "context", "dtype")),
                "Experiment 142 model, software or tokenization changed")
    batch = decode(files["batch_check.json"])
    require(tuple(row["model"] for row in batch) == MODELS142 and all(
        set(row) == {"model", "n", "saved_batch", "argmax_changes", "median_tvd", "max_tvd", "max_abs",
                     "input_digest"} and row["n"] in (20, 21) and 0 <= row["argmax_changes"] <= row["n"]
        and 0 <= row["median_tvd"] <= row["max_tvd"] <= 1+1e-12 and 0 <= row["max_abs"] <= row["max_tvd"]+1e-12
        and row["input_digest"] == expected["forecasts"][row["model"]]
        and row["saved_batch"] == decode(files["predictions/"+row["model"]+".json"])["batch"] for row in batch),
        "Invalid experiment 142 batch check")
    require(lock["sha256"] == expected and scores["lock_sha256"] == digest(files["lock.json"]),
            "Experiment 142 source, forecast or decision digest mismatch")
    require(set(lock) == {"experiment", "sha256", "seed", "sampled_indices_sha256", "model_order",
                          "elicitation", "digit_mass_gate_pass", "arms"}
            and set(scores) == {"experiment", "lock_sha256", "test_items", "test_votes", "draws", "seed",
                                "arms", "human_pass_rate_percent", "digit_mass_gate_pass", "gain_over_constant",
                                "usable_deployment_support", "primary", "policies", "arm_B_minus_A", "stability"}
            and scores["experiment"] == lock["experiment"] == 142 and tuple(lock["model_order"]) == MODELS142
            and lock["seed"] == scores["seed"] == 202612260142 and scores["test_items"] == 500
            and type(scores["test_votes"]) is int and scores["test_votes"] >= 1000 and scores["draws"] == 10000
            and scores["stability"]["draws"] == 2000 and set(lock["arms"]) == set(scores["arms"]) == {"A", "B"},
            "Invalid experiment 142 design")
    mass = all(lock["elicitation"][i]["mass"]["median"] >= .8 for i in models)
    require(lock["digit_mass_gate_pass"] == scores["digit_mass_gate_pass"] == mass,
            "Experiment 142 digit-mass decision mismatch")
    rules = {"rps", "pearson", "spearman", "mse"}
    for arm, decision in lock["arms"].items():
        report = scores["arms"][arm]
        require(decision["selected"] == report["selected"] and set(decision["selected"]) == rules
                and set(report["judges"]) == set(decision["calibration"]) == models
                and all(sum(r["bin_sizes"]) == 100 for r in decision["calibration"].values()),
                "Inconsistent experiment 142 calibration or selection")
        for rule, chosen in decision["selected"].items():
            sign = -1 if rule in ("pearson", "spearman") else 1
            losses = [math.inf if x is None else sign*x for x in decision["validation"][rule]]
            best = next(i for i,x in enumerate(losses) if x <= min(losses)+1e-12)
            counts = scores["stability"]["arms"][arm][rule]["choices"]
            require(len(losses) == 4 and MODELS142[best] == chosen and set(counts) == models
                    and sum(counts.values()) == 2000 and report["policies"][rule] == report["judges"][chosen],
                    "Inconsistent experiment 142 selected policy")
    risks = {}
    require(set(scores["policies"]) == rules | {"constant"} and len(scores["primary"]) == 4,
            "Missing experiment 142 policy")
    for rule, result in scores["policies"].items():
        a, b = (scores["arms"][k]["policies"][rule]["rps"]["value"] for k in ("A", "B"))
        risks[rule] = result["rps"]["value"]
        require(0 <= a <= 1 and 0 <= b <= 1 and math.isclose((a+b)/2, risks[rule], abs_tol=1e-12)
                and math.isclose(b-a, scores["arm_B_minus_A"][rule]["rps"]["value"], abs_tol=1e-12),
                "Inconsistent experiment 142 arm risks")
    for key in ("constant", "pearson", "spearman", "mse"):
        row = scores["primary"][key+"_minus_rps"]
        delta = risks[key]-risks["rps"]
        require(risks["constant"] > 0 and math.isclose(delta, row["rps"]["value"], abs_tol=1e-12)
                and math.isclose(100*delta/risks["constant"], row["rps_points"]["value"], abs_tol=1e-9)
                and row["negative_support"] == (row["holm_p"] < .05 and delta < 0)
                and row["material_advantage"] == (row["positive_support"] and row["rps_points"]["ci95"][0] > 1),
                "Inconsistent experiment 142 contrast or support")
    check_holm(list(scores["primary"].values()), "holm_p", lambda row: row["rps"]["value"], "positive_support")
    support = scores["primary"]["constant_minus_rps"]["positive_support"]
    require(scores["gain_over_constant"] == support and scores["usable_deployment_support"] == (support and mass),
            "Inconsistent experiment 142 deployment claim")


def retained(name):
    if name.startswith(("experiments/exp111/", "experiments/exp126/", "experiments/exp128/")):
        return False
    if name.startswith("experiments/exp101/"):
        return Path(name).name in {"meta_analysis_16sets.json", "meta_analysis_18sets_sensitivity.json"}
    if name.startswith("experiments/exp131/"):
        return "/lean/" in name or Path(name).name in {
            "numerical_check_131.py", "lean_check_131_report.json", "numerical_check_131.json"}
    return True


def sanitize(path, data):
    data = base._sanitize_bytes(path, data)
    if path.endswith(".md"):
        data = re.sub(rb"(?im)^\*\*Doc link:?\*\*[^\n]*\n\n?", b"", data)
        require(b"**doc link" not in data.lower(), "Unrecognized project document link")
        for n, folder in NEW.items():
            data = data.replace(("../"+Path(folder).name+"/").encode(), f"../exp{n}/".encode())
    if path == NEW[139]+"/PROTOCOL.md":
        data = data.replace(b"the [README](README.md)", b"[the input checks](run139.py)")
    if path.endswith("exp115b_synthesis.json"):
        d = decode(data)
        rows = d["audit_a_dispersion"]
        d["audit_a_dispersion"] = [r for r in rows if r["dataset"] != "codespec_s45_all11"]
        require(len(rows) == 7 and len(d["audit_a_dispersion"]) == 6, "Unexpected dispersion pools")
        data = (json.dumps(d, indent=2, allow_nan=False)+"\n").encode()
    if path.endswith("run_exp116_prospective_diagnostic.py"):
        data = re.sub(rb"(?m)^  - Exp 111 .*?\n", b"", data)
    return data


def readme(members):
    text = base._readme_bytes(list(members)).decode().replace("through 149.", "through 149 (review edition).")
    text = edition.once(text, r"^- Experiment 111 .*\n")
    text = edition.once(text, r"from this archive\. For example, run_exp131\.py [\s\S]*?those results\.",
                        "from this archive. Those scripts document the methods for inspection.")
    text = edition.literal(text, "## Adapted data in Experiment 94", """## Experiments 137 and 138

Set FRANK_RAW_DIR as for Experiment 134 before testing or rerunning all four
panels. From experiments/exp137 run python3 -m pytest -q test137.py and then
python3 run137.py. Without FRANK, use python3 -m pytest -q test137.py -k 'not 113'
for the remaining checks.

Experiment 138 includes the recorded probabilities for 12 judges on 600 items,
an aggregate decision record, source hashes and aggregate scores. It omits all
source text, individual votes and model weights. The test suite uses synthetic
inputs. To reproduce the analysis with the archived forecasts, obtain NVIDIA's
[HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2/tree/990b2711a36180dd19d9c94b8627844866f8982a)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (Wang and colleagues,
2024). These studies subset and resplit the data, preserving individual ratings.
Point HS2_SOURCE at the files named in prepare.py. Run from experiments/exp138 with Python,
NumPy, SciPy and pytest. Store raw inputs and reconstructed labels outside the archive.

    python3 -m pytest -q test_analyze.py
    DATA=$(mktemp -d)
    python3 prepare.py --source "$HS2_SOURCE" --out "$DATA"
    python3 partition.py "$DATA"
    cmp "$DATA/vote_hashes.json" vote_hashes.json
    python3 analyze.py lock --data "$DATA" --pred predictions --out "$DATA/replay"
    cmp "$DATA/replay/lock.json" lock.json
    python3 analyze.py score --data "$DATA" --pred predictions --out "$DATA/replay"
    python3 replay.py --data "$DATA" --pred predictions --out .

Compare primary contrasts in "$DATA/replay/scores.json" with scores.json.
The scoring step rebuilds the lock and verifies its digest before reading test
votes. The independent replay.py checks the archived scores directly against the
external votes and the archived forecasts. Neither step downloads or runs models.
The optional fetch.py and predict.py
document generation with pinned third-party models under their respective terms.

## Experiment 139

The archive includes the protocol, analysis script and aggregate results.
The script uses the Experiment 137 selection routines. Its historical input
records, per-item forecasts and status files are access restricted and omitted,
so this experiment cannot be rerun from the archive alone. The ten XSumFaith
and FRANK comparisons share a Holm correction. The five single-vote Arena
comparisons form a separate diagnostic family.

## Experiment 140

Use the same external DATA directory and the same twelve forecasts as for
Experiment 138. From experiments/exp140 use Python 3.11 and NumPy 2.2.6.
The archive includes a lock receipt with file hashes and aggregate selections.
Keep the regenerated lock, including all per-draw validation vote counts, outside
the archive. The registration step in the protocol applied to the original run.
For replay, compare the regenerated checksum before scoring.

    python3 -m pytest -q test_analyze.py
    OUT=$(mktemp -d)
    PRED=../exp138/predictions
    python3 analyze.py lock --data "$DATA" --pred "$PRED" --out "$OUT"
    python3 - "$OUT/lock.json" <<'PY'
    import hashlib, json, pathlib, sys
    receipt = json.loads(pathlib.Path("lock_receipt.json").read_bytes())
    assert hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() == receipt["lock_sha256"]
    PY
    python3 analyze.py score --data "$DATA" --pred "$PRED" --out "$OUT"

Compare the six primary contrasts in "$OUT/scores.json" with scores.json.
The joint validation and test resampling results are descriptive. Floating-point
loss digests can vary across numerical environments.

For an additional check of the published scores against the regenerated lock,
run the audit in an external directory with copies of the required inputs.

    CHECK=$(mktemp -d)
    cp -R ../exp138 "$CHECK/exp138"
    mkdir "$CHECK/exp140"
    cp analyze.py verify_public.py scores.json "$OUT/lock.json" "$CHECK/exp140/"
    python3 "$CHECK/exp140/verify_public.py"

## Experiment 141

From experiments/exp141, test the selection code on synthetic data and verify
the six-panel aggregates. Then reproduce the four panels from Experiment 137
using the same FRANK_RAW_DIR and a fresh output path.

    python3 -m pytest -q test141.py test_results141.py
    REPLAY=$(mktemp -d)
    python3 run141.py local --frank-dir "$FRANK_RAW_DIR" --output "$REPLAY/local.json"

Compare local panel losses, unadjusted tails and counts with results141.json.
The other two panels require Experiment 139's restricted inputs. The remote
and join commands are documented by run141.py --help. The single Holm family
covers all 18 contrasts after joining. The aggregate tests check this family
without needing the restricted records.

## Experiment 142

Use the same HelpSteer2 source and license as for Experiment 138. Preparation
reconstructs the earlier sample and excludes its prompts and responses. The
four forecast files use hashed item keys to reproduce the registered joins.
All item text, votes and model weights stay external. Run from experiments/exp142
with Python 3.11, NumPy 2.2.6, SciPy and pytest. Use a fresh directory outside the archive.

    python3 -m pytest -q test142.py
    WORK=$(mktemp -d)
    DATA142="$WORK/data"
    python3 prepare142.py --source "$HS2_SOURCE" --out "$DATA142"
    python3 analyze142.py lock --data "$DATA142" --pred predictions --out "$DATA142/replay"
    cmp "$DATA142/replay/lock.json" lock.json
    python3 analyze142.py score --data "$DATA142" --pred predictions --out "$DATA142/replay"
    python3 replay142.py --data "$DATA142"
    python3 verify_stability.py --data "$DATA142"

Compare the four primary contrasts and both arms in "$DATA142/replay/scores.json"
with scores.json. The 2,000 refits assess stability. The four primary tests use
10,000 paired test resamples with the original decisions held fixed. The
independent replay checks the original decisions and primary comparisons.
The archived predictions are the original batches, with the recorded settings
in predictions/*.json. A separate batch-size-one rerun is outside this archive.

The optional check_batch.py compares unpadded single-item inference to the
archived batches for every 45th row starting at zero and the longest input.
We verified the reported summaries against the per-row diagnostics and retained
only the four model summaries in batch_check.json. The check requires the recorded
GPU, PyTorch and Transformers versions and locally verified weights for the four
checkpoints. Place weights/ next to the external DATA142 folder, with matching
two-digit subdirectories and verified.json manifests as in Experiment 138.
With that setup, run from experiments/exp142.

    cp -R predictions "$DATA142/predictions"
    PROGRAM="$PWD/check_batch.py"
    (cd "$DATA142" && for i in 0 6 7 9; do python3 "$PROGRAM" "$i"; done)

## Experiments 144, 145, 146, and 147 (Round 21--23 Unseen Frontier & Abstention Studies)

- **Experiment 144 (`experiments/exp144/`):** Preregistered unseen MIT-licensed HANNA
  study ($K=5$, 288 stories / 96 prompts, 6 frontier judges, 1 item/call, 1,728 valid
  forecasts). Re-run `python3 scripts/analyze_exp144.py` and `python3 -m pytest -q tests/test_exp144_guards.py`
  directly from `experiments/exp144/` (de-identified human ratings and sanitized forecasts included;
  source story text stays external and SHA-256 pinned in `data/frozen_items_manifest.json`).
- **Experiment 145 (`experiments/exp145/`):** Lean 4.36.0 winner's-curse abstention and
  cluster-effective Hoeffding proofs (`lean/AbstentionGate145.lean`, 7 declarations,
  `results/lean_check_145_report.json`), 25,000-case numerical cross-check
  (`scripts/numerical_check_145.py`), and 8-panel 63-map multi-split margin-gate evaluation
  (`results/exp145_summary.json`, `tests/test_exp145_guards.py`).
- **Experiment 146 (`experiments/exp146/`):** Preregistered unseen CC-BY-4.0 D3CODE
  polarized frontier study ($K=5$, 300 unique items, 9,627 individual votes, 6 frontier judges,
  1 item/call, 1,798/1,800 valid forecasts, 1,000 outer splits + rater-disjoint verification).
  Re-run `python3 scripts/analyze_exp146.py` and `python3 -m pytest -q tests/test_exp146_guards.py`
  directly from `experiments/exp146/` (de-identified human votes, anonymized rater hashes, and
  sanitized forecasts included; zero raw comment text inside the archive).
- **Experiment 147 (`experiments/exp147/`):** Lean 4.36.0 location-family vs. 4-way
  reversal proofs (`lean/MeanVsDist147.lean`, 7 declarations, 25,000 numerical checks)
  and preregistered unseen Apache-2.0 ACL 2025 Cultural Familiarity multi-paradigm study
  ($K=5$, 200 stories across 100 prompt clusters in 10 countries, 968 human ratings,
  12 frontier judges across 4 companies and 3 elicitation paradigms,
  1,000 country-stratified splits + 252 exact country/rater-disjoint splits).
  Re-run `python3 scripts/analyze_exp147.py` and `python3 -m pytest -q tests/test_exp147_guards.py`
  directly from `experiments/exp147/` (zero raw prompt/story text inside the archive).

## Experiment 148 · Selecting a judge for error counts in news summaries

This study reuses FRANK articles and tests a derived ordinal outcome separately
from the 14-study correlation panel. It compares the normalized ranked probability
score with mean squared error, two correlations and a constant forecast.

From `experiments/exp148/`, use Python 3 with NumPy, SciPy, scikit-learn,
threadpoolctl and pytest. The archived forecasts suffice for replay without a GPU.
Download the two source files to a private directory outside the extracted tree.
The preparation script checks both file hashes and matches the document and summary
hashes in the Experiment 109 manifest. The FRANK license is in that manifest folder.

    PRIVATE_DIR=$(mktemp -d)
    SOURCE=https://raw.githubusercontent.com/artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data
    for file in human_annotations_sentence.json benchmark_data.json; do
        curl -fLsS "$SOURCE/$file" -o "$PRIVATE_DIR/$file"
    done
    python3 prepare.py --raw "$PRIVATE_DIR" --manifest ../exp109/manifest/task_manifest.jsonl.gz --out "$PRIVATE_DIR" > "$PRIVATE_DIR/receipt.json"
    cmp "$PRIVATE_DIR/receipt.json" data_receipt.json
    python3 -m pytest -q test_analysis148.py
    python3 analyze.py --labels "$PRIVATE_DIR/labels.jsonl" --forecasts forecasts --out replay.json

Compare `replay.json` with `results.json`, especially the four calibrated contrasts,
confidence intervals and Holm decisions. Keep the source text, reconstructed
prompts and human labels private. The exact prompt and model revisions for a
separate inference run are in `PREREG.md`.

## Experiment 149 · Seven-grade Wikipedia Talk ratings

The pilot and evaluation commands below use the archived digit logits. This
separate comparison uses four calibrated judges and two joint tests. The
human votes and text are excluded. In `experiments/exp149/` use the same
packages as for 148 plus pandas. The registered first file hash has a
redundant leading zero. The loader verifies all 256 bits of its numeric value.

    PRIVATE_DIR=$(mktemp -d)
    for id in 7038038 7394506 7394542; do
        curl -fLsS "https://ndownloader.figshare.com/files/$id" -o "$PRIVATE_DIR/$id.tsv"
    done
    python3 -m pytest -q test_selection149.py
    for stage in pilot main; do
        python3 prepare.py "$PRIVATE_DIR" "$stage" --out "$PRIVATE_DIR"
        cmp "$PRIVATE_DIR/${stage}_receipt.json" "${stage}_receipt.json" || exit 1
        python3 analyze.py "$PRIVATE_DIR" "$stage" --out "$PRIVATE_DIR/$stage.json"
    done
    python3 verify149.py "$PRIVATE_DIR"

Compare the two outputs to `pilot.json` and `results.json`, respectively. The
main split uses the frozen pilot size. The exact model and calibration settings
are in `PREREG.md`. Keep the reconstructed inputs outside the release.

## Adapted data in Experiment 94""")
    return text.encode()


def paper_inputs(folder):
    """Allow only the current transformed source tree and one anonymous PDF."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        edition.write_inputs(edition.PAPER, root)
        for src in sorted(root.rglob("*")):
            if not src.is_file():
                continue
            name = src.relative_to(root)
            path = folder/name
            require(path.resolve() == path and path.read_bytes() == src.read_bytes(),
                    f"Unexpected or stale review input {name}")
            yield "paper/"+name.as_posix(), src.read_bytes()
    pdf = folder/"main.pdf"
    require(pdf.resolve() == pdf and pdf.is_file(), "Review PDF missing")
    yield "paper/main.pdf", pdf.read_bytes()


def collect(folder, tracked, read):
    """The input list is explicit even when other files are present in the index."""
    staged = []
    for i, names in ADD.items():
        files = {}
        for name in names:
            if i == 140 and name == "lock_receipt.json":
                files[name] = receipt140(read(base.REPO_DIR/NEW[i]/"lock.json"))
            else:
                path = f"{NEW[i]}/{name}"
                files[name] = sanitize(path, read(base.REPO_DIR/path))
        if i == 142:
            files["batch_check.json"] = compact_batch142(files["batch_check.json"], files)
        staged.extend((f"experiments/exp{i}/{name}", data) for name, data in files.items())
    staged.extend(paper_inputs(folder))
    for rel in base.CURATED_EXPT_FILES:
        name = base._anonymized_arcname(rel)
        if not retained(name):
            continue
        data = sanitize(rel, read(base.REPO_DIR/rel))
        staged.append((name, data))
        if rel == f"{base.EXP132}/results_a.json":
            staged.extend(base._compact_exp94(read, tracked, decode(data)["input_sha256"]))
    for n in (112, 113, 114, 117):
        root, = {Path(p).parts[1] for p in base.CURATED_EXPT_FILES if p.startswith(f"experiments/{n}_")}
        for judge in FORECASTS:
            path = f"experiments/{root}/forecasts/{judge}.jsonl"
            staged.append((base._anonymized_arcname(path), read(base.REPO_DIR/path)))
    staged.insert(0, ("README_ANONYMOUS_SUPPLEMENT.md", readme([name for name, _ in staged])))
    return staged


def reject_private(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            require(key.lower() not in {"votes", "prompt", "response", "text", "labels", "label", "items",
                        "weights", "hostname", "username", "email", "path", "argv", "rater_id", "test_labels",
                        "test_votes", "raw", "user", "device_name", "inventory", "inventories"}
                    or (key == "raw" and isinstance(value, (dict, list)))
                    or (key == "test_votes" and type(value) is int),
                    "Unexpected private field in judge report")
            reject_private(value)
    elif isinstance(obj, list):
        require(len(obj) <= 20, "Unexpected item-level array in judge summary")
        for item in obj:
            reject_private(item)


def audit149(members):
    prefix = "experiments/exp149/"
    files = {k[len(prefix):]: v for k, v in members.items() if k.startswith(prefix)}
    require(set(files) == set(base.FILES149), "Incomplete Experiment 149 inventory")
    pilot = decode(files["pilot.json"])
    results = decode(files["results.json"])
    require(pilot["n"] == 1536 and pilot["models"] == results["models"] and
            len(pilot["models"]) == 4 and results["forecasts"] == 19584,
            "Unexpected Experiment 149 coverage")
    observed = set()
    for stage, n in [("pilot", 1824), ("main", 3072)]:
        receipt = decode(files[f"{stage}_receipt.json"])
        require(sum(receipt["parts"].values()) == n, "Unexpected Experiment 149 split")
        stage_ids = None
        for i, model in enumerate(results["models"]):
            d = f"forecasts/{stage}/{i}"
            data = files[d + ".jsonl"]
            meta = decode(files[d + ".json"])
            ids = {decode(line)["task_id"] for line in data.splitlines()}
            require(meta["model"] == model and meta["input_digest"] == receipt["prompts_sha256"]
                    and meta["sha256"] == digest(data) and meta["records"] == n
                    and len(ids) == n and (stage_ids is None or ids == stage_ids),
                    f"Experiment 149 forecast mismatch for {stage} model {i}")
            stage_ids = ids
        require(observed.isdisjoint(stage_ids), "Experiment 149 stage overlap")
        observed.update(stage_ids)


def audit148(members):
    prefix = "experiments/exp148/"
    files = {k[len(prefix):]: v for k, v in members.items() if k.startswith(prefix)}
    require(set(files) == set(base.FILES148), "Unexpected or incomplete Experiment 148 inventory")
    receipt = decode(files["data_receipt.json"])
    manifest = members["experiments/exp109/manifest/task_manifest.jsonl.gz"]
    require(digest(manifest) == receipt["manifest_sha256"] and
            members.get("experiments/exp109/manifest/FRANK_LICENSE_MIT.txt"), "Missing FRANK inputs")
    ids = {decode(line)["task_id"] for line in gzip.decompress(manifest).splitlines()}
    results = decode(files["results.json"])
    require(len(ids) == 1235 and results["valid_forecasts"] == 5 * len(ids)
            and len(results["models"]) == 5, "Unexpected Experiment 148 coverage")
    for i, model in enumerate(results["models"]):
        data = files[f"forecasts/{i}.jsonl"]
        meta = decode(files[f"forecasts/{i}.json"])
        require(meta["model"] == model and meta["input_digest"] == receipt["prompts_sha256"]
                and meta["sha256"] == digest(data) and meta["records"] == len(ids)
                and {decode(line)["task_id"] for line in data.splitlines()} == ids,
                f"Experiment 148 forecast mismatch for model {i}")


def audit(members):
    require(all(retained(n) and not Path(n).is_absolute() and ".." not in Path(n).parts for n in members),
            "Unexpected mixed-source or unsafe archive member")
    require([n for n in members if n.lower().endswith(".pdf")] == ["paper/main.pdf"], "Unexpected PDF")
    pdf = members["paper/main.pdf"]
    info = subprocess.check_output(["pdfinfo", "-"], input=pdf).decode()
    text = subprocess.check_output(["pdftotext", "-", "-"], input=pdf).decode()
    require("Scope of this edition" in text and "??" not in text
            and re.search(r"^Author:\s+Anonymous Authors\s*$", info, re.M), "Not a blinded review PDF")
    edition.check_scope("PDF", info + "\n" + text)
    require(not any(t in text.lower() for t in base.FORBIDDEN_TOKENS + RED_FLAGS), "PDF identity or scope leak")
    priors = {}
    for n, names in ADD.items():
        prefix = f"experiments/exp{n}/"
        files = {k[len(prefix):]: v for k, v in members.items() if k.startswith(prefix)}
        require(set(files) == set(names), f"Unexpected or incomplete Experiment {n} inventory")
        if n in (137, 139):
            priors[n] = decode(files[f"results{n}.json"])
            audit_fallback(priors[n], n)
        elif n in (138, 142):
            for key, value in files.items():
                if key.endswith(".json"):
                    reject_private(decode(value))
            if n == 138:
                audit138(files)
                priors[138] = files
            else:
                audit142(files, priors[138])
        elif n == 140:
            audit140(files, decode(members["experiments/exp138/lock.json"])["sha256"])
        elif n == 141:
            audit141(decode(files["results141.json"]), priors)
    for path, checksum in decode(members["experiments/exp132/results_a.json"])["input_sha256"].items():
        require(digest(members["experiments/exp94/"+path]) == checksum, "Anonymous 94 digest mismatch")
    # Audit Round 21-22 (Exps 144, 145, 146) completeness, unique forecast coverage, and Holm recomputation
    def _audit_holm4(prim_dict, label):
        keys = ("vs_spearman_sp", "vs_pearson_sp", "vs_mse_sp", "vs_constant_sp")
        raw_ps = [prim_dict[k]["p_raw"] for k in keys]
        order = sorted(range(4), key=lambda i: raw_ps[i])
        running = 0.0
        expected = [0.0] * 4
        for rank, idx in enumerate(order):
            running = max(running, min(1.0, (4 - rank) * raw_ps[idx]))
            expected[idx] = running
        for k, exp_p in zip(keys, expected):
            require(math.isclose(prim_dict[k]["p_holm"], exp_p, abs_tol=1e-12),
                    f"{label} Holm mismatch on {k}: {prim_dict[k]['p_holm']} != {exp_p}")

    def _audit_unique_forecasts(exp_prefix, expected_items):
        total_unique = 0
        for j in FORECASTS:
            ids = set()
            valid_ids = set()
            for line in members[f"{exp_prefix}/forecasts/{j}.jsonl"].decode("utf-8").splitlines():
                if line.strip():
                    rec = decode(line)
                    ids.add(rec["item_id"])
                    if rec.get("valid"):
                        valid_ids.add(rec["item_id"])
            require(len(ids) == expected_items, f"{exp_prefix} {j} unique items {len(ids)} != {expected_items}")
            require(len(valid_ids) >= int(0.95 * expected_items), f"{exp_prefix} {j} valid {len(valid_ids)} below 95%")
            total_unique += len(ids)
        return total_unique

    r144 = decode(members["experiments/exp144/results/exp144_results.json"])
    require(r144["n_items"] == 288 and r144["n_usable_judges"] == 6, "Unexpected Exp 144 results")
    _audit_holm4(r144["primary_n100_unconditional"], "Exp144")
    require(_audit_unique_forecasts("experiments/exp144", 288) == 1728, "Incomplete Exp 144 unique forecasts")

    l145 = decode(members["experiments/exp145/results/lean_check_145_report.json"])
    require(l145["outcome"] == "passed" and not l145["problems"] and len(l145["axioms"]) == 7, "Exp 145 Lean check mismatch")

    r146 = decode(members["experiments/exp146/results/exp146_results.json"])
    require(r146["n_items"] == 300 and r146["n_splits"] == 1000 and r146["n_usable_judges"] == 6
            and r146["verdict_vs_constant"] == "BEATS_CONSTANT", "Unexpected Exp 146 results")
    _audit_holm4(r146["primary_n100_unconditional"], "Exp146")
    require(_audit_unique_forecasts("experiments/exp146", 300) == 1800, "Incomplete Exp 146 unique forecasts")
    p146_corr = decode(members["experiments/exp146/results/exp146_postqa_corrections.json"])
    require(p146_corr["frozen_primary_unchanged"] is True and "b1_margin_gate_corrected_exact_exp145_grid" in p146_corr,
            "Missing Exp 146 post-QA amendment")

    l147 = decode(members["experiments/exp147/results/lean_check_147_report.json"])
    require(l147["outcome"] == "passed" and not l147["problems"] and len(l147["axioms"]) == 7, "Exp 147 Lean check mismatch")
    r147 = decode(members["experiments/exp147/results/exp147_results.json"])
    require(r147["n_items"] == 200 and r147["n_splits"] == 1000 and r147["n_usable_companies"] >= 3
            and r147["n_usable_judges"] == 3 * r147["n_usable_companies"], "Unexpected Exp 147 results")
    _audit_holm4(r147["primary_pool_all"]["primary_4test_holm"], "Exp147-PoolAll")
    _audit_holm4(r147["secondary_pool_simplex_only"]["primary_4test_holm"], "Exp147-SimplexOnly")
    _audit_holm4(r147["secondary_pool_crowd_only"]["primary_4test_holm"], "Exp147-CrowdOnly")
    for j147 in r147["usable_judges"]:
        ids147, val147 = set(), set()
        for line in members[f"experiments/exp147/forecasts/{j147}.jsonl"].decode("utf-8").splitlines():
            if line.strip():
                rec = decode(line)
                ids147.add(rec["item_id"])
                if rec.get("valid"):
                    val147.add(rec["item_id"])
        require(len(ids147) == 200 and len(val147) >= 190, f"Exp 147 {j147} incomplete forecasts")
    p147_amend = decode(members["experiments/exp147/results/exp147_postqa_amendment.json"])
    b2_147 = p147_amend["b2_exact_split_sign_audit"]["pool_all"]["vs_mse_sp"]
    require(p147_amend["frozen_primary_unchanged"] is True
            and b2_147["n_pos"] == 932 and b2_147["n_zero"] == 56 and b2_147["n_neg"] == 12
            and p147_amend["m5_size_matched_36_mixed_j4_pools" if "m5_size_matched_36_mixed_j4_pools" in p147_amend else "m5_identical_vote_and_size_matched_ablation"]["size_matched_36_mixed_j4_pools"]["n_pools"] == 36,
            "Missing or invalid Exp 147 post-QA amendment")
    audit148(members)
    audit149(members)


def scan(path, prefixes=None):
    with zipfile.ZipFile(path) as archive:
        require(len(set(archive.namelist())) == len(archive.namelist()), "Duplicate archive member")
        members = {n: archive.read(n) for n in archive.namelist()}
    audit(members)
    leaks = base.scan_archive(path, forbidden_tokens=base.FORBIDDEN_TOKENS+RED_FLAGS, prefix_index=prefixes)
    require(not leaks, f"Archive scan found {len(leaks)} leaks in {[r['member'] for r in leaks[:3]]}")
    return {"n_files": len(members), "size_bytes": path.stat().st_size, "sha256": digest(path.read_bytes()),
            "leaks": [], "forecasts138": 7200, "holm_checks137": 20, "holm_checks138": 4,
            "holm_checks139": {"multi_vote": 10, "single_vote_diagnostic": 5},
            "holm_checks140": 6, "holm_checks141": 18, "forecasts142": 3600, "holm_checks142": 4,
            "forecasts144": 1728, "lean_decls145": 7, "forecasts146": 1800, "holm_checks146": 4, "lean_decls147": 7, "forecasts147": 2400, "holm_checks147": 12,
            "forecasts148": 6175, "forecasts149": 19584}


def write_archive(staged, out):
    prefixes = base.project_commit_prefix_index(base.project_commit_ids())
    clean, redactions = base.sanitize_staged_project_commits(staged, prefixes)
    require(all(not r["member"].startswith(tuple(f"experiments/exp{n}/" for n in ADD))
                or r["member"].endswith(".md") for r in redactions), "Redaction would alter frozen data")
    members = dict(clean)
    require(len(members) == len(clean), "Duplicate archive member")
    # Only anonymous input hashes in the Exp132 receipt differ from source.
    name = "experiments/exp132/results_a.json"
    receipt = decode(members[name])
    for path in receipt["input_sha256"]:
        receipt["input_sha256"][path] = digest(members["experiments/exp94/"+path])
    members[name] = (json.dumps(receipt, indent=2, allow_nan=False)+"\n").encode()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        path = Path(tmp)/"candidate.zip"
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for key, data in sorted(members.items()):
                info = zipfile.ZipInfo(key, (2026, 12, 26, 0, 0, 0))
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        result = scan(path, prefixes)
        path.replace(out)
    return result


def build(paper_dir, out):
    tracked = base._tracked_paths()

    def read(path):
        if path not in tracked or path.resolve() != path or not path.is_file():
            raise FileNotFoundError(f"Missing or untracked review input: {path.relative_to(base.REPO_DIR)}")
        return path.read_bytes()

    return write_archive(collect(paper_dir.resolve(), tracked, read), out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--scan", type=Path)
    ap.add_argument("--paper-dir", type=Path)
    ap.add_argument("--receipt", type=Path)
    args = ap.parse_args()
    if bool(args.out) != bool(args.paper_dir):
        ap.error("--out requires --paper-dir, whereas --scan takes just an archive")
    result = scan(args.scan) if args.scan else build(args.paper_dir, args.out)
    report = json.dumps(result, indent=2)+"\n"
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(report, encoding="utf-8")
    print(report, end="")
