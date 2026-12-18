"""Check the registered primary analysis from aggregate receipts alone."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import continue_primary as pins


def need(ok, field):
    if not ok:
        raise ValueError(field)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    def unique(items):
        d = dict(items)
        need(len(d) == len(items), "duplicate keys")
        return d
    return json.loads(p.read_bytes(), object_pairs_hook=unique)


def forecasts(folder):
    v = read(folder / "validation.json")
    need(v["status"].startswith("PRIMARY FORECASTS COMPLETE (7 x 3572 = 25004) ") and
         v["registration_commit"] == pins.REG and v["input_sha256"] == pins.INPUT and
         v["pilot_sha256"] == pins.PILOT and v["prompt_sha256"] == pins.PROMPT and
         v["files"] == pins.FILES and v["rows"] == 25004, "pins")
    for f, digest in pins.FILES.items():
        need(sha(HERE.parent / f) == digest, f)
    judges = {e["model_id"]: e["revision"] for e in read(HERE.parent / "pilot/model_pins.json")["judges"]}
    need(len(judges) == 7 and v["judges"] == judges, "judge revisions")
    names = [n.replace("/", "__") for n in judges]
    need(set(v["sha256"]) == {f for n in names for f in (n + ".jsonl", "forecast_status_" + n + ".json")}, "file roster")
    cells = v["elicitation_gate"]["cells"]
    need(set(cells) == {j + "|" + s for j in judges for s in pins.SIZES}, "gate roster")
    for k, row in cells.items():
        n = pins.SIZES[k.split("|")[1]]
        passed = (row["n_missing"] == 0 and row["finite_normalized_right_support"] is True
                  and row["median_cand_mass"] >= 0.5)
        need(row["n"] == n and row["passes"] == passed, "gate cell")
    ok = all(r["passes"] for r in cells.values())
    need(ok == v["elicitation_gate"]["passes"], "elicitation")
    return v, ok


def verify(folder):
    v, ok = forecasts(folder)
    if not ok:
        need(not (folder / "primary_results.json").exists(), "scored after failed gate")
        return "INCONCLUSIVE (elicitation gate)"
    done = read(folder / "completed.json")
    names = ["PRIMARY_TABLE.md", "primary_results.json", "validation.json"]
    need(done["workers"] == 2 and done["sha256"] == {k: sha(folder / k) for k in names}, "completion")
    r = read(folder / "primary_results.json")
    d = r["design"]
    need([d[k] for k in ("n_labeled", "replicates", "splits_per_replicate", "seed", "margin_points")] ==
         [100, 1000, 50, 20261299, 1.0] and d["one_vote_per_labeled_task"] is True, "frozen design")
    need(r["mode"] == "real-primary" and list(v["judges"]) == r["judges"] and
         r["elicitation_gate"] == v["elicitation_gate"] and
         r["registration_commit"] == pins.REG and r["inputs_sha256"] == pins.INPUT and
         r["human_counts_sha256"] == pins.COUNTS and r["prompt_template_sha256"] == pins.PROMPT, "analysis")
    need(r["code_sha256"] == {Path(k).name: h for k, h in pins.FILES.items() if k.startswith("scripts/")}
         and r["pins_sha256"] == pins.FILES["pilot/model_pins.json"]
         and r["frozen_manifest_sha256"] == pins.FILES["manifest/task_manifest.jsonl.gz"], "pinned code")
    pilot = HERE.parent / "pilot/results/pilot_results.json"
    need(sha(pilot) == pins.PILOT and read(pilot)["decision"]["status"] == "PILOT_PASSED_non_dominant_on_all_three_sets"
         and r["pilot"] == "pilot decision PILOT_PASSED_non_dominant_on_all_three_sets (mode real-pilot)", "pilot")
    dec = r["decision"]
    need(dec["verdict"] == done["verdict"], "verdict receipt")
    if "selector_summary" not in r:
        need(dec["verdict"] == "INCONCLUSIVE" and "readiness failure" in dec["reason"], "incomplete")
        return dec["verdict"]
    comp = ["spearman", "pearson"]
    need({k: x["n_tasks"] for k, x in r["sets"].items()} == pins.SIZES, "sample sizes")
    cells = {}
    for s, ss in r["selector_summary"].items():
        need(ss["n_replicates"] == 1000 and ss["n_used_min"] == ss["n_used_max"] == 100 and set(r["sets"][s]["judges"]) == set(r["judges"]), "panel")
        for c in comp:
            for metric in ("rps", "ce", "tvd"):
                diff = ss["diff"][metric + "|" + c]
                need(all(math.isfinite(diff[x]) for x in ("lo", "hi", "mean", "p_two_sided"))
                     and 0 < diff["p_two_sided"] <= 1 and diff["lo"] <= diff["hi"], "summary")
                loss = ss["mean_regret"][metric]
                need(abs(loss[c] - loss["rps"] - diff["mean"]) < 1e-9, "direction of regret")
                if metric == "rps":
                    cells[s + "|" + c] = dict(mean=diff["mean"], lo=diff["lo"], hi=diff["hi"], p=diff["p_two_sided"])
    need(len(cells) == 6 and cells == dec["cells"], "primary family")
    threshold = 0
    adjusted = {}
    for i, k in enumerate(sorted(cells, key=lambda k: cells[k]["p"])):
        threshold = min(1, max(threshold, (6 - i) * cells[k]["p"]))
        adjusted[k] = threshold
    need(adjusted == dec["holm_adjusted_p"], "Holm correction")
    negative = any(adjusted[k] < .05 and x["mean"] < 0 for k, x in cells.items())
    absent = any(all(cells[s + "|" + c]["hi"] < 1 for s in pins.SIZES) for c in comp)
    positive = all(adjusted[k] < .05 and x["mean"] > 0 for k, x in cells.items())
    verdict = "REFUTED" if negative or absent else "CONFIRMED" if positive else "INCONCLUSIVE"
    need(verdict == dec["verdict"], "registered verdict")
    return verdict


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    print(verify(parser.parse_args().folder))
