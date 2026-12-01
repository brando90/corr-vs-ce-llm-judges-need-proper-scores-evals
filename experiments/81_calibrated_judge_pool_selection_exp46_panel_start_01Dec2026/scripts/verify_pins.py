"""Experiment 81 input rebuild and SHA-256 pin check (PROTOCOL.md Section 3). No model calls, no API keys.

Run (from the repository root):
    python experiments/81_*/scripts/verify_pins.py
Writes (gitignored) ../_build/{raw39, e28data, e28prep, summeval_cache, e23inputs} and (tracked) ../results/pins.json.
Exits nonzero if any pin fails.

Steps
  1. subset manifest and the 12 Experiment 46 local-judge files against the PROTOCOL.md pins;
  2. the 5 public ChaosNLI/DICES raw files and the Experiment 28 forecast CSV, fetched by Experiment 39's fetch_raw_data.py
     into ../_build/raw39 and checked against experiments/39_*/data/SHA256SUMS.txt (and the forecast pin in PROTOCOL.md);
  3. Experiment 28's prepare.py expects DATA_DIR/chaosNLI_v1.0/chaosNLI_*.jsonl and DATA_DIR/d350.csv, d990.csv, whereas
     fetch_raw_data.py writes flat chaosNLI_*.jsonl and diverse_safety_adversarial_dialog_{350,990}.csv: the files are
     symlinked into that layout in ../_build/e28data, prepare.py is run, and requests.jsonl is checked against its pin;
  4. Experiment 23's summeval/prepare.py is checked against its pin and run; it asserts the SHA-256 of its 6 raw sources
     (lines 17-30 of that file) itself, and those 6 hashes are also re-checked here on the cached files.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
BUILD = EXP / "_build"
E46 = next((REPO / "experiments").glob("46_*"))
E39 = next((REPO / "experiments").glob("39_*"))
E28 = next((REPO / "experiments").glob("28_*"))
E23 = next((REPO / "experiments").glob("23_*"))

PINS = {  # copied from PROTOCOL.md Section 3
    "subset_ids.json": "a6d204a5c351c076bfa77f536c6aa25a7c908c13a0a3eaa248d32e4d84f93cde",
    "requests.jsonl": "6004ef74d41bfd99415900a4da7661361c2278c2da22db49217d2960d138ee64",
    "forecasts_11-23-2026.csv": "54fbff95f21b17c3109a926005d6760c2c34dc058fcfbe50c72b56900184f8e2",
    "summeval/prepare.py": "199a3493f34bdb3f598b41dbcd7786f3045efd11252f82da9017cf260b9f9176",
    "localjudges/gemma-2-2b_native.jsonl": "9807d8499d5871f43f6c145d4d28609e556c79eaa88acf4920f3c7894b311ebc",
    "localjudges/gemma-2-2b_verbalized.jsonl": "e1185046faba45ea6a1ba229b745de883c44a8ce00ad1f180f0f00058b62c5e5",
    "localjudges/llama3.2-1b_native.jsonl": "80826eb44d74d619b2531924fbfc1578a4737ba8f316f52607a0876301a71742",
    "localjudges/llama3.2-1b_verbalized.jsonl": "2e9d55fd239fc37e051249290367987a4f19c8ad7a4ce67e9a182f4a9d3be548",
    "localjudges/llama3.2-3b_native.jsonl": "009c786196c2e3e2bf0f3a8cbc5f17a780bbb989add737a72c0dbeee995c70aa",
    "localjudges/llama3.2-3b_verbalized.jsonl": "ba4a85ddfb7cbfc102a6a4aadbabe96c1b506382caa33e3d36a8662357f4fcac",
    "localjudges/qwen2.5-0.5b_native.jsonl": "c4a140513df6f4a9d7d77be39ce9d2102071379764adf758642b83a0351b4a22",
    "localjudges/qwen2.5-0.5b_verbalized.jsonl": "4535c39060dca848e1b7a661382c7fddce78a8d6e2990575b582371565871283",
    "localjudges/qwen2.5-1.5b_native.jsonl": "748f94b04a3192031b4f28dc4bff5d6af51542e60dde1e4d133e183fd5b49372",
    "localjudges/qwen2.5-1.5b_verbalized.jsonl": "1d3f791c3eb346df0912f70ae3429fff23c9f94f6ae1ce335f472e83ccbe4286",
    "localjudges/qwen2.5-3b_native.jsonl": "afb4e8d07a81432cccd5ecb29a262e577ca77c6bc0bdf042ac58d0589e784eee",
    "localjudges/qwen2.5-3b_verbalized.jsonl": "75b3f6af681f1a0e882757e136c8971f1ac6868874c5cde01ce50561a45a1451",
}
LABELS_JSON_QA = "0e0994a258f37e695925a0c164d42fedb6195e6e827cbfd21ade5417ccff31d4"  # experiments/46_*/qa/forecast_qa.json labels_sha256


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    rec, bad = [], 0

    def check(name, path, expected, source):
        nonlocal bad
        got = sha(path)
        ok = got == expected
        bad += not ok
        rec.append(dict(name=name, path=str(path.relative_to(REPO)), expected=expected, observed=got, ok=ok, pin_source=source))
        print(("PASS " if ok else "FAIL ") + name, got)

    check("subset_ids.json", E46 / "subset_ids.json", PINS["subset_ids.json"], "PROTOCOL.md section 3")
    for k, v in PINS.items():
        if k.startswith("localjudges/"):
            check(k, E46 / k, v, "PROTOCOL.md section 3")
    check("experiments/28_*/forecasts/forecasts_11-23-2026.csv", E28 / "forecasts" / "forecasts_11-23-2026.csv",
          PINS["forecasts_11-23-2026.csv"], "PROTOCOL.md section 3")

    raw = BUILD / "raw39"
    raw.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, str(E39 / "src" / "fetch_raw_data.py"), "--out", str(raw)], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr, file=sys.stderr)
        bad += 1
    sums = dict(reversed(line.split()) for line in (E39 / "data" / "SHA256SUMS.txt").read_text().splitlines() if line.strip())
    for name, digest in sorted(sums.items()):
        check(f"raw39/{name}", raw / name, digest, "experiments/39_*/data/SHA256SUMS.txt")

    data = BUILD / "e28data"
    (data / "chaosNLI_v1.0").mkdir(parents=True, exist_ok=True)
    links = {data / "chaosNLI_v1.0" / f: raw / f for f in ("chaosNLI_snli.jsonl", "chaosNLI_mnli_m.jsonl", "chaosNLI_alphanli.jsonl")}
    links[data / "d350.csv"] = raw / "diverse_safety_adversarial_dialog_350.csv"
    links[data / "d990.csv"] = raw / "diverse_safety_adversarial_dialog_990.csv"
    for dst, src in links.items():
        if dst.is_symlink() or dst.exists():
            dst.unlink()
        dst.symlink_to(src.resolve())
    prep = BUILD / "e28prep"
    prep.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, str(E28 / "runners" / "prepare.py"), str(data), str(prep)], capture_output=True, text=True)
    if r.returncode:
        print(r.stderr, file=sys.stderr)
        bad += 1
    check("e28prep/requests.jsonl (rebuilt)", prep / "requests.jsonl", PINS["requests.jsonl"], "PROTOCOL.md section 3")
    check("e28prep/labels.json (rebuilt; extra check)", prep / "labels.json", LABELS_JSON_QA, "experiments/46_*/qa/forecast_qa.json")

    p23 = E23 / "summeval" / "prepare.py"
    check("experiments/23_*/summeval/prepare.py", p23, PINS["summeval/prepare.py"], "PROTOCOL.md section 3")
    src = p23.read_text().splitlines()
    raw23 = {}
    for line in src[16:30]:  # lines 17-30
        m = re.search(r'"([0-9a-f]{64})"', line)
        if m:
            raw23[len(raw23)] = m.group(1)
    names = re.findall(r'^    "([^"]+)": \(', "\n".join(src[16:30]), flags=re.M)
    r = subprocess.run([sys.executable, str(p23), "--cache", str(BUILD / "summeval_cache"), "--output", str(BUILD / "e23inputs")],
                       capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr, file=sys.stderr)
        bad += 1
    if len(names) != 6 or len(raw23) != 6:
        print("FAIL could not read the 6 raw-source pins from prepare.py lines 17-30", file=sys.stderr)
        bad += 1
    for i, name in enumerate(names):
        check(f"summeval_cache/{name}", BUILD / "summeval_cache" / name, raw23[i], "experiments/23_*/summeval/prepare.py lines 17-30")
    npz = {}
    for dim in ("consistency", "relevance"):
        p = BUILD / "e23inputs" / f"summeval_{dim}.npz"
        npz[dim] = sha(p)
    out = dict(all_pass=bad == 0, n_checks=len(rec), n_fail=bad, checks=rec,
               summeval_npz_sha256_observed=npz,
               note="summeval_*.npz is written by np.savez_compressed, whose bytes can depend on the numpy/zlib build; it has no pin in "
                    "PROTOCOL.md and is recorded here as observed. Its arrays are content-checked by the analysis loader.")
    (EXP / "results").mkdir(exist_ok=True)
    (EXP / "results" / "pins.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(rec) - bad} of {len(rec)} pins pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
