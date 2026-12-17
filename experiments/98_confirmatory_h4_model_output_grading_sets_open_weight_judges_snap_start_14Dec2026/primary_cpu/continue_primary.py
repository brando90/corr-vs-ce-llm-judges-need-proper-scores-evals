"""Validate the terminal Experiment 98 download, then run the registered CPU analysis once."""
import argparse
import collections
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys

REG = "82de36696d3ee2a998145ce018542406b6f2a11e"
EXP = "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026"
INPUT = "fa78ca8aaef6900a6d3077d16185e184955484b1604c72a8af9f6bbf4c74b1fc"
COUNTS = "16cfba1394c9ad897c113306ade9fc9bae0a675a2b09fb6492215adf8db7f0fa"
PROMPT = "320683e52c6448c99109b357b4e897fb57741997013e891ef2b7e658c7e8c0b4"
PILOT = "da3917c299acf7c4817799575d52785f8732ca5499560cdcedf306722f017088"
FILES = {
    "scripts/run_exp98.py": "950807b8f9f597de91f92ee3e2ec5fbc2c56b013746b2645c24763e277b86233",
    "scripts/run_exp98_pilot.py": "7ed30eaaacf8142b09157cd89b51610ffb42836706fd02fa1ed82e96c3cdef6d",
    "scripts/exp98_lib.py": "624f17df3ea12871130a7ea6d154731e53eebf67475dc70638338bd53414609c",
    "scripts/exp98_pilot_lib.py": "e801b17a40b46ef53904b6c49a926291d0ae971d8ed39d6e147354fcd08971d0",
    "pilot/model_pins.json": "cbedc66beaf6f9b449974e9d89f3ba2220b94c10a83f6bc80716e4472148f463",
    "manifest/task_manifest.jsonl.gz": "33eab069c1f3b374ec218013acd48339998fc18a4afa20cf07eb7c57e215c514",
}
SIZES = {"helpsteer2": 832, "summeval_consistency": 1280, "mtbench_human": 1460}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    require(path.is_file() and not path.is_symlink(), "missing or linked file: " + path.name)
    return path.read_bytes()


def copy_checked(src, dst, digest):
    raw = load(src)
    require(hashlib.sha256(raw).hexdigest() == digest, "sha256: " + src.name)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("xb") as f:
        f.write(raw)


def snapshot(primary, dest, expected):
    status = load(primary / "STATUS").decode().splitlines()
    require(len(status) == 1 and status[0].startswith("PRIMARY FORECASTS COMPLETE (7 x 3572 = 25004) "),
            "missing terminal completion receipt")
    data = primary / "out_analysis"
    require(not data.is_symlink() and {p.name for p in data.iterdir()} == expected,
            "missing or unexpected forecast/status files")
    hashes = {}
    for line in load(primary / "OUT_SHA256SUMS.txt").decode().splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(m and m[2] in expected and m[2] not in hashes, "bad or duplicate checksum entry")
        hashes[m[2]] = m[1]
    require(set(hashes) == expected, "incomplete checksum manifest")
    for name, digest in hashes.items():
        copy_checked(data / name, dest / name, digest)
    return {"status": status[0], "sha256": hashes}


def check_status(r, name, rev, counts):
    require((r["judge"], r["revision"], r["registration_commit"], r["prompt_template_sha256"]) ==
            (name, rev, REG, PROMPT), "judge or pin mismatch")
    require(r["stopped"] is None and set(r["per_set"]) == set(counts), "incomplete worker")
    n = r["resumed_from"]
    require(type(n) is int and n >= 0, "invalid resume count")
    for key, size in counts.items():
        part = r["per_set"][key]
        require(part["stopped"] is None and type(part["n_done"]) is int
                and 0 <= part["n_done"] <= size, "bad set status")
        n += part["n_done"]
    require(n == sum(counts.values()), "worker total mismatch")


def check_rows(rows, name, items):
    seen = set()
    for r in rows:
        k = r["id"]
        require(k in items and k not in seen, "foreign or duplicate row")
        seen.add(k)
        require(r["judge"] == name and r["set"] == items[k]["set"], "judge or set mismatch")
        require(type(r["n_tokens"]) is int and 0 < r["n_tokens"] <= 16384, "token cap")
        p = r["p_raw"]
        require(len(p) == items[k]["K"] and all(type(x) in (int, float) and math.isfinite(x)
                and 0 <= x <= 1 for x in p) and abs(sum(p) - 1) < 1e-6, "probability support")
        masses = [r[k] for k in ("cand_mass", "mass_direct", "mass_via_space")]
        require(all(type(x) in (int, float) and math.isfinite(x) and x >= 0 for x in masses)
                and masses[0] > 0 and math.isclose(masses[0], sum(masses[1:])), "mass components")
    require(seen == set(items), "missing rows")


def bounded(cmd, work):
    with (work / "analysis.log").open("xb") as log:
        p = subprocess.Popen(cmd, cwd=work, stdin=subprocess.DEVNULL, stdout=log,
                             stderr=subprocess.STDOUT, start_new_session=True)
        try:
            require(p.wait(timeout=7200) == 0, "analysis failed, see analysis.log")
        except BaseException:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            raise


