"""Experiment 88 analysis (12-07-2026): same local judges, native next-token probabilities vs verbalized probability vectors.
Does the CE-fit vs Pearson-fit advantage change sign with the elicitation FORMAT when the judge and the items are held fixed?
Usage: python3 run88.py LOCALJUDGES_DIR SUBSET_IDS.json LABELS.json OUT_DIR
  LOCALJUDGES_DIR = experiments/46_*/localjudges (<judge>_native.jsonl, <judge>_verbalized.jsonl)
  SUBSET_IDS.json = experiments/46_*/subset_ids.json (150 items per ChaosNLI/DICES set)
  LABELS.json     = Exp 28 labels ({id: {"counts": [...], "group": ...}}), rebuilt by experiments/78_*/scripts
Fitting and scoring are the Exp 87 code (lib87, a copy of Exp 28's lib28 with a skip rule); only the data join is new.
No judge call is made. Everything analytic is fixed in PROTOCOL.md."""
import csv, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / next(p.name for p in Path(__file__).resolve().parents[1].parent.iterdir() if p.name.startswith("87_")) / "scripts"))
from lib87 import *
import lib87

JUDGES = ("gemma-2-2b", "qwen2.5-1.5b", "qwen2.5-3b", "llama3.2-3b")      # verbalized valid rate >= 85% on the 750-item subset
SETS = {"chaosnli_snli": 10, "chaosnli_mnli": 11, "chaosnli_alphanli": 12, "dices350": 13, "dices990": 14}   # seed stream k
FORMATS = ("native", "verbalized")
MIN_ITEMS = 100
BOOT = 20000
OUT_BUDGETS = (8, 16, 32, 64, 128)
COMPARATORS = ("pearson", "pcal")


def load(dirpath, judge, fmt):
    r = {}
    for line in open(Path(dirpath) / f"{judge}_{fmt}.jsonl"):
        x = json.loads(line)
        r[x["id"]] = x
    return r


def paired_items(nat, ver, subset_ids):
    """Items of the subset where BOTH formats are valid for this judge (sorted, so the join is deterministic)."""
    return sorted(i for i in subset_ids if i in nat and i in ver and nat[i]["status"] == "valid" and ver[i]["status"] == "valid")


def feasible_scores(p, counts, groups, k, scores):
    out, raw, cor, fold = run_set(p, counts, groups, k, 1, scores)
    bs = BUDGETS[1]
    keep = [bi for bi, b in enumerate(bs) if b in OUT_BUDGETS and not np.isnan(out[:, bi]).any()]
    return out, raw, keep


def main(jdir, subset_path, lab_path, out_dir):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    labels = json.loads(Path(lab_path).read_text())
    subset = json.loads(Path(subset_path).read_text())
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 88, 999]))
    abs_rows, con_rows, int_rows, cor_rows, status_rows, raw_rows = [], [], [], [], [], []
    for ds, k in SETS.items():
        for judge in JUDGES:
            nat, ver = load(jdir, judge, "native"), load(jdir, judge, "verbalized")
            ids = paired_items(nat, ver, subset[ds])
            n_sub = len(subset[ds])
            status_rows.append([ds, judge, n_sub, sum(1 for i in subset[ds] if ver[i]["status"] == "valid"), len(ids), "used" if len(ids) >= MIN_ITEMS else "skipped_lt_%d_items" % MIN_ITEMS])
            if len(ids) < MIN_ITEMS:
                continue
            lib87._DRAWS.clear()      # the draw cache is keyed by (k, d, fold) only: items differ per judge here, so reset per (set, judge); both formats share the draws
            counts = np.array([labels[i]["counts"] for i in ids], float)
            groups = [labels[i]["group"] for i in ids]
            scores = np.arange(counts.shape[1], dtype=float)
            res = {}
            for fmt, src in (("native", nat), ("verbalized", ver)):
                p = np.array([src[i]["p"] for i in ids], float)
                out, raw, keep = feasible_scores(p, counts, groups, k, scores)
                res[fmt] = (out, keep)
                for mi, m in enumerate(METHODS):
                    for bi in keep:
                        abs_rows.append([ds, judge, fmt, len(ids), BUDGETS[1][bi], m] + [f"{out[:, bi, mi, j].mean():.6f}" for j in range(4)])
                raw_rows.append([ds, judge, fmt, len(ids)] + [f"{raw[:, j].mean():.6f}" for j in range(4)])
            keep = res["native"][1]
            assert keep == res["verbalized"][1]
            gaps = {}
            for fmt in FORMATS:
                out = res[fmt][0]
                ce = out[:, keep, METHODS.index("ce"), :]
                for comp in COMPARATORS:
                    cm = out[:, keep, METHODS.index(comp), :]
                    for j, metric in enumerate(METRICS[:3]):
                        delta = cm[:, :, j] - ce[:, :, j]            # positive = CE better
                        gaps[(fmt, comp, metric)] = delta
                        mean, lower, se = simultaneous_lower(delta, BOOT, rng)
                        m2, l2, _ = simultaneous_lower(-delta, BOOT, rng)
                        for x, bi in enumerate(keep):
                            verdict = "ce_better" if lower[x] > 0 else ("comparator_better" if l2[x] > 0 else "indeterminate")
                            con_rows.append([ds, judge, fmt, len(ids), BUDGETS[1][bi], metric, comp, f"{mean[x]:.6f}", f"{lower[x]:.6f}", f"{l2[x]:.6f}", verdict])
            for comp in COMPARATORS:
                for j, metric in enumerate(METRICS[:3]):
                    inter = gaps[("native", comp, metric)] - gaps[("verbalized", comp, metric)]   # positive = CE advantage larger in native
                    mean, lower, se = simultaneous_lower(inter, BOOT, rng)
                    m2, l2, _ = simultaneous_lower(-inter, BOOT, rng)
                    for x, bi in enumerate(keep):
                        v = "native_larger" if lower[x] > 0 else ("verbalized_larger" if l2[x] > 0 else "indeterminate")
                        int_rows.append([ds, judge, len(ids), BUDGETS[1][bi], metric, comp, f"{mean[x]:.6f}", f"{lower[x]:.6f}", f"{l2[x]:.6f}", v])
            print(ds, judge, len(ids), "done", flush=True)

    def w(name, header, rows):
        with open(out_dir / name, "w", newline="") as fh:
            c = csv.writer(fh); c.writerow(header); c.writerows(rows)
    w("scores_absolute.csv", ["dataset", "judge", "format", "items", "N", "method", "rps", "ce", "tvd", "top1"], abs_rows)
    w("contrasts.csv", ["dataset", "judge", "format", "items", "N", "metric", "comparator", "mean_comparator_minus_ce", "simultaneous_lower_ce_better", "simultaneous_lower_comparator_better", "verdict"], con_rows)
    w("format_interaction.csv", ["dataset", "judge", "items", "N", "metric", "comparator", "mean_gap_native_minus_verbalized", "simultaneous_lower_native_larger", "simultaneous_lower_verbalized_larger", "verdict"], int_rows)
    w("raw_judge_scores.csv", ["dataset", "judge", "format", "items", "rps", "ce", "tvd", "top1"], raw_rows)
    w("item_status.csv", ["dataset", "judge", "subset_items", "verbalized_valid", "both_valid_items", "cell"], status_rows)


if __name__ == "__main__":
    main(*sys.argv[1:5])
