#!/usr/bin/env python3
"""Experiment 79 (12-01-2026), stage 0: check every SHA-256 pin of PROTOCOL.md Section 3, fetch the public raw files,
and rebuild the human vote counts (Exp 26 UNT labels, Exp 28 labels.json, Exp 29 bundle, Exp 25 bundle).

Usage (from the experiment folder):  .venv-at3747-corrce_h2/bin/python scripts/prepare_inputs.py
Writes only inside this experiment folder: data/raw/ (public downloads), data/prepared/ (rebuilt labels and bundles),
results/pins_check.csv and results/pins_check.txt. Exits nonzero on any pin mismatch. No model calls.
The frozen preparation code of Experiments 21, 25, 28 and 29 is imported and run unchanged, with only its input and
output directories redirected here, so the rebuilt files can be compared byte for byte with the pinned hashes.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
EXP = HERE.parent
RAW = HERE / "data" / "raw"
PREP = HERE / "data" / "prepared"
E21, E24, E25, E26, E28, E29 = [next(EXP.glob(f"{n}_*")) for n in (21, 24, 25, 26, 28, 29)]

HF_CHAOS = "https://huggingface.co/datasets/earino/chaosnli/resolve/eb7cc18dbfa0f161d93a2b22c7856ca0faafcf2b/raw/"
DICES = "https://raw.githubusercontent.com/google-research-datasets/dices-dataset/main/"
HS2 = "https://huggingface.co/datasets/nvidia/HelpSteer2/resolve/990b2711a36180dd19d9c94b8627844866f8982a/"
DOWNLOADS = {  # name -> (url, sha256); the first six hashes are PROTOCOL.md Section 3 pins, HelpSteer2 hashes are Exp 24/25/29 pins
    "ShortAnswerGrading_v2.0.zip": ("https://web.eecs.umich.edu/~mihalcea/downloads/ShortAnswerGrading_v2.0.zip"
                                    " https://web.archive.org/web/2020id_/https://web.eecs.umich.edu/~mihalcea/downloads/ShortAnswerGrading_v2.0.zip",
                                    "5abee7ee804a2c5ae802b226230fb14c5bdb894f0f33bab6e20b4e7f1ed89247"),
    "chaosNLI_snli.jsonl": (HF_CHAOS + "chaosNLI_snli.jsonl", "99f9015ddda7d85f66a087452bc30d53974314fe27e7d589e2f41ad44bd509c1"),
    "chaosNLI_mnli_m.jsonl": (HF_CHAOS + "chaosNLI_mnli_m.jsonl", "8eb49b589488e7b1a9ec95fb8a864bd50f0509b4f808eed0aed3f8167617664d"),
    "chaosNLI_alphanli.jsonl": (HF_CHAOS + "chaosNLI_alphanli.jsonl", "f55817ecc11a02ba3030cd7d2c567d23843456809020723abad53f4fde024c9e"),
    "diverse_safety_adversarial_dialog_350.csv": (DICES + "350/diverse_safety_adversarial_dialog_350.csv",
                                                  "63cb8620eb04e64957f9e45b1f7cb3d079c4eed8e8b28909f46e0b7038ce4301"),
    "diverse_safety_adversarial_dialog_990.csv": (DICES + "990/diverse_safety_adversarial_dialog_990.csv",
                                                  "14332b6391cdee80383b765c734de3bebf6d8553141ee7d2f47ef0910a12fcf7"),
    "disagreements.jsonl.gz": (HS2 + "disagreements/disagreements.jsonl.gz", "53435e0e2926620bf08ce91f278d7368ee6903f416a47764fe8839f3b71b3ab4"),
    "train.jsonl.gz": (HS2 + "train.jsonl.gz", "c0d7e91d738d42e8a08070db26c4c09a9c7631308e1f0fd380ff43d130c9f713"),
    "validation.jsonl.gz": (HS2 + "validation.jsonl.gz", "610eeb5289494d613c4c0f70aade2df8df0b499f3a24e76d232f74e6909d010a"),
}
IN_REPO = {  # PROTOCOL.md Section 3 pins of files already in the repository
    "Exp 26 manifest.jsonl": (E26 / "forecasts" / "manifest.jsonl", "ccc5a8ad8cc624f8e1193a06e07d4ec300f3f1284431ef2cfeab7faf5f279a3e"),
    "Exp 26 forecasts.csv": (E26 / "forecasts" / "forecasts.csv", "c7f8998ef205683585ebde40f7e4f4656e0a88b90e5caad83318fb3786aecf70"),
    "Exp 28 requests.jsonl": (E28 / "requests.jsonl", "6004ef74d41bfd99415900a4da7661361c2278c2da22db49217d2960d138ee64"),
    "Exp 28 forecasts_11-23-2026.csv": (E28 / "forecasts" / "forecasts_11-23-2026.csv", "54fbff95f21b17c3109a926005d6760c2c34dc058fcfbe50c72b56900184f8e2"),
    "Exp 29 data_manifest.json": (E29 / "results" / "data_manifest.json", "b143cbf3e1627286be082bc3878adb74cd53e454c4665384c353f43b68fa2864"),
    "Exp 29 chaos3_qwen_predictions.npz": (E29 / "results" / "chaos3_qwen_predictions.npz", "4c1e81ec61bff2d65badbf2355f96868d2ffa6e687482f388e93b7621c5442d4"),
    "Exp 29 alpha2_qwen_predictions.npz": (E29 / "results" / "alpha2_qwen_predictions.npz", "91524881e42aa67a6f4f45056c8da071c41f55a5988116e630e8554c698bf2cf"),
    "Exp 29 dices3_qwen_predictions.npz": (E29 / "results" / "dices3_qwen_predictions.npz", "a7729d3a7f9543e10ab46e6f590e1a734b2dfcef27411e0484f88450e4a82712"),
    "Exp 29 hs2_qwen_extra_predictions.npz": (E29 / "results" / "hs2_qwen_extra_predictions.npz", "0505822950261882005c010e81cba1382046b648be40a1e3d14123fdb981678d"),
    "Exp 24 predictions.npz": (E24 / "results" / "predictions.npz", "c6a2581bdfac9680bee1b3437d0b1eb9e1de4ace61602b9e54761f4fece2c90a"),
    "Exp 25 qwen3_4b_predictions.npz": (E25 / "results" / "qwen3_4b_predictions.npz", "76d79ee62a6dcd10e369a73497d5a621578f7a3cff8a1005440f6980b6682db2"),
    "Exp 25 llama31_8b_predictions.npz": (E25 / "results" / "llama31_8b_predictions.npz", "94bac4deeb53213a1c64a8e6faa9f2ca3c1b7db6a6ec264883fadfe7edddfcee"),
    "Exp 29 chaos3_llama_predictions.npz": (E29 / "results" / "chaos3_llama_predictions.npz", "474c95bbabc55fc99352db569a9b30a94546b8acb7862df93eaf95931e67deae"),
    "Exp 29 dices3_llama_predictions.npz": (E29 / "results" / "dices3_llama_predictions.npz", "52f95478e4aecbada70b7f7ae286623e0ce6aa6e56d8b50ffa9d23e81561e284"),
}
EXP29_BUNDLE_SHA = "301869bba02cc7194dfc645a374322bd5cd53e7b4ee4455cd9640d69815d6e89"   # PROTOCOL.md Section 3
EXP25_BUNDLE_SHA = json.loads((E25 / "results" / "data_manifest.json").read_text())["prepared_bundle_sha256"]  # Exp 25's own record


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fetch() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (url, _) in DOWNLOADS.items():
        dest = RAW / name
        if dest.exists():
            continue
        for u in url.split():   # the umich.edu host timed out from skampere2 on 12-01-2026; the Wayback copy has the pinned hash
            print("downloading", name, "from", u, flush=True)
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
                    shutil.copyfileobj(r, f)
                break
            except OSError as e:
                print("  failed:", e, flush=True)
                dest.unlink(missing_ok=True)


def rebuild_unt() -> dict:
    """Exp 21's frozen prepare() with --include-labels: 160 UNT homework answers, two graders each."""
    out = PREP / "unt"
    prep21 = load_module("prepare21", E21 / "short_answers" / "prepare.py")
    prep21.prepare(RAW / "ShortAnswerGrading_v2.0.zip", out, 16, include_labels=True)
    return {"UNT rebuilt manifest.jsonl": (out / "manifest.jsonl", IN_REPO["Exp 26 manifest.jsonl"][1])}


