"""Experiment 62 analysis (protocol: ../PROTOCOL.md, frozen in the commit that added it, before this script was run).

Replays Experiment 59 for ChaosNLI SNLI with the inner three-fold split of path B assigned by image group instead of by item.
Run:  python experiments/62_*/scripts/run_exp62.py [--workers 2]     (CPU, about a minute, no model calls)
Writes ../results/{draws_exp62.csv, shared_images.csv, summary.json, summary.md}.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXPS = HERE.parents[1]
sys.path.insert(0, str(next(EXPS.glob("59_*/scripts"))))
import run_exp59 as R  # noqa: E402  (frozen Experiment 59 script; also puts the shared helpers on sys.path)
import frozen as Z  # noqa: E402
from judge_scores import (apply_calibrator, base_rate_forecast, boot_weights, fit_calibrator, item_scores, pct_ci, risk)  # noqa: E402

NAME = "chaosnli_snli"
OUT = HERE.parent / "results"
MARGIN = R.MARGIN  # 0.005, Experiment 59's margin (half a point of skill)


def setup(name, ni, draw):
    """Replays Experiment 59's random stream up to the inner-fold assignment; returns everything one draw needs."""
    d = R._data()[name]
    si, K, counts, P, groups = d["index"], d["K"], d["counts"], d["P"], d["groups"]
    rng = np.random.default_rng(Z.seed(59, si, ni, draw))
    ug = sorted(set(groups))
    perm = rng.permutation(len(ug))
    pool = {ug[j] for j in perm[: len(ug) // 2]}
    in_pool = np.array([g in pool for g in groups])
    idxP, idxT = np.where(in_pool)[0], np.where(~in_pool)[0]
    n = min(R.GRID[ni], len(idxP))
    L = rng.choice(idxP, size=n, replace=False)
    y = np.array([rng.choice(Z.valid_ratings(d, i)) for i in L])
    folds_orig = rng.permutation(n) % 3
    folds_grp = grouped_folds([groups[i] for i in L], Z.seed(62, si, ni, draw))
    return dict(d=d, si=si, K=K, counts=counts, P=P, groups=groups, idxP=idxP, idxT=idxT, n=n, L=L, y=y, folds_orig=folds_orig, folds_grp=folds_grp)


def grouped_folds(group_of_item, seed_seq):
    """Distinct groups in random order, dealt round robin into three folds; every item follows its group."""
    ug = sorted(set(group_of_item))
    order = np.random.default_rng(seed_seq).permutation(len(ug))
    fold_of = {ug[j]: k % 3 for k, j in enumerate(order)}
    return np.array([fold_of[g] for g in group_of_item])


def shared_image_items(group_of_item, folds):
    """Number of labeled items whose group also has an item in another fold."""
    by = {}
    for g, f in zip(group_of_item, folds):
        by.setdefault(g, set()).add(int(f))
    return sum(1 for g, f in zip(group_of_item, folds) if len(by[g]) > 1)


def cv_score(qL, onehot, folds, rule):
    s = np.zeros(len(qL))
    for f in range(3):
        te = folds == f
        if te.any():
            s[te] = item_scores(apply_calibrator(fit_calibrator(qL[~te], onehot[~te]), qL[te]), onehot[te], rule)
    return s.mean()


def one_draw(name, ni, draw):
    st = setup(name, ni, draw)
    d, K, counts, P, n, L, y = st["d"], st["K"], st["counts"], st["P"], st["n"], st["L"], st["y"]
    idxP, idxT = st["idxP"], st["idxT"]
    rule = Z.PRIMARY[name]
    onehot = np.eye(K)[y]
    labels = np.arange(K)
    nj = len(Z.JUDGES)
    corr, raw_l, cal_t, cv_o, cv_g = (np.zeros(nj) for _ in range(5))
    for j in range(nj):
        qL = P[L, j, :]
        corr[j] = R.pearson_or_neg_inf(qL @ labels, y.astype(float))
        raw_l[j] = risk(qL, onehot, rule)
        cal_t[j] = risk(apply_calibrator(fit_calibrator(qL, onehot), P[idxT, j, :]), counts[idxT], rule)
        cv_o[j] = cv_score(qL, onehot, st["folds_orig"], rule)
        cv_g[j] = cv_score(qL, onehot, st["folds_grp"], rule)
    base = base_rate_forecast(counts[idxP])
    base_t = risk(np.tile(base, (len(idxT), 1)), counts[idxT], rule)
    pick = {"A": int(np.argmax(corr)), "B": int(np.argmin(cv_o)), "G": int(np.argmin(cv_g)), "C": int(np.argmin(raw_l)), "O": int(np.argmin(cal_t))}
    reg = {k: float((cal_t[pick[k]] - cal_t[pick["O"]]) / base_t) for k in "ABGC"}
    g_L = [st["groups"][i] for i in L]
    return dict(dataset=name, n_grid=R.GRID[ni], n_used=int(n), draw=draw, pick_A=pick["A"], pick_B=pick["B"], pick_Bgrouped=pick["G"], pick_C=pick["C"],
                pick_oracle=pick["O"], regret_A=reg["A"], regret_B=reg["B"], regret_Bgrouped=reg["G"], regret_C=reg["C"],
                oracle_skill=float(1 - cal_t[pick["O"]] / base_t),
                items_sharing_image_across_folds_orig=shared_image_items(g_L, st["folds_orig"]),
                items_sharing_image_across_folds_grouped=shared_image_items(g_L, st["folds_grp"]))


def _task(a):
    return one_draw(*a)


def integrity(rows):
    """Replayed quantities against Experiment 59's frozen draws.csv; returns (ok, max_abs_difference, n_compared, problems)."""
    ref = {}
    with open(next((EXPS).glob("59_*/results/draws.csv"))) as f:
        for r in csv.DictReader(f):
            if r["dataset"] == NAME:
                ref[(int(r["n_grid"]), int(r["draw"]))] = r
    mx, problems = 0.0, []
    for r in rows:
        q = ref.get((r["n_grid"], r["draw"]))
        if q is None:
            problems.append(("missing", r["n_grid"], r["draw"])); continue
        for a, b in (("regret_A", "regret_A"), ("regret_B", "regret_B"), ("regret_C", "regret_C"), ("oracle_skill", "oracle_skill")):
            mx = max(mx, abs(float(r[a]) - float(q[b])))
            if f"{float(r[a]):.10g}" != q[b]:  # same ten-significant-digit rounding as frozen.write_csv
                problems.append((a, r["n_grid"], r["draw"], f"{float(r[a]):.10g}", q[b]))
        for a in ("pick_A", "pick_B", "pick_C", "pick_oracle"):
            if int(r[a]) != int(q[a]):
                problems.append((a, r["n_grid"], r["draw"]))
        if int(r["n_used"]) != int(q["n_used"]):
            problems.append(("n_used", r["n_grid"], r["draw"]))
    return (not problems and len(rows) == len(ref)), mx, len(rows), problems


def summarize(rows):
    out = {}
    for ni, n in enumerate(R.GRID):
        r = sorted([x for x in rows if x["n_grid"] == n], key=lambda x: x["draw"])
        W = boot_weights(len(r), R.B, seed=Z.seed(62, 99, ni))
        bm = lambda v: (W @ v) / W.sum(1)  # noqa: E731
        a, bo, bg = (np.array([x[k] for x in r]) for k in ("regret_A", "regret_B", "regret_Bgrouped"))
        d_gb = bg - bo
        d_ab_o, d_ab_g = a - bo, a - bg
        out[n] = dict(draws=len(r),
                      draws_with_shared_image_across_inner_folds_original=int(sum(1 for x in r if x["items_sharing_image_across_folds_orig"] > 0)),
                      draws_with_shared_image_across_inner_folds_grouped=int(sum(1 for x in r if x["items_sharing_image_across_folds_grouped"] > 0)),
                      mean_items_sharing_image_original=float(np.mean([x["items_sharing_image_across_folds_orig"] for x in r])),
                      mean_regret_B_original=float(bo.mean()), mean_regret_B_grouped=float(bg.mean()),
                      mean_diff_grouped_minus_original=float(d_gb.mean()), diff_lo=pct_ci(bm(d_gb))[0], diff_hi=pct_ci(bm(d_gb))[1],
                      share_draws_B_pick_changes=float(np.mean([x["pick_B"] != x["pick_Bgrouped"] for x in r])),
                      mean_A_minus_B_original=float(d_ab_o.mean()), A_minus_B_original_lo=pct_ci(bm(d_ab_o))[0], A_minus_B_original_hi=pct_ci(bm(d_ab_o))[1],
                      mean_A_minus_B_grouped=float(d_ab_g.mean()), A_minus_B_grouped_lo=pct_ci(bm(d_ab_g))[0], A_minus_B_grouped_hi=pct_ci(bm(d_ab_g))[1],
                      mean_regret_A=float(a.mean()))
    immaterial = all(abs(v["mean_diff_grouped_minus_original"]) < MARGIN for v in out.values()) and all(
        np.sign(v["mean_A_minus_B_original"]) == np.sign(v["mean_A_minus_B_grouped"]) for v in out.values())
    return out, immaterial


def write_md(res, immaterial, ok, mx, ncmp):
    L = ["# Experiment 62 results: Experiment 59 with SNLI inner folds grouped by image (post hoc sensitivity run)", "",
         f"Integrity check against Experiment 59's `draws.csv` ({ncmp} SNLI draws): **{'PASSED' if ok else 'FAILED'}**: identical judge picks, and regrets and oracle skill identical after the ten-significant-digit rounding that the saved file uses (largest unrounded difference {mx:.2e}).", "",
         "Data: ChaosNLI SNLI (600 items; items that share an image form one group), 200 splits per budget, the same pool, labeled items and sampled ratings as Experiment 59. Regret = calibrated test risk of the chosen judge minus the oracle judge's, divided by the base-rate risk (lower is better; 0.01 is one point of skill). Path A selects by Pearson correlation on the labeled items, path B by the cross-validated recalibrated proper score (inner folds by item as in Experiment 59, or by image here). Intervals are 95% percentile intervals over the 200 splits (4,000 resamples); the run is post hoc.", "",
         "| Budget n | Splits with an image shared across inner folds (original) | Mean regret of path B, original folds | Mean regret of path B, grouped folds | Mean difference (grouped minus original; positive means grouped folds choose worse judges) | 95% interval | Share of splits where B's pick changes | Mean of A minus B, original | Mean of A minus B, grouped |",
         "|---|---|---|---|---|---|---|---|---|"]
    for n, v in res.items():
        L.append(f"| {n} | {v['draws_with_shared_image_across_inner_folds_original']} of {v['draws']} | {v['mean_regret_B_original']:.4f} | {v['mean_regret_B_grouped']:.4f} | {v['mean_diff_grouped_minus_original']:+.4f} | [{v['diff_lo']:+.4f}, {v['diff_hi']:+.4f}] | {v['share_draws_B_pick_changes']:.3f} | {v['mean_A_minus_B_original']:+.4f} | {v['mean_A_minus_B_grouped']:+.4f} |")
    L += ["", f"Decision rule of the protocol (absolute mean difference below {MARGIN} at all four budgets, and the sign of the mean of A minus B unchanged): **{'immaterial' if immaterial else 'material'}**.", "",
          "Limits: one data set, 200 splits per budget, intervals over splits not items, no multiplicity correction, post hoc; it tests one source of leakage only."]
    (OUT / "summary.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=2); a = ap.parse_args()
    tasks = [(NAME, ni, dr) for ni in range(len(R.GRID)) for dr in range(R.R_DRAWS)]
    with Pool(a.workers) as p:
        rows = p.map(_task, tasks, chunksize=10)
    OUT.mkdir(exist_ok=True)
    ok, mx, ncmp, problems = integrity(rows)
    print("integrity", "PASSED" if ok else "FAILED", f"max abs diff {mx:.2e}", f"draws {ncmp}", problems[:5])
    if not ok:
        print("INVALID RUN: replay does not reproduce Experiment 59; nothing else is reported."); sys.exit(1)
    Z.write_csv(OUT / "draws_exp62.csv", rows)
    res, immaterial = summarize(rows)
    Z.write_csv(OUT / "shared_images.csv", [dict(n_grid=n, draws=v["draws"], draws_with_shared_image_original=v["draws_with_shared_image_across_inner_folds_original"],
                                                 draws_with_shared_image_grouped=v["draws_with_shared_image_across_inner_folds_grouped"], mean_items_sharing_image_original=v["mean_items_sharing_image_original"]) for n, v in res.items()])
    (OUT / "summary.json").write_text(json.dumps(dict(integrity=dict(passed=ok, max_abs_diff=mx, draws=ncmp), decision_immaterial=bool(immaterial), per_budget=res), indent=2, default=float) + "\n")
    write_md(res, immaterial, ok, mx, ncmp)
    for n, v in res.items():
        print(n, f"shared-image draws {v['draws_with_shared_image_across_inner_folds_original']}/200", f"B orig {v['mean_regret_B_original']:.4f} grouped {v['mean_regret_B_grouped']:.4f}",
              f"diff {v['mean_diff_grouped_minus_original']:+.4f} [{v['diff_lo']:+.4f},{v['diff_hi']:+.4f}]", f"A-B orig {v['mean_A_minus_B_original']:+.4f} grouped {v['mean_A_minus_B_grouped']:+.4f}")
    print("decision:", "immaterial" if immaterial else "material")


if __name__ == "__main__":
    main()