def main():
    a = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "items", "primary", "work"):
        a.add_argument("--" + key, type=lambda s: Path(s).resolve(), required=True)
    a.add_argument("--verify-only", action="store_true", help="stop after the forecast gate")
    args = a.parse_args()
    os.umask(0o077)
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    w = args.work
    require(not w.is_relative_to(args.repo) and not any((p / ".git").exists() for p in w.parents),
            "work directory must be outside source control")
    w.mkdir(mode=0o700)
    exp = args.repo / EXP
    for name, digest in FILES.items():
        copy_checked(exp / name, w / name, digest)
    pilot = w / "pilot/results/pilot_results.json"
    copy_checked(exp / "pilot/results/pilot_results.json", pilot, PILOT)
    sys.path.insert(0, str(w / "scripts"))
    import run_exp98 as runner
    pl = runner.PL
    pins = runner.RP.load_pins()
    judges = {p["model_id"]: p["revision"] for p in pins["judges"]}
    require(pins["frozen"] is True and len(judges) == 7 and pl.prompt_template_hash() == PROMPT
            and runner.load_pilot_status(pilot)[0], "registration or pilot failed")
    inputs = w / "items_inputs_analysis.jsonl.gz"
    copy_checked(args.items / inputs.name, inputs, INPUT)
    rows = pl.read_jsonl_gz(inputs)
    items = {r["id"]: r for r in rows}
    require(len(items) == len(rows) == 3572 and collections.Counter(i["set"] for i in rows) == SIZES,
            "input inventory mismatch")
    for item in rows:
        pl.assert_judge_input_clean(item)
        require(item["split"] == "analysis" and item["K"] == pl.SET_K[item["set"]], "split/support")
    names = {j: j.replace("/", "__") for j in judges}
    out = w / "out_analysis"
    expected = {f for n in names.values() for f in (n + ".jsonl", "forecast_status_" + n + ".json")}
    report = snapshot(args.primary, out, expected)
    recs = {}
    for j, n in names.items():
        check_status(json.loads((out / ("forecast_status_" + n + ".json")).read_bytes()), j, judges[j], SIZES)
        with (out / (n + ".jsonl")).open() as f:
            recs[j] = [json.loads(line) for line in f]
        check_rows(recs[j], j, items)
    ok, gate = runner.readiness({s: [r for r in rows if r["set"] == s] for s in SIZES}, recs, list(judges))
    report.update(gate, registration_commit=REG, input_sha256=INPUT, pilot_sha256=PILOT,
                  prompt_sha256=PROMPT, judges=judges, files=FILES, rows=25004)
    (w / "validation.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    require(ok, "INCONCLUSIVE: elicitation failed, no human counts opened")
    if args.verify_only:
        print("Verified 25004 forecasts and all 21 elicitation cells. No counts opened.")
        return
    human = w / "human_counts_analysis.jsonl.gz"
    copy_checked(args.items / human.name, human, COUNTS)
    labels = pl.read_jsonl_gz(human)
    require(len(labels) == len(items) and {r["id"] for r in labels} == set(items), "count IDs")
    for r in labels:
        c = r["counts"]
        require(len(c) == items[r["id"]]["K"] and all(type(x) is int and x >= 0 for x in c)
                and sum(c) > 0, "bad human counts")
    result = w / "results_primary"
    bounded([sys.executable, "-IB", "scripts/run_exp98.py", "analyze", "--inputs", str(inputs),
             "--human", str(human), "--forecasts", str(out), "--pilot-results", str(pilot),
             "--registration-commit", REG, "--workers", "2", "--out", str(result)], w)
    r = json.loads((result / "primary_results.json").read_bytes())
    require(r["registration_commit"] == REG and r["mode"] == "real-primary" and r["judges"] == list(judges)
            and r["inputs_sha256"] == INPUT and r["human_counts_sha256"] == COUNTS
            and r["elicitation_gate"]["passes"] and (result / "PRIMARY_TABLE.md").stat().st_size,
            "analysis receipt mismatch")
    design = r["design"]
    require((design["n_labeled"], design["replicates"], design["splits_per_replicate"], design["seed"])
            == (100, 1000, 50, 20261299) and r["prompt_template_sha256"] == PROMPT
            and r["pins_sha256"] == FILES["pilot/model_pins.json"]
            and r["frozen_manifest_sha256"] == FILES["manifest/task_manifest.jsonl.gz"]
            and r["code_sha256"] == {Path(k).name: h for k, h in FILES.items() if k.startswith("scripts/")},
            "analysis design or code mismatch")
    verdict = r["decision"]["verdict"]
    if "sets" in r:
        require({s: d["n_tasks"] for s, d in r["sets"].items()} == SIZES, "analysis inventory mismatch")
    else:
        require(verdict == "INCONCLUSIVE" and "readiness failure" in r["decision"].get("reason", ""),
                "unexpectedly absent results")
    receipt = {p.name: hashlib.sha256(load(p)).hexdigest() for p in
               (result / "primary_results.json", result / "PRIMARY_TABLE.md", w / "validation.json")}
    (w / "completed.json").write_text(json.dumps(dict(verdict=verdict, workers=2, sha256=receipt),
                                                indent=2) + "\n")
    print(verdict, result)


if __name__ == "__main__":
    main()
