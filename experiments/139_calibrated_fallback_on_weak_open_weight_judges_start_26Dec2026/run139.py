"""Read previously scored primary analysis records and release aggregate statistics only."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "exp137"
if not SOURCE.is_dir():
    SOURCE, = HERE.parent.glob("137_*")
sys.path.insert(0, str(SOURCE))
import run137 as m  # imports run_a, run134 and run133, sets BLAS thread limits
import numpy as np

# Model order is the historical model_pins.json order shared across all three studies.
PINS = {'meta-llama/Llama-3.1-8B-Instruct': '0e9e39f249a16976918f6564b8830bc894c89659',
 'google/gemma-3-12b-it': '96b6f1eccf38110c56df3a15bffe176da04bfd80',
 'Qwen/Qwen2.5-7B-Instruct': 'a09a35458c702b33eeacc393d103063234e8bc28',
 'Qwen/Qwen2.5-1.5B-Instruct': '989aa7980e4cf806f80c7fef2b1adb7bc71aa306',
 'microsoft/Phi-3.5-mini-instruct': '2fe192450127e6a83f7441aef6e3ca586c338b77',
 'mistralai/Mistral-7B-Instruct-v0.3': 'c170c708c41dac9275d15a8fff4eca08d52bab71',
 'google/gemma-3-27b-it': '005ad3404e59d6023443cb575daa05336842228a'}
# SHA-256 of the registered 99/100 primary inputs and counts, and 109 full manifest.
INPUT_HASHES = {99: ['dfd4029dd0b3a30fa6a63b85c00cfeb2daeda95c2554ab2ddf2170e60284c2a2',
      '5f77f3fdbbc454332137fd709df3e6e4462ee0ffecb41523a5e019147c116d3c'],
 100: ['3892a86cc3c40220f617cb010c854f9e93eff845d3487cdf0a1ccfc807b6f86c',
       '714c64b6f4c9b42c44b7efb5e259976bb2e64c34125d37a7d1678f2519133175'],
 109: ['9097007838d21ecccfde5647516f9711edfb093430635d100f87a7ee5f49690e']}
# Only the digest of a historical registration identifier is needed for status checks.
REGISTRATION = {99: '661930e635116a38f6bc1b53714b53f895e45aa6ca1edac04e297d340c6dcc23',
 100: '43ca4f70bb904390a10a09880a7c5f4c3568263917da166459ba232ff1815180',
 109: '928f3706341530cc6a5248e54be3343c54a6fc2c4bd341c973f0ea92e991123d'}
# Name, number of items, number of groups, ballots, categories, event threshold.
PANELS = {99: ("arena", 4800, 4800, 4800, 3, 2),
          100: ("xsumfaith", 1494, 396, 4473, 2, 1),
          109: ("frank", 990, 198, 2970, 2, 1)}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def rows(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def indexed(records, key):
    result = {}
    for row in records:
        task = row["id"]
        check(task not in result, "Duplicate task identifier")
        result[task] = row[key]
    return result


def analysis_records(work, n):
    """Keep only anonymous join keys, groups and counts in the working arrays."""
    private = work/"private"
    if n == 109:
        manifests = sorted(private.rglob("full_manifest.jsonl.gz"))
        if manifests:
            path = next((p for p in manifests if digest(p) == INPUT_HASHES[n][0]), None)
            check(path is not None, "109 full manifest checksum mismatch")
            for row in rows(path):
                if row["split"] == "analysis":
                    yield row["task_id"], str(row["group_id"]), row["counts"]
            return
        # Some archives retain only the 109 analysis pair and its original build report.
        reports = sorted(private.rglob("items_report_analysis.json"))
        check(len(reports) == 1, "Need 109 primary full manifest or unique analysis build report")
        folder = reports[0].parent
        report = json.loads(reports[0].read_bytes())
        raw = folder/"items_inputs_analysis.jsonl.gz"
        labels = folder/"items_human_analysis.json"
        check(report["split"] == "analysis" and report["hash_mismatches"] == 0
              and report["inputs_sha256"] == digest(raw) and report["human_sha256"] == digest(labels),
              "109 analysis pair differs from build report")
        human = json.loads(labels.read_bytes())
    else:
        raw = private/"items/items_inputs_analysis.jsonl.gz"
        labels = private/"items/human_counts_analysis.jsonl.gz"
        check([digest(raw), digest(labels)] == INPUT_HASHES[n], "Primary input or vote checksum mismatch")
        human = indexed(rows(labels), "counts")
    for row in rows(raw):
        check(row["split"] == "analysis", "Unexpected pilot row")
        key = row["id"]
        check(key in human, "Missing or duplicate vote row")
        yield key, str(row["group_id"]), human.pop(key)
    check(not human, "Vote rows outside the analysis sample")


def verify_directory(work, n):
    folder = work/"out_primary"
    expected = {judge.replace("/", "__")+".jsonl" for judge in PINS}
    check({p.name for p in folder.glob("*.jsonl")} == expected, "Unexpected or missing forecast file")
    if n == 100:
        # Preserve the 100 launcher's primary forecast and status file integrity check.
        listed = {}
        for line in (work/"OUT_SHA256SUMS_primary.txt").read_text().splitlines():
            if line.strip():
                sha, name = line.split(maxsplit=1)
                listed[name.lstrip("*")] = sha
        files = [*folder.glob("*.jsonl"), *folder.glob("forecast_status_*.json")]
        check({p.name: digest(p) for p in files} == listed, "100 primary forecast checksum mismatch")
    for judge, revision in PINS.items():
        status = json.loads((folder/("forecast_status_"+judge.replace("/", "__")+".json")).read_bytes())
        check(status["judge"] == judge and status["revision"] == revision and not status.get("stopped"),
              "Unfinished or unpinned forecast")
        check(hashlib.sha256(status["registration_commit"].encode()).hexdigest() == REGISTRATION[n],
              "Unexpected historical registration")


def load(root, n):
    work = root/f"exp{n}"
    verify_directory(work, n)
    _, size, groups, ballots, k, _ = PANELS[n]
    tasks = sorted(analysis_records(work, n), key=lambda x: x[0])
    ids = [t[0] for t in tasks]
    block = np.array([t[1] for t in tasks])
    c = np.array([t[2] for t in tasks])
    check(len(set(ids)) == len(ids) == size and len(set(block)) == groups and all(block),
          "Wrong number of tasks or source groups")
    check(c.shape == (size, k) and c.dtype.kind in "iu" and (c >= 0).all() and c.sum() == ballots,
          "Unexpected count table")
    allowed = {99: (1,), 100: (2, 3), 109: (3,)}[n]
    check(np.isin(c.sum(1), allowed).all(), "Unexpected votes per item")
    forecasts, checksums = [], {}
    for judge in PINS:
        path = work/"out_primary"/(judge.replace("/", "__")+".jsonl")
        by_id = indexed(rows(path), "p_raw")
        check(set(ids) == set(by_id), "Forecast identifiers differ from analysis items")
        forecasts.append([by_id[task] for task in ids])
        checksums[judge] = digest(path)
    p = np.asarray(forecasts).transpose(1, 0, 2)
    check(p.dtype.kind in "fiu" and p.shape == (size, len(PINS), k) and np.isfinite(p).all()
          and (p >= 0).all() and (np.abs(p.sum(2)-1) < 1e-6).all(), "Invalid forecast simplex")
    # Apply the original registered study's affine floor once to p_raw.
    return (1-k*1e-6)*p+1e-6, c, block, checksums


def analyze(n, q, c, block, checksums, draws=m.DRAWS, bootstrap=m.BOOT):
    name, _, _, _, _, cut = PANELS[n]
    split, validation_rng, test_rng = [
        np.random.default_rng(x) for x in np.random.SeedSequence([m.SEED, n]).spawn(3)]
    labels = split.permutation(np.unique(block))
    val = np.isin(block, labels[:len(labels)//2])
    test = ~val
    check(not set(block[val]).intersection(block[test]), "Shared source group across partitions")
    decisions = m.validate(q[val], c[val], block[val], validation_rng, draws=draws)
    report = m.evaluate(q[test], c[test], block[test], cut, decisions, test_rng, bootstrap=bootstrap)
    report.update(judges=list(PINS), missing=[0]*len(PINS), votes=int(c.sum()), threshold=cut,
                  single_vote_diagnostic=n == 99, validation_items=int(val.sum()), test_items=int(test.sum()),
                  validation_groups=len(set(block[val])), test_groups=len(set(block[test])),
                  validation_votes=int(c[val].sum()), test_votes=int(c[test].sum()),
                  inputs_sha256=dict(forecasts=checksums, counts=m.cv.sha(c.tolist()),
                                     group_order=m.cv.sha(block.tolist()), validation_mask=m.cv.sha(val.tolist())))
    return report


def adjust(panels, names):
    comparisons = [panels[name]["target_gain_sp"][key] for name in names for key in m.PRIMARY]
    for row, p in zip(comparisons, m.cv.holm([row["p"] for row in comparisons])):
        row.update(p_holm=float(p), positive=bool(row["estimate"] > 0 and p < .05))


def run(root):
    result = dict(seed=m.SEED, draws=m.DRAWS, bootstrap=m.BOOT, votes_per_draw=m.cv.BUDGET, folds=5,
                  grid=m.cv.GRID, selectors=m.SELECTORS, modes=m.MODES, target=m.TARGET, primary=m.PRIMARY,
                  holm_families={"multi_vote": ["xsumfaith", "frank"], "single_vote_diagnostic": ["arena"]},
                  panels={})
    for n, (name, *_) in PANELS.items():
        result["panels"][name] = analyze(n, *load(root, n))
    for names in result["holm_families"].values():
        adjust(result["panels"], names)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    check(__debug__, "Use Python without optimization to retain source checks")
    check(not args.output.exists(), "Use a fresh aggregate output path")
    data = json.dumps(run(args.root), sort_keys=True, indent=2, allow_nan=False)
    with args.output.open("x", encoding="utf-8") as file:
        file.write(data+"\n")