def rebuild_exp28() -> dict:
    """Exp 28's frozen prepare.main(DATA_DIR, OUT_DIR). It expects DATA_DIR/chaosNLI_v1.0/chaosNLI_*.jsonl and
    DATA_DIR/d350.csv, d990.csv, whereas the public files are flat chaosNLI_*.jsonl and
    diverse_safety_adversarial_dialog_{350,990}.csv: we build that layout with symbolic links."""
    lay = PREP / "exp28_layout"
    (lay / "chaosNLI_v1.0").mkdir(parents=True, exist_ok=True)
    links = {lay / "chaosNLI_v1.0" / f: RAW / f for f in ("chaosNLI_snli.jsonl", "chaosNLI_mnli_m.jsonl", "chaosNLI_alphanli.jsonl")}
    links[lay / "d350.csv"] = RAW / "diverse_safety_adversarial_dialog_350.csv"
    links[lay / "d990.csv"] = RAW / "diverse_safety_adversarial_dialog_990.csv"
    for dst, src in links.items():
        if dst.is_symlink() or dst.exists():
            dst.unlink()
        dst.symlink_to(os.path.relpath(src, dst.parent))
    out = PREP / "exp28"
    out.mkdir(parents=True, exist_ok=True)
    prep28 = load_module("prepare28", E28 / "runners" / "prepare.py")
    prep28.main(str(lay), str(out))
    return {"Exp 28 rebuilt requests.jsonl": (out / "requests.jsonl", IN_REPO["Exp 28 requests.jsonl"][1])}


