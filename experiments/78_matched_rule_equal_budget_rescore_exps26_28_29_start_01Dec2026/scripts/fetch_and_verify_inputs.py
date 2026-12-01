#!/usr/bin/env python3
"""Experiment 78 (12-01-2026): fetch the public raw files, rebuild the label tables of Experiments 21/26, 28, 29 and 25,
and verify every SHA-256 pinned in PROTOCOL.md Section 3. Any mismatch exits nonzero before any scoring.

Usage (from the repository root):
    python experiments/78_*/scripts/fetch_and_verify_inputs.py

Everything is written under experiments/78_*/_build/ (gitignored): raw files, the rebuilt Experiment 21 label table, the
rebuilt Experiment 28 requests/labels, and the rebuilt Experiment 29 and 25 bundles. The verification receipt is written to
experiments/78_*/results/input_sha256.json (no timestamps, so it is byte-identical across runs).

Path mapping (helper note): experiments/39_*/src/fetch_raw_data.py writes flat chaosNLI_*.jsonl and
diverse_safety_adversarial_dialog_{350,990}.csv, whereas experiments/28_*/runners/prepare.py expects
DATA_DIR/chaosNLI_v1.0/chaosNLI_*.jsonl and DATA_DIR/d350.csv, d990.csv. We download the flat files once into _build/raw/ and
build _build/exp28_data/ with symlinks of the names prepare.py expects. No file outside experiments/78_* is written.

The UNT archive URL (web.eecs.umich.edu) timed out from skampere2 on 12-01-2026; the script falls back to the Internet Archive
copy of the same URL, accepted only if its SHA-256 equals the pinned 5abee7ee... digest.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
ROOT = EXP.parents[1]
BUILD = EXP / "_build"
RAW = BUILD / "raw"
E21 = next((ROOT / "experiments").glob("21_fresh_task_families_matched_open_closed_judges_start_21Nov2026"))
E24 = next((ROOT / "experiments").glob("24_trained_open_weight_judge_helpsteer2_ce_vs_pearson_start_21Nov2026"))
E25 = next((ROOT / "experiments").glob("25_helpsteer2_lora_scale_and_second_family_ce_vs_pearson_start_21Nov2026"))
E26 = next((ROOT / "experiments").glob("26_five_new_frontier_judges_on_fresh_homework_and_independent_recheck_start_23Nov2026"))
E28 = next((ROOT / "experiments").glob("28_public_rating_sets_chaosnli_dices_frontier_judges_ce_vs_pearson_start_23Nov2026"))
E29 = next((ROOT / "experiments").glob("29_four_objectives_lora_and_shape_control_chaosnli_dices_helpsteer2_start_23Nov2026"))

HF_CHAOS = "https://huggingface.co/datasets/earino/chaosnli/resolve/eb7cc18dbfa0f161d93a2b22c7856ca0faafcf2b/raw/"
DICES = "https://raw.githubusercontent.com/google-research-datasets/dices-dataset/main/"
HS2 = "https://huggingface.co/datasets/nvidia/HelpSteer2/resolve/990b2711a36180dd19d9c94b8627844866f8982a/"
UNT = "https://web.eecs.umich.edu/~mihalcea/downloads/ShortAnswerGrading_v2.0.zip"
UNT_WAYBACK = "https://web.archive.org/web/2020id_/" + UNT

# name -> (urls, PROTOCOL.md Section 3 SHA-256)
RAW_FILES = {
    "ShortAnswerGrading_v2.0.zip": ([UNT, UNT_WAYBACK], "5abee7ee804a2c5ae802b226230fb14c5bdb894f0f33bab6e20b4e7f1ed89247"),
    "chaosNLI_snli.jsonl": ([HF_CHAOS + "chaosNLI_snli.jsonl"], "99f9015ddda7d85f66a087452bc30d53974314fe27e7d589e2f41ad44bd509c1"),
    "chaosNLI_mnli_m.jsonl": ([HF_CHAOS + "chaosNLI_mnli_m.jsonl"], "8eb49b589488e7b1a9ec95fb8a864bd50f0509b4f808eed0aed3f8167617664d"),
    "chaosNLI_alphanli.jsonl": ([HF_CHAOS + "chaosNLI_alphanli.jsonl"], "f55817ecc11a02ba3030cd7d2c567d23843456809020723abad53f4fde024c9e"),
    "diverse_safety_adversarial_dialog_350.csv": ([DICES + "350/diverse_safety_adversarial_dialog_350.csv"],
                                                  "63cb8620eb04e64957f9e45b1f7cb3d079c4eed8e8b28909f46e0b7038ce4301"),
    "diverse_safety_adversarial_dialog_990.csv": ([DICES + "990/diverse_safety_adversarial_dialog_990.csv"],
                                                  "14332b6391cdee80383b765c734de3bebf6d8553141ee7d2f47ef0910a12fcf7"),
    "disagreements.jsonl.gz": ([HS2 + "disagreements/disagreements.jsonl.gz"], "53435e0e2926620bf08ce91f278d7368ee6903f416a47764fe8839f3b71b3ab4"),
    "train.jsonl.gz": ([HS2 + "train.jsonl.gz"], "c0d7e91d738d42e8a08070db26c4c09a9c7631308e1f0fd380ff43d130c9f713"),
    "validation.jsonl.gz": ([HS2 + "validation.jsonl.gz"], "610eeb5289494d613c4c0f70aade2df8df0b499f3a24e76d232f74e6909d010a"),
}

# repository files pinned in PROTOCOL.md Section 3
REPO_FILES = {
    E26 / "forecasts" / "manifest.jsonl": "ccc5a8ad8cc624f8e1193a06e07d4ec300f3f1284431ef2cfeab7faf5f279a3e",
    E26 / "forecasts" / "forecasts.csv": "c7f8998ef205683585ebde40f7e4f4656e0a88b90e5caad83318fb3786aecf70",
    E21 / "short_answers" / "forecasts.csv": "c58f08d75a46c1486fe7f1374622749e53a61ad6fdbebc0c3abc5828f776e1e9",
    E28 / "forecasts" / "forecasts_11-23-2026.csv": "54fbff95f21b17c3109a926005d6760c2c34dc058fcfbe50c72b56900184f8e2",
    E29 / "results" / "chaos3_qwen_predictions.npz": "4c1e81ec61bff2d65badbf2355f96868d2ffa6e687482f388e93b7621c5442d4",
    E29 / "results" / "alpha2_qwen_predictions.npz": "91524881e42aa67a6f4f45056c8da071c41f55a5988116e630e8554c698bf2cf",
    E29 / "results" / "dices3_qwen_predictions.npz": "a7729d3a7f9543e10ab46e6f590e1a734b2dfcef27411e0484f88450e4a82712",
    E29 / "results" / "hs2_qwen_extra_predictions.npz": "0505822950261882005c010e81cba1382046b648be40a1e3d14123fdb981678d",
    E24 / "results" / "predictions.npz": "c6a2581bdfac9680bee1b3437d0b1eb9e1de4ace61602b9e54761f4fece2c90a",
    E29 / "results" / "chaos3_llama_predictions.npz": "474c95bbabc55fc99352db569a9b30a94546b8acb7862df93eaf95931e67deae",
    E29 / "results" / "dices3_llama_predictions.npz": "52f95478e4aecbada70b7f7ae286623e0ce6aa6e56d8b50ffa9d23e81561e284",
    E25 / "results" / "llama31_8b_predictions.npz": "94bac4deeb53213a1c64a8e6faa9f2ca3c1b7db6a6ec264883fadfe7edddfcee",
    E29 / "results" / "data_manifest.json": "b143cbf3e1627286be082bc3878adb74cd53e454c4665384c353f43b68fa2864",
}
EXP28_REQUESTS_SHA = "6004ef74d41bfd99415900a4da7661361c2278c2da22db49217d2960d138ee64"
EXP29_BUNDLE_SHA = "301869bba02cc7194dfc645a374322bd5cd53e7b4ee4455cd9640d69815d6e89"
EXP29_MANIFEST_SHA = "b143cbf3e1627286be082bc3878adb74cd53e454c4665384c353f43b68fa2864"
# not pinned in PROTOCOL.md; checked against the committed experiments/25_*/results/data_manifest.json value
EXP25_BUNDLE_SHA = json.loads((E25 / "results" / "data_manifest.json").read_text())["prepared_bundle_sha256"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(name: str, urls: list[str], expected: str) -> dict:
    dest = RAW / name
    if dest.exists() and sha256_file(dest) == expected:
        return {"file": name, "sha256": expected, "expected": expected, "ok": True, "source": "cached in _build/raw"}
    last = None
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
            got = sha256_file(dest)
            if got == expected:
                return {"file": name, "sha256": got, "expected": expected, "ok": True, "source": url}
            last = f"sha mismatch from {url}: {got}"
        except Exception as e:  # noqa: BLE001  (network failure: try the next mirror)
            last = f"{url}: {type(e).__name__}: {e}"
    return {"file": name, "sha256": None, "expected": expected, "ok": False, "source": last}


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    rows, bad = [], 0
    for name, (urls, exp) in RAW_FILES.items():
        r = fetch(name, urls, exp)
        rows.append(r)
        print(("ok  " if r["ok"] else "FAIL"), name, r["source"], flush=True)
        bad += not r["ok"]
    for path, exp in REPO_FILES.items():
        got = sha256_file(path)
        ok = got == exp
        rows.append({"file": str(path.relative_to(ROOT)), "sha256": got, "expected": exp, "ok": ok, "source": "repository"})
        print(("ok  " if ok else "FAIL"), path.relative_to(ROOT), flush=True)
        bad += not ok
    if bad:
        print(f"{bad} input file(s) failed SHA-256 verification; aborting", file=sys.stderr)
        return 1

    # --- Suite S1: rebuild the UNT label table with experiments/21_*/short_answers/prepare.py --include-labels
    unt_out = BUILD / "unt"
    subprocess.run([sys.executable, str(E21 / "short_answers" / "prepare.py"), str(RAW / "ShortAnswerGrading_v2.0.zip"),
                    str(unt_out), "--include-labels"], check=True)
    got = sha256_file(unt_out / "manifest.jsonl")
    ok = got == REPO_FILES[E26 / "forecasts" / "manifest.jsonl"]
    rows.append({"file": "_build/unt/manifest.jsonl (rebuilt, must equal experiments/26_*/forecasts/manifest.jsonl)", "sha256": got,
                 "expected": REPO_FILES[E26 / "forecasts" / "manifest.jsonl"], "ok": ok, "source": "rebuilt by Exp 21 prepare.py"})
    bad += not ok
    rows.append({"file": "_build/unt/labels.jsonl (rebuilt; not pinned in PROTOCOL.md)", "sha256": sha256_file(unt_out / "labels.jsonl"),
                 "expected": None, "ok": True, "source": "rebuilt by Exp 21 prepare.py"})

    # --- Suite S2: map the flat file names onto the layout experiments/28_*/runners/prepare.py expects
    d28 = BUILD / "exp28_data"
    (d28 / "chaosNLI_v1.0").mkdir(parents=True, exist_ok=True)
    links = {d28 / "chaosNLI_v1.0" / n: RAW / n for n in ("chaosNLI_snli.jsonl", "chaosNLI_mnli_m.jsonl", "chaosNLI_alphanli.jsonl")}
    links[d28 / "d350.csv"] = RAW / "diverse_safety_adversarial_dialog_350.csv"
    links[d28 / "d990.csv"] = RAW / "diverse_safety_adversarial_dialog_990.csv"
    for dst, src in links.items():
        if dst.is_symlink() or dst.exists():
            dst.unlink()
        os.symlink(os.path.relpath(src, dst.parent), dst)
    out28 = BUILD / "exp28_out"
    out28.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(E28 / "runners" / "prepare.py"), str(d28), str(out28)], check=True, stdout=subprocess.DEVNULL)
    got = sha256_file(out28 / "requests.jsonl")
    ok = got == EXP28_REQUESTS_SHA
    rows.append({"file": "_build/exp28_out/requests.jsonl (rebuilt by Exp 28 prepare.py)", "sha256": got, "expected": EXP28_REQUESTS_SHA,
                 "ok": ok, "source": "rebuilt"})
    bad += not ok

    # --- Suite S3: rebuild the Experiment 29 bundle with its own builder (raw dir redirected, nothing written to Exp 29)
    p29 = load_module(E29 / "scripts" / "prepare_exp29_bundle.py", "prepare_exp29_bundle")
    p29.RAW_DIR = RAW
    hashes = p29.ensure_sources()          # re-asserts the Exp 29 raw-file SHA-256s
    chaos3_s, chaos3_st = p29.build_chaos3()
    alpha2_s, alpha2_st = p29.build_alpha2()
    dices3_s, dices3_st = p29.build_dices3()
    hs2_s, hs2_st = p29.build_hs2()        # asserts the Exp 24 HelpSteer2 bundle SHA-256 internally
    bundle = {"suites": {"chaos3": chaos3_s, "alpha2": alpha2_s, "dices3": dices3_s, "hs2": hs2_s}}
    bpath = BUILD / "exp29_bundle.json"
    bpath.write_text(json.dumps(bundle), encoding="utf-8")
    got = sha256_file(bpath)
    ok = got == EXP29_BUNDLE_SHA
    rows.append({"file": "_build/exp29_bundle.json (rebuilt by Exp 29 prepare_exp29_bundle.py)", "sha256": got,
                 "expected": EXP29_BUNDLE_SHA, "ok": ok, "source": "rebuilt"})
    bad += not ok
    # the committed manifest records the original bundle path, so the bytes are rebuilt with that path string
    manifest = {"raw_file_sha256": hashes, "prepared_bundle_path": "/tmp/exp29_public_raw/exp29_bundle.json",
                "prepared_bundle_sha256": got,
                "suites": {"chaos3": chaos3_st, "alpha2": alpha2_st, "dices3": dices3_st, "hs2": hs2_st}}
    mbytes = (json.dumps(manifest, indent=2) + "\n").encode()
    gotm = hashlib.sha256(mbytes).hexdigest()
    ok = gotm == EXP29_MANIFEST_SHA
    rows.append({"file": "data_manifest.json (rebuilt in memory, must equal experiments/29_*/results/data_manifest.json)", "sha256": gotm,
                 "expected": EXP29_MANIFEST_SHA, "ok": ok, "source": "rebuilt"})
    bad += not ok

    # --- Experiment 25 Study B (Llama-3.1-8B HelpSteer2) bundle, rebuilt with its own builder
    p25 = load_module(E25 / "scripts" / "prepare_exp25_bundle.py", "prepare_exp25_bundle")
    p25.RAW_DIR = RAW
    _, loaded = p25._load_raw_tables()
    dedup = p25._dedup_disagreements(loaded["disagreements"])
    items, sa, sb = p25._build_master_items_and_splits(loaded["train"], loaded["validation"], dedup)
    draws_a = p25.make_draws(items, sa["train_ids"], sa["val_ids"], sa["cal_ids"], p25.DRAWS_A, seed_tag=25)
    draws_b = p25.make_draws(items, sb["train_ids"], sb["val_ids"], sb["cal_ids"], p25.DRAWS_B, seed_tag=24)
    b25 = {"dataset": "nvidia/HelpSteer2", "commit_sha": p25.COMMIT_SHA, "criterion": "helpfulness", "scale": [0, 1, 2, 3, 4],
           "items": items, "studies": {
               "qwen3_4b": {"model_key": "qwen3_4b", "n_draws": p25.DRAWS_A, "budgets": p25.BUDGETS_A, "max_steps_cap": 256, "splits": sa, "draws": draws_a},
               "llama31_8b": {"model_key": "llama31_8b", "n_draws": p25.DRAWS_B, "budgets": p25.BUDGETS_B, "max_steps_cap": 160, "splits": sb, "draws": draws_b}}}
    p25path = BUILD / "exp25_bundle.json"
    p25path.write_text(json.dumps(b25), encoding="utf-8")
    got = sha256_file(p25path)
    ok = got == EXP25_BUNDLE_SHA
    rows.append({"file": "_build/exp25_bundle.json (rebuilt by Exp 25 prepare_exp25_bundle.py; checked against experiments/25_*/results/data_manifest.json)",
                 "sha256": got, "expected": EXP25_BUNDLE_SHA, "ok": ok, "source": "rebuilt"})
    bad += not ok

    receipt = {"all_ok": bad == 0, "n_checked": len(rows), "n_failed": bad,
               "rows": [{k: (v if k != "source" or v == "repository" or str(v).startswith("rebuilt")
                             else "public URL or _build/raw cache (SHA-256 verified)") for k, v in r.items()} for r in rows]}
    (EXP / "results").mkdir(exist_ok=True)
    (EXP / "results" / "input_sha256.json").write_text(json.dumps(receipt, indent=1) + "\n")
    for r in rows:
        print(("ok  " if r["ok"] else "FAIL"), r["file"], r["sha256"])
    if bad:
        print(f"{bad} rebuilt file(s) failed SHA-256 verification; aborting", file=sys.stderr)
        return 1
    print("ALL INPUTS VERIFIED", len(rows), "checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
