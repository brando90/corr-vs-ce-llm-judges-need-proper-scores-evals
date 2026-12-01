#!/usr/bin/env python3
"""Experiment 79 (12-01-2026), stage 2a: extended Experiment 28 learning curves (panels 0-9 of PROTOCOL.md Section 5).

For each rating set (SNLI, MNLI-m, alphaNLI, DICES-350, DICES-990), depth d in {1, 5} and frozen frontier judge, this
re-runs Experiment 28's 5-fold group cross-validation with its exact fold and training-draw seeds (lib28.folds_of,
lib28.draw_training: SeedSequence([20261123, 200 + k, fold, d]), 200 nested draws per fold) and extends the budgets to
the smallest 4-fold training pool (PROTOCOL.md 4.2). Four selection methods on the frozen 27-transform head:
  ce                 transform minimizing individual-rating CE on the N training ratings (Exp 28 'ce');
  matched_proper     transform minimizing the encoding-matched proper score: Brier (SNLI, MNLI-m, alphaNLI) or nRPS (DICES);
  pearson            transform maximizing Pearson r between expected and mean training rating (Exp 28 'pearson');
  pearson_logit_cal  the Pearson transform, then Exp 29's continuous 1D scalar_cal map (lambda = 0.2) fitted on the same N
                     ratings (Exp 78 PROTOCOL.md Section 5 item 1, 'pearson_logit_cal_sameB', re-implemented here);
plus the uniform forecast. Training-loss denominators use n_eff = it.shape[1]. Every held-out item is scored against its
full crowd distribution; scores are averaged over the 200 draws. Also re-scores Exp 28's own ce, pearson and rps methods
at the original budgets with Exp 28's unfloored scorer, for a reproduction check against results/scores_absolute.csv.

Usage: python3 scripts/run_exp28_curves.py [--procs 10]   Writes data/derived/exp28_items_<set>_d<d>.npz and
results/exp28_pool_sizes.csv, results/exp28_reproduction_check.csv.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
E28 = next(HERE.parent.glob("28_*"))
sys.path.insert(0, str(E28 / "analysis"))
import lib28  # noqa: E402  (frozen Experiment 28 code: folds, draws, transforms, Exp 28 scorer)
import lib79  # noqa: E402

DERIVED = HERE / "data" / "derived"
LABELS = HERE / "data" / "prepared" / "exp28" / "labels.json"
FORECASTS = E28 / "forecasts" / "forecasts_11-23-2026.csv"
SETS = ("chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990")
MATCHED = {"chaosnli_snli": "brier", "chaosnli_mnli": "brier", "chaosnli_alphanli": "brier", "dices350": "nrps", "dices990": "nrps"}
EXTRA = {1: {"chaosnli_snli": (384,), "chaosnli_mnli": (384,), "chaosnli_alphanli": (), "dices350": (), "dices990": ()},
         5: {"chaosnli_snli": (640, 1280), "chaosnli_mnli": (640, 1280), "chaosnli_alphanli": (640,), "dices350": (640,), "dices990": (640,)}}
METHODS = ("ce", "matched_proper", "pearson", "pearson_logit_cal", "uniform")
PANEL_ID = {(s, d): i + (0 if d == 1 else 5) for i, s in enumerate(SETS) for d in (1, 5)}


def load_set(ds):
    labels = json.loads(LABELS.read_text())
    ids = [i for i in labels if i.startswith(ds + "/")]
    counts = np.array([labels[i]["counts"] for i in ids], float)
    groups = [labels[i]["group"] for i in ids]
    fc = {}
    for r in csv.DictReader(open(FORECASTS)):
        if r["id"].startswith(ds + "/"):
            fc.setdefault(r["judge"], {})[r["id"]] = [float(r[f"p{j}"]) for j in range(3) if r[f"p{j}"] != ""]
    judges = sorted(fc)
    P = {j: np.array([fc[j][i] for i in ids]) for j in judges}
    return ids, counts, groups, judges, P


def pool_sizes(ds):
    ids, counts, groups, _, _ = load_set(ds)
    fold = lib28.folds_of(groups, SETS.index(ds))
    return [int((fold != f).sum()) for f in range(lib28.FOLDS)]


def budgets_for(ds, d):
    pmin = min(pool_sizes(ds))
    return tuple(lib28.BUDGETS[d]) + EXTRA[d][ds] + (d * pmin,)


def select(Q, S, order, c, d, n, scores, matched):
    """Exp 28 fit_all with n_eff = it.shape[1] denominators, plus the matched-proper selection."""
    it = order[:, :n]
    cc = c[:, :n]
    n_eff = it.shape[1]
    logq = np.log(Q[it])
    ce_loss = -(cc[:, :, None, :] * logq).sum(-1).sum(1) / (n_eff * d)
    ce = lib28.first_min(ce_loss)
    hist = cc / d
    qq = Q[it]
    if matched == "brier":
        loss = ((qq * qq).sum(-1) - 2.0 * (qq * hist[:, :, None, :]).sum(-1) + 1.0).sum(1) / n_eff
    else:
        f = qq.cumsum(-1)[..., :-1]
        g = hist.cumsum(-1)[:, :, None, :-1]
        loss = (f * f + g * (1 - 2 * f)).mean(-1).sum(1) / n_eff
    mp = lib28.first_min(loss)
    f = qq.cumsum(-1)[..., :-1]
    g = hist.cumsum(-1)[:, :, None, :-1]
    rps = lib28.first_min((f * f + g * (1 - 2 * f)).mean(-1).sum(1) / n_eff)          # Exp 28 'rps' (reproduction only)
    m = S[it]
    y = (cc * scores).sum(-1) / d
    mc = m - m.mean(1, keepdims=True)
    yc = y - y.mean(1, keepdims=True)
    norm = np.linalg.norm(mc, axis=1) * np.linalg.norm(yc, axis=1)[:, None]
    valid = (np.ptp(m, axis=1) > lib28.TOL) & (np.ptp(y, axis=1)[:, None] > lib28.TOL) & (norm > 0)
    rho = np.divide((mc * yc[:, :, None]).sum(1), norm, out=np.full(norm.shape, -np.inf), where=valid)
    pe = (rho >= rho.max(-1, keepdims=True) - lib28.TOL).argmax(-1)
    pe[~valid.any(-1)] = 0
    return ce, mp, pe, rps, it, cc


def corr_rows(a, b, rank=False):
    if rank:
        a = rankdata(a, axis=1)
        b = rankdata(b)
    return lib28.corr_rows(a, b)


def run(task):
    ds, d = task
    k = SETS.index(ds)
    ids, counts, groups, judges, P = load_set(ds)
    N, K = counts.shape
    scores = np.arange(K, dtype=float)
    h = counts / counts.sum(1, keepdims=True)
    hm = h @ scores
    fold = lib28.folds_of(groups, k)
    budgets = budgets_for(ds, d)
    orig = set(lib28.BUDGETS[d])
    items = np.zeros((len(judges), N, len(budgets), len(METHODS), len(lib79.METRICS)))
    cors = np.zeros((len(judges), lib28.FOLDS, len(budgets), len(METHODS), 2))
    repro = []
    gmax = 0.0
    for f in range(lib28.FOLDS):
        test = np.flatnonzero(fold == f)
        pool = np.flatnonzero(fold != f)
        order, c = lib28.draw_training(counts, pool, d, k, f, lib28.DRAWS)
        for ji, judge in enumerate(judges):
            Q = lib28.transforms(P[judge])
            S = Q @ scores
            for bi, B in enumerate(budgets):
                n = B // d
                ce, mp, pe, rp, it, cc = select(Q, S, order, c, d, n, scores, MATCHED[ds])
                R = len(ce)
                qs = {name: Q[test][:, ix, :].transpose(1, 0, 2) for name, ix in (("ce", ce), ("matched_proper", mp), ("pearson", pe))}
                mtr = S[it][np.arange(R)[:, None], np.arange(it.shape[1])[None, :], pe[:, None]]
                mte = S[test][:, pe].T
                qs["pearson_logit_cal"], g = lib79.scalar_cal_batch(mtr, cc / d, mte, lam=0.2)
                gmax = max(gmax, g)
                qs["uniform"] = np.full((R, len(test), K), 1.0 / K)
                for mi, name in enumerate(METHODS):
                    q = qs[name]
                    items[ji, test, bi, mi, :] = lib79.score_all(q, h[test][None]).mean(0)
                    es = lib79.floor_probs(q) @ scores
                    cors[ji, f, bi, mi] = (corr_rows(es, hm[test]), corr_rows(es, hm[test], rank=True))
                if B in orig:   # reproduction of Exp 28's ce, pearson, rps with its own (unfloored) scorer
                    for name, ix in (("ce", ce), ("pearson", pe), ("rps", rp)):
                        q = Q[test][:, ix, :].transpose(1, 0, 2)
                        repro.append((ji, f, B, name, lib28.score(q, h[test][None]).mean(0).sum(0)))
    DERIVED.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(DERIVED / f"exp28_items_{ds}_d{d}.npz", items=items, cors=cors, budgets=np.array(budgets),
                        judges=np.array(judges), methods=np.array(METHODS), metrics=np.array(lib79.METRICS),
                        ids=np.array(ids), groups=np.array(groups), counts=counts, fold=fold)
    # reproduction table: item-mean over all N items of the per-fold sums
    agg = {}
    for ji, f, B, name, s in repro:
        agg.setdefault((ji, B, name), np.zeros(4))
        agg[(ji, B, name)] += s
    rows = [(ds, judges[ji], d, B, name, *(v / N)) for (ji, B, name), v in sorted(agg.items())]
    return ds, d, rows, gmax


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=10)
    a = ap.parse_args()
    with open(HERE / "results" / "exp28_pool_sizes.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["dataset", "fold0", "fold1", "fold2", "fold3", "fold4", "min_pool", "budgets_d1", "budgets_d5"])
        for ds in SETS:
            ps = pool_sizes(ds)
            w.writerow([ds, *ps, min(ps), " ".join(map(str, budgets_for(ds, 1))), " ".join(map(str, budgets_for(ds, 5)))])
    tasks = [(ds, d) for ds in SETS for d in (1, 5)]
    with Pool(a.procs) as pool:
        res = pool.map(run, tasks, chunksize=1)
    ref = {(r["dataset"], r["judge"], int(r["d"]), int(r["B"]), r["method"]): r for r in csv.DictReader(open(E28 / "results" / "scores_absolute.csv"))}
    out, worst = [], 0.0
    for ds, d, rows, gmax in res:
        print(f"{ds} d={d}: max calibrator |grad| = {gmax:.2e}")
        for ds_, judge, d_, B, name, rps, ce, tvd, top1 in rows:
            r = ref[(ds_, judge, d_, B, name)]
            diffs = [abs(float(r[m]) - v) for m, v in (("rps", rps), ("ce", ce), ("tvd", tvd), ("top1", top1))]
            worst = max(worst, max(diffs))
            out.append([ds_, judge, d_, B, name, f"{rps:.6f}", r["rps"], f"{ce:.6f}", r["ce"], f"{tvd:.6f}", r["tvd"], f"{max(diffs):.2e}"])
    with open(HERE / "results" / "exp28_reproduction_check.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["dataset", "judge", "d", "B", "method", "rps_exp79", "rps_exp28", "ce_exp79", "ce_exp28", "tvd_exp79", "tvd_exp28", "max_abs_diff"])
        w.writerows(out)
    print(f"Exp 28 reproduction: {len(out)} cells, largest absolute difference {worst:.2e} (Exp 28 CSV has 6 decimals)")


if __name__ == "__main__":
    main()
