#!/usr/bin/env python3
"""Audit an Exp 98 pilot snapshot. Exit 0 permits partial progress, 1 means invalid."""
import argparse
import gzip
import hashlib
import json
import math
from collections import Counter
from pathlib import Path


INPUTS_SHA = "1865fdc3137c9760d8ece60d05a0ec4d289834f01eae7ae91cd4f871d2e4c71c"
PINS_SHA = "cbedc66beaf6f9b449974e9d89f3ba2220b94c10a83f6bc80716e4472148f463"
PROMPT_SHA = "320683e52c6448c99109b357b4e897fb57741997013e891ef2b7e658c7e8c0b4"
REGISTRATION = "82de36696d3ee2a998145ce018542406b6f2a11e"


class InvalidForecast(ValueError):
    pass


def require(ok, category):
    if not ok:
        raise InvalidForecast(category)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def audit(inputs, out, pins):
    packed, config = inputs.read_bytes(), pins.read_bytes()
    require(sha(packed) == INPUTS_SHA, "inputs_hash")
    require(sha(config) == PINS_SHA, "pins_hash")
    items = {r["id"]: r for r in map(json.loads, gzip.decompress(packed).splitlines())}
    models = {j["model_id"].replace("/", "__"): j for j in json.loads(config)["judges"]}
    require(out.is_dir(), "missing_directory")
    files = {p.stem for p in out.glob("*.jsonl")}
    statuses = {p.stem[len("forecast_status_"):] for p in out.glob("forecast_status_*.json")}
    require(files <= models.keys() and statuses <= files, "unknown_or_unpaired_file")
    summary = {}
    for stem in sorted(files):
        model = models[stem]
        data = (out / (stem + ".jsonl")).read_bytes()
        seen, counts = set(), Counter()
        for row in map(json.loads, data.splitlines()):
            uid, probs, tokens = row["id"], row["p_raw"], row["n_tokens"]
            require(row["judge"] == model["model_id"], "judge")
            require(uid in items and row["set"] == items[uid]["set"], "id_or_set")
            require(uid not in seen, "duplicate")
            require(type(tokens) is int and 0 < tokens <= 16384, "tokens")
            require(isinstance(probs, list) and len(probs) == items[uid]["K"]
                    and all(type(p) in (int, float) and 0 <= p <= 1 for p in probs)
                    and abs(math.fsum(probs) - 1) < 1e-6, "probabilities")
            seen.add(uid)
            counts[row["set"]] += 1
        stats = dict(rows=len(seen), by_set=counts, sha256=sha(data))
        summary[model["model_id"]] = stats
        if stem in statuses:
            raw = (out / ("forecast_status_" + stem + ".json")).read_bytes()
            status = json.loads(raw)
            require(status["judge"] == model["model_id"] and status["revision"] == model["revision"]
                    and status["registration_commit"] == REGISTRATION
                    and status["prompt_template_sha256"] == PROMPT_SHA, "registration")
            resumed, parts = status["resumed_from"], status["per_set"]
            require(type(resumed) is int and resumed >= 0 and all(
                type(s["n_done"]) is int and 0 <= s["n_done"] <= counts[name]
                for name, s in parts.items()), "status_count")
            recorded = resumed + sum(s["n_done"] for s in parts.values())
            # A prior stop receipt can remain in place while the resumed writer appends.
            require(0 <= recorded <= len(seen), "status_count")
            if status["stopped"] is None:
                require(recorded == len(seen) == len(items), "premature_completion")
            stats.update(status_sha256=sha(raw), stopped=int(status["stopped"] is not None))
    rows = sum(s["rows"] for s in summary.values())
    require(rows > 0, "no_forecasts")
    return dict(inputs_sha256=INPUTS_SHA, pins_sha256=PINS_SHA, rows=rows,
                expected=len(items) * len(models), registered_completed=sum(
                    s.get("stopped") == 0 for s in summary.values()), models=summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("--inputs", "--out", "--pins"):
        parser.add_argument(option, type=Path, required=True)
    try:
        print(json.dumps(audit(**vars(parser.parse_args())), sort_keys=True))
    except (OSError, EOFError, TypeError, KeyError, AttributeError, ValueError) as exc:
        # Never echo row contents, paths, or exception text from parsers.
        category = str(exc) if isinstance(exc, InvalidForecast) else "format_or_io"
        print(json.dumps({"errors": {category: 1}}))
        raise SystemExit(1)
