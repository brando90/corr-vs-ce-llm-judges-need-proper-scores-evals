"""Experiment 87 analysis (12-07-2026): joins the frozen Exp 86 forecasts to per-item human rating counts and writes results/*.csv|json.
Usage: python3 run87.py EXP86_FORECAST_DIR LABELS.json OUT_DIR
  EXP86_FORECAST_DIR = experiments/86_*/api/forecasts (primary forecasts, invalid outputs kept as uniform = Exp 28 rule)
  LABELS.json        = {item_id: {"counts": [...]}} rebuilt off-repo by experiments/86_*/scripts/prepare.py (ids are 'set/item')
Everything analytic is fixed in PROTOCOL.md. No judge call is made."""
import csv, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib87 import *

JUDGES = ("gpt-6-astra", "claude-opus-5-5", "kimi-k3", "glm-5.3", "deepseek-v4.1-flash")
COMPARATORS = ("pearson", "pcal", "uniform", "hist", "rps")
BOOT = 20000
ALL_BUDGETS = tuple(b for d in sorted(BUDGETS) for b in BUDGETS[d])


def load_forecasts(fdir):
    fc = {}
    for j in JUDGES:
        for line in open(Path(fdir) / f"{j}.jsonl"):
            r = json.loads(line)
            fc.setdefault((r["set"], j), {})[r["id"]] = (r["status"], r["p"])
    return fc


def cell_arrays(p, counts, groups, k, scores):
    """Per-item scores [N, 7 budgets, methods, 4] over the full budget grid (NaN where infeasible), and raw judge scores."""
    outs = []
    for d in sorted(BUDGETS):
        out, raw, cor, fold = run_set(p, counts, groups, k, d, scores)
        outs.append((out, cor))
    out = np.concatenate([o for o, _ in outs], axis=1)
    cor = np.concatenate([c for _, c in outs], axis=1)
    return out, raw, cor


def main(fdir, lab_path, out_dir):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    labels = json.loads(Path(lab_path).read_text())
    fc = load_forecasts(fdir)
    abs_rows, con_rows, cor_rows, status_rows, raw_rows = [], [], [], [], []
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 87, 999]))
    for ds, k in DATASETS.items():
        ids = sorted(i for i in labels if i.startswith(ds + "/"))
        counts = np.array([labels[i]["counts"] for i in ids], float)
        groups = ids                                         # each item is its own group
        scores = np.arange(counts.shape[1], dtype=float)
        for judge in JUDGES:
            f = fc[(ds, judge)]
            assert all(i in f for i in ids) and len(f) == len(ids), (ds, judge, len(f), len(ids))
            p = np.array([f[i][1] for i in ids], float)
            st = [f[i][0] for i in ids]
            status_rows.append([ds, judge, len(ids), st.count("valid") + st.count("valid_fallback_parse"), sum(s.startswith(("invalid", "refusal")) for s in st)])
            out, raw, cor = cell_arrays(p, counts, groups, k, scores)
            feas = [bi for bi in range(len(ALL_BUDGETS)) if not np.isnan(out[:, bi]).any()]
            for mi, m in enumerate(METHODS):
                for bi in feas:
                    abs_rows.append([ds, judge, ALL_BUDGETS[bi], m] + [f"{out[:, bi, mi, j].mean():.6f}" for j in range(4)])
                    cor_rows.append([ds, judge, ALL_BUDGETS[bi], m, f"{np.nanmean(cor[:, bi, mi, 0]):.4f}", f"{np.nanmean(cor[:, bi, mi, 1]):.4f}"])
            raw_rows.append([ds, judge] + [f"{raw[:, j].mean():.6f}" for j in range(4)])
            ce = out[:, feas, METHODS.index("ce"), :]
            for comp in COMPARATORS:
                cm = out[:, feas, METHODS.index(comp), :]
                for j, metric in enumerate(METRICS[:3]):
                    delta = cm[:, :, j] - ce[:, :, j]        # positive = CE better (lower score)
                    mean, lower, se = simultaneous_lower(delta, BOOT, rng)
                    m2, l2, _ = simultaneous_lower(-delta, BOOT, rng)      # positive = comparator better
                    for x, bi in enumerate(feas):
                        verdict = "ce_better" if lower[x] > 0 else ("comparator_better" if l2[x] > 0 else "indeterminate")
                        con_rows.append([ds, judge, ALL_BUDGETS[bi], metric, comp, f"{mean[x]:.6f}", f"{lower[x]:.6f}", f"{l2[x]:.6f}", f"{se[x]:.6f}", verdict])
            print(ds, judge, "done", flush=True)

    def w(name, header, rows):
        with open(out_dir / name, "w", newline="") as fh:
            c = csv.writer(fh); c.writerow(header); c.writerows(rows)
    w("scores_absolute.csv", ["dataset", "judge", "N", "method", "rps", "ce", "tvd", "top1"], abs_rows)
    w("contrasts.csv", ["dataset", "judge", "N", "metric", "comparator", "mean_comparator_minus_ce", "simultaneous_lower_ce_better", "simultaneous_lower_comparator_better", "bootstrap_se", "verdict"], con_rows)
    w("correlations.csv", ["dataset", "judge", "N", "method", "pearson_expected_vs_human_mean", "spearman_expected_vs_human_mean"], cor_rows)
    w("raw_judge_scores.csv", ["dataset", "judge", "rps", "ce", "tvd", "top1"], raw_rows)
    w("forecast_status.csv", ["dataset", "judge", "items", "valid", "invalid_or_refusal_uniform"], status_rows)


if __name__ == "__main__":
    main(*sys.argv[1:4])