def rebuild_exp29() -> dict:
    """Exp 29's frozen builders, with RAW_DIR redirected; the manifest-writing main() is not called."""
    m = load_module("prepare29", E29 / "scripts" / "prepare_exp29_bundle.py")
    m.RAW_DIR = RAW
    m.BUNDLE_PATH = PREP / "exp29_bundle.json"
    m.ensure_sources()
    chaos3_s, _ = m.build_chaos3()
    alpha2_s, _ = m.build_alpha2()
    dices3_s, _ = m.build_dices3()
    hs2_s, _ = m.build_hs2()           # asserts the Exp 24 bundle hash internally
    bundle = {"suites": {"chaos3": chaos3_s, "alpha2": alpha2_s, "dices3": dices3_s, "hs2": hs2_s}}
    m.BUNDLE_PATH.write_text(json.dumps(bundle), encoding="utf-8")
    return {"Exp 29 rebuilt exp29_bundle.json": (m.BUNDLE_PATH, EXP29_BUNDLE_SHA)}


def rebuild_exp25() -> dict:
    """Exp 25's frozen builders (Study A Qwen3-4B 4,096/2,048/2,048 pools, Study B Llama), RAW_DIR redirected."""
    m = load_module("prepare25", E25 / "scripts" / "prepare_exp25_bundle.py")
    m.RAW_DIR = RAW
    m.BUNDLE_PATH = PREP / "exp25_bundle.json"
    _, loaded = m._load_raw_tables()
    dedup = m._dedup_disagreements(loaded["disagreements"])
    items, sa, sb = m._build_master_items_and_splits(loaded["train"], loaded["validation"], dedup)
    da = m.make_draws(items, sa["train_ids"], sa["val_ids"], sa["cal_ids"], m.DRAWS_A, seed_tag=25)
    db = m.make_draws(items, sb["train_ids"], sb["val_ids"], sb["cal_ids"], m.DRAWS_B, seed_tag=24)
    bundle = {"dataset": "nvidia/HelpSteer2", "commit_sha": m.COMMIT_SHA, "criterion": "helpfulness", "scale": [0, 1, 2, 3, 4], "items": items,
              "studies": {"qwen3_4b": {"model_key": "qwen3_4b", "n_draws": m.DRAWS_A, "budgets": m.BUDGETS_A, "max_steps_cap": 256, "splits": sa, "draws": da},
                          "llama31_8b": {"model_key": "llama31_8b", "n_draws": m.DRAWS_B, "budgets": m.BUDGETS_B, "max_steps_cap": 160, "splits": sb, "draws": db}}}
    m.BUNDLE_PATH.write_text(json.dumps(bundle), encoding="utf-8")
    return {"Exp 25 rebuilt exp25_bundle.json (pin from Exp 25 data_manifest.json)": (m.BUNDLE_PATH, EXP25_BUNDLE_SHA)}


def main() -> int:
    fetch()
    PREP.mkdir(parents=True, exist_ok=True)
    checks = {f"raw {n}": (RAW / n, s) for n, (_, s) in DOWNLOADS.items()}
    checks.update(IN_REPO)
    rows, bad = [], 0
    for label, (path, want) in checks.items():   # check every input pin before rebuilding anything
        got = sha256(path)
        rows.append([label, str(path.relative_to(EXP.parent)), want, got, int(got == want)])
        bad += got != want
    if bad:
        print("PIN MISMATCH before rebuild; stopping", file=sys.stderr)
    else:
        rebuilt = {}
        for f in (rebuild_unt, rebuild_exp28, rebuild_exp29, rebuild_exp25):
            rebuilt.update(f())
        for label, (path, want) in rebuilt.items():
            got = sha256(path)
            rows.append([label, str(path.relative_to(EXP.parent)), want, got, int(got == want)])
            bad += got != want
    (HERE / "results").mkdir(exist_ok=True)
    with open(HERE / "results" / "pins_check.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["input", "path", "pinned_sha256", "observed_sha256", "match"])
        w.writerows(rows)
    lines = [f"{'OK ' if r[4] else 'BAD'} {r[0]}: {r[3]}" for r in rows]
    lines.append(f"{sum(r[4] for r in rows)} of {len(rows)} SHA-256 pins match")
    (HERE / "results" / "pins_check.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if bad == 1 and not rows[-2][4] and rows[-2][0].startswith("Exp 29 rebuilt"):
        print("Only the rebuilt Exp 29 bundle differs from its pin: documented deviation, AMENDMENTS_12-01-2026.md item 1 (exit 2)")
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
