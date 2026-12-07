"""Experiment 87 follow-up after QA (12-07-2026; post-hoc, not preregistered; see ../../QA_87_88_89_12-07-2026.md).
Two modes:
  python3 followup87.py descriptives RESULTS_DIR            reads the stored CSVs: the descriptives PROTOCOL.md promised, fixed-cell counts
  python3 followup87.py paired EXP86_FORECAST_DIR LABELS.json RESULTS_DIR   reruns the (deterministic) fits and bootstraps
        (a) raw judge forecast vs CE-fit, per cell, with the same simultaneous max-t rule as run87.py
        (b) the d=1 budgets (8..256) and the d=2 budget (512) as separate max-t families, for pearson, pcal and the raw forecast
Writes results/followup_*.csv and results/followup_*.md."""
import csv, collections, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib87 import *

ORDER = {"mhs_hate": "MHS", "wiki_toxicity": "Wikipedia Toxicity", "popquorn_offensiveness": "POPQUORN", "md_agreement": "MD-Agreement"}


def fmt(c):
    return f"{c['ce_better']}/{c['indeterminate']}/{c['comparator_better']}"


def descriptives(res):
    res = Path(res)
    sc = collections.defaultdict(dict)                      # (set, judge, N) -> method -> rps
    for r in csv.DictReader(open(res / "scores_absolute.csv")):
        sc[(r["dataset"], r["judge"], int(r["N"]))][r["method"]] = float(r["rps"])
    raw = {(r["dataset"], r["judge"]): float(r["rps"]) for r in csv.DictReader(open(res / "raw_judge_scores.csv"))}
    cells = sorted({(d, j) for d, j, _ in sc})
    Ns = sorted({n for _, _, n in sc})
    lines = ["# Experiment 87 follow-up tables (12-07-2026; descriptive, from stored CSVs)", ""]
    cross = {}
    for c in cells:
        feas = [n for n in Ns if (c[0], c[1], n) in sc]
        best = None
        for n in reversed(feas):
            s = sc[(c[0], c[1], n)]
            if s["pcal"] < s["ce"]:
                best = n
            else:
                break
        cross[c] = best
    vals = [v for v in cross.values() if v is not None]
    lines += ["## Smallest budget from which Pearson-then-calibrate has a lower mean RPS than CE-fit at every larger feasible budget (point estimates)", "",
              f"Cells with such a budget: {len(vals)} of {len(cells)}; median over those cells: {int(np.median(vals)) if vals else 'none'}.", "",
              "| set | judge | smallest sustained budget |", "|---|---|---|"]
    lines += [f"| {ORDER[d]} | {j} | {cross[(d, j)] if cross[(d, j)] is not None else 'none (CE-fit lower at the largest feasible N)'} |" for d, j in cells]
    con = [r for r in csv.DictReader(open(res / "contrasts.csv")) if r["metric"] == "rps" and r["comparator"] in ("pcal", "pearson") and int(r["N"]) <= 256]
    for key, title in (("dataset", "set"), ("judge", "judge")):
        lines += ["", f"## Verdict counts by {title}, RPS, N = 8 to 256, all feasible (cell, N) pairs: ce_better / indeterminate / comparator_better", "",
                  f"| {title} | vs raw Pearson-fit | vs Pearson-then-calibrate |", "|---|---|---|"]
        for k in sorted({r[key] for r in con}):
            row = [fmt(collections.Counter(r["verdict"] for r in con if r[key] == k and r["comparator"] == comp)) for comp in ("pearson", "pcal")]
            lines.append(f"| {ORDER.get(k, k)} | {row[0]} | {row[1]} |")
    lines += ["", "## Equal-weight pooling over the four sets (mean over sets of the mean over judges; RPS; N <= 128)", "",
              "| N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform | raw judge forecast |", "|---|---|---|---|---|---|---|---|"]
    meth = ("ce", "pearson", "pcal", "rps", "hist", "uniform")
    for n in [n for n in Ns if n <= 128]:
        per = [np.mean([np.mean([sc[(d, j, n)][m] for (d2, j) in cells if d2 == d]) for d in ORDER]) for m in meth]
        rawm = np.mean([np.mean([raw[(d, j)] for (d2, j) in cells if d2 == d]) for d in ORDER])
        lines.append(f"| {n} | " + " | ".join(f"{x:.4f}" for x in per) + f" | {rawm:.4f} |")
    lines += ["", "## Fixed cells: the 15 non-MHS cells at every budget (MHS has no N >= 256 cells), CE vs Pearson-then-calibrate, RPS: ce_better / indeterminate / pcal_better", "",
              "| N | all feasible cells | non-MHS cells only |", "|---|---|---|"]
    allc = [r for r in csv.DictReader(open(res / "contrasts.csv")) if r["metric"] == "rps" and r["comparator"] == "pcal"]
    for n in Ns:
        a = collections.Counter(r["verdict"] for r in allc if int(r["N"]) == n)
        b = collections.Counter(r["verdict"] for r in allc if int(r["N"]) == n and r["dataset"] != "mhs_hate")
        lines.append(f"| {n} | {fmt(a)} | {fmt(b)} |")
    lines += ["", "## Raw judge forecast vs CE-fit, mean RPS point estimates only (no interval): cells where the raw forecast has the lower mean RPS", "",
              "| N | cells | raw forecast lower | exact tie (to 6 decimals) | CE-fit lower |", "|---|---|---|---|---|"]
    for n in Ns:
        cs = [c for c in cells if (c[0], c[1], n) in sc]
        lo = sum(raw[c] < sc[(c[0], c[1], n)]["ce"] - 5e-7 for c in cs)
        tie = sum(abs(raw[c] - sc[(c[0], c[1], n)]["ce"]) <= 5e-7 for c in cs)
        lines.append(f"| {n} | {len(cs)} | {lo} | {tie} | {len(cs) - lo - tie} |")
    (res / "followup_descriptives_87.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def paired(fdir, lab_path, res):
    from run87 import JUDGES, load_forecasts, cell_arrays, BOOT
    res = Path(res)
    labels = json.loads(Path(lab_path).read_text())
    fc = load_forecasts(fdir)
    ALL = tuple(b for d in sorted(BUDGETS) for b in BUDGETS[d])
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 87, 1999]))
    rows = []
    for ds, k in DATASETS.items():
        ids = sorted(i for i in labels if i.startswith(ds + "/"))
        counts = np.array([labels[i]["counts"] for i in ids], float)
        scores = np.arange(counts.shape[1], dtype=float)
        for judge in JUDGES:
            f = fc[(ds, judge)]
            p = np.array([f[i][1] for i in ids], float)
            out, raw, cor = cell_arrays(p, counts, ids, k, scores)
            feas = [bi for bi in range(len(ALL)) if not np.isnan(out[:, bi]).any()]
            ce = out[:, :, METHODS.index("ce"), 0]
            comps = {"pearson": out[:, :, METHODS.index("pearson"), 0], "pcal": out[:, :, METHODS.index("pcal"), 0],
                     "raw_forecast": np.repeat(raw[:, [0]], len(ALL), axis=1)}
            fams = {"d1_only": [bi for bi in feas if ALL[bi] != 512], "d2_only": [bi for bi in feas if ALL[bi] == 512], "all_budgets": feas}
            for fam, fb in fams.items():
                if not fb:
                    continue
                for cname, cm in comps.items():
                    delta = cm[:, fb] - ce[:, fb]
                    mean, lower, se = simultaneous_lower(delta, BOOT, rng)
                    _, l2, _ = simultaneous_lower(-delta, BOOT, rng)
                    for x, bi in enumerate(fb):
                        v = "ce_better" if lower[x] > 0 else ("comparator_better" if l2[x] > 0 else "indeterminate")
                        rows.append([ds, judge, ALL[bi], fam, cname, f"{mean[x]:.6f}", f"{lower[x]:.6f}", f"{l2[x]:.6f}", v])
            print(ds, judge, "done", flush=True)
    with open(res / "followup_paired_rps.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["dataset", "judge", "N", "family", "comparator", "mean_comparator_minus_ce", "simultaneous_lower_ce_better", "simultaneous_lower_comparator_better", "verdict"])
        w.writerows(rows)
    lines = ["# Experiment 87 follow-up: raw forecast vs CE-fit and separate bootstrap families (RPS; post-hoc; ce_better / indeterminate / comparator_better)", ""]
    Ns = sorted({int(r[2]) for r in rows})
    for fam in ("d1_only", "d2_only", "all_budgets"):
        lines += [f"## family = {fam}", "", "| comparator | " + " | ".join(f"N={n}" for n in Ns) + " |", "|---|" + "---|" * len(Ns)]
        for cname in ("pearson", "pcal", "raw_forecast"):
            cells = []
            for n in Ns:
                c = collections.Counter(r[8] for r in rows if r[3] == fam and r[4] == cname and int(r[2]) == n)
                cells.append(fmt(c) if sum(c.values()) else "-")
            lines.append(f"| {cname} | " + " | ".join(cells) + " |")
        lines.append("")
    (res / "followup_tables_87.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1] == "descriptives":
        descriptives(sys.argv[2])
    else:
        paired(*sys.argv[2:5])
