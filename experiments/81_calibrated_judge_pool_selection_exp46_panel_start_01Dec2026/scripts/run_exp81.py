"""Experiment 81 main analysis (protocol ../PROTOCOL.md, commit e092800; open details ../ANALYSIS_DECISIONS.md).

Run from the repository root after scripts/verify_pins.py:
    python experiments/81_*/scripts/run_exp81.py --workers 8 [--out DIR] [--draws 200] [--outer 4000] [--sets ...]
CPU only, no model calls. Writes DIR/results/{draws_primary.csv.gz, cells.csv, pairs.csv, families.csv, hypotheses.json,
summary_tables.md, run_manifest.json}, DIR/figures/*.png (+ *_values.csv) and DIR/_build/outer_draws.csv.gz (gitignored).
DIR defaults to the experiment folder. Every output depends only on the seeds in PROTOCOL.md Section 4.2/5, not on --workers.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import multiprocessing as mp
import platform
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib81 as L  # noqa: E402  (sets the BLAS thread variables before numpy loads)
import numpy as np  # noqa: E402

_D = None


def _data():
    global _D
    if _D is None:
        _D = L.load()
    return _D


def _task(t):
    layer, regime, s, n, k = t
    d = _data()[s]
    ridx, kind, pool = L.REGIMES[regime]
    nidx = L.N_IDX[n]
    if layer == "P":
        rng = np.random.default_rng(L.seed_draw(ridx, d["index"], nidx, k))
        return L.run_draw(d, d["pools"][pool], kind, n, rng, full=True)
    rng = np.random.default_rng(L.seed_outer(ridx, d["index"], nidx, k))
    rows = L.outer_rows(d, rng)
    r = L.run_draw(d, d["pools"][pool], kind, n, rng, full=False, rows=rows)
    paths = L.PATHS_2WAY if kind == "2way" else L.PATHS_3WAY
    if r["skipped"]:
        return (1, 0, 0) + (np.nan,) * len(paths)
    return (0, r["n_used"], len(rows)) + tuple(r[f"{p}:regret"] for p in paths)


def grid_for(regime):
    return L.R3_GRID if L.REGIMES[regime][1] == "3way" else L.GRID


def sets_for(regime, sets):
    return [s for s in sets if regime not in ("R2n", "R3full") or s in L.NLI_DICES]


def gz_csv(path, rows, fields):
    buf = io.StringIO()
    import csv
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: L.fmt(r.get(k, "")) for k in fields})
    with open(path, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
        g.write(buf.getvalue().encode())


def summarize(prim, outer, sets):
    cells, pairs, cellmean = [], [], {}
    for regime in L.REGIMES:
        ridx, kind, _ = L.REGIMES[regime]
        paths = L.PATHS_2WAY if kind == "2way" else L.PATHS_3WAY
        for s in sets_for(regime, sets):
            for n in grid_for(regime):
                recs = sorted(prim[(regime, s, n)], key=lambda r: r["draw"])
                done = [r for r in recs if not r["skipped"]]
                R = len(done)
                W = L.boot_weights(R, L.B_BOOT, seed=L.seed_boot(ridx, L.SET_IDX[s], L.N_IDX[n])) if R else None
                base = dict(regime=regime, set=s, n_grid=n, draws_planned=len(recs), draws_completed=R, draws_skipped=len(recs) - R,
                            n_used=";".join(map(str, sorted({r["n_used"] for r in done}))),
                            groups_per_part=";".join(sorted({r["groups_per_part"] for r in done})),
                            path_B_fallback=sum(r["path_B_fallback"] for r in done))
                reg = {p: np.array([r[f"{p}:regret"] for r in done]) for p in paths}
                Sv = {p: np.array([r[f"{p}:S"] for r in done]) for p in paths}
                for p in paths:
                    row = dict(base, path=p)
                    m, lo, hi, _ = L.boot_stats(100 * reg[p], W)
                    row.update(regret_skill_pts=m, regret_lo=lo, regret_hi=hi)
                    cellmean[(regime, s, n, p)] = float(reg[p].mean())
                    m, lo, hi, _ = L.boot_stats(Sv[p], W)
                    row.update(primary_S=m, primary_S_lo=lo, primary_S_hi=hi)
                    for met in L.METRICS:
                        v = np.array([r[f"{p}:{met}"] for r in done])
                        m, lo, hi, _ = L.boot_stats(v, W)
                        row.update({met: m, f"{met}_lo": lo, f"{met}_hi": hi, f"{met}_n_undefined": int(np.isnan(v).sum())})
                    row["share_oracle_picked"] = float(np.mean([r[f"{p}:is_oracle"] for r in done]))
                    picks = [r[f"{p}:pick"] for r in done]
                    top = max(sorted(set(picks)), key=picks.count)
                    row.update(most_picked_judge=top, most_picked_share=picks.count(top) / R)
                    row["mean_base_risk_T"] = float(np.mean([r["base_risk_T"] for r in done]))
                    cells.append(row)
                od = outer.get((regime, s, n))
                if od is not None:
                    ok = od[:, 0] == 0
                    o_reg = {p: od[ok, 3 + i] for i, p in enumerate(paths)}
                    n_outer_ok, clipped = int(ok.sum()), int((od[ok, 1] < n).sum())
                for i, x in enumerate(paths):
                    for y in paths[i + 1:]:
                        if kind == "3way" and x.split("|")[1] != y.split("|")[1]:
                            continue
                        dr, dS = reg[x] - reg[y], Sv[x] - Sv[y]
                        m, lo, hi, draws = L.boot_stats(dr, W)
                        row = dict(regime=regime, set=s, n_grid=n, X=x, Y=y, draws_completed=R, mean_diff_regret=m,
                                   mean_diff_regret_pts=100 * m, lo=lo, hi=hi, p=L.boot_p(draws) if draws is not None else np.nan,
                                   mean_diff_S=float(dS.mean()) if R else np.nan)
                        if od is not None:
                            sec = L.secondary(dr, o_reg[x] - o_reg[y])
                            row.update(sec, outer_clipped_draws=clipped, outer_completed=n_outer_ok)
                        pairs.append(row)
    return cells, pairs, cellmean


def families(pairs):
    out = []
    idx = {(r["regime"], r["set"], r["n_grid"], r["X"], r["Y"]): r for r in pairs}
    for f, (regime, x, y, sets, grid) in L.FAMILIES.items():
        rows = []
        for s in sets:
            for n in grid:
                r = idx.get((regime, s, n, x, y))
                if r is None:
                    r0 = idx[(regime, s, n, y, x)]
                    r = dict(r0, X=x, Y=y, mean_diff_regret=-r0["mean_diff_regret"], mean_diff_regret_pts=-r0["mean_diff_regret_pts"],
                             lo=-r0["hi"], hi=-r0["lo"], mean_diff_S=-r0["mean_diff_S"])
                    for a, b in (("sa_lo", "sa_hi"), ("sb_lo", "sb_hi")):
                        if a in r0:
                            r[a], r[b] = -r0[b], -r0[a]
                    if "outer_mean" in r0:
                        r["outer_mean"] = -r0["outer_mean"]
                rows.append(dict(family=f, **{k: v for k, v in r.items()}))
        adj = L.holm([r["p"] for r in rows])
        for r, a in zip(rows, adj):
            r["holm_p"] = float(a)
            r["beats"] = L.beats(r)
            r["winner"] = {1: r["X"], -1: r["Y"], 0: "none"}[r["beats"]]
            prim_excl = r["lo"] > 0 or r["hi"] < 0
            for tag in ("sa", "sb"):
                lo, hi = r.get(f"{tag}_lo", np.nan), r.get(f"{tag}_hi", np.nan)
                r[f"{tag}_includes_zero_where_primary_excludes"] = ("missing" if not np.isfinite(lo) else
                                                                     int(prim_excl and lo <= 0 <= hi))
        out += rows
    return out


def tables_md(cells, fam, dec, sets):
    pct = lambda v: "n/a" if not np.isfinite(v) else f"{v:+.2f}"  # noqa: E731
    f3 = lambda v: "n/a" if not np.isfinite(v) else f"{v:.4f}"  # noqa: E731
    Lm = ["# Experiment 81 generated tables (12-01-2026)", "",
          "Generated by `scripts/run_exp81.py`; every number below is printed from `results/cells.csv` and `results/families.csv`. "
          "Regret is in skill points (100 x (test primary risk of the chosen, recalibrated judge minus that of the calibrated test oracle) / "
          "test primary risk of the pool base rate); lower is better, 0 = picked the oracle. Differences are X minus Y on the same draws; "
          "negative = X better. Intervals: percentile 95 percent, paired bootstrap over the 200 splits (B = 4,000). S-a / S-b: secondary "
          "outer group bootstrap intervals (ANALYSIS_DECISIONS.md D4).", ""]
    Lm += ["## Hypothesis decisions", "", "```json", json.dumps(dec, indent=1), "```", ""]
    for f, (regime, x, y, _, _) in L.FAMILIES.items():
        Lm += [f"## Family {f}: {regime}, {x} versus {y} (regret of {x} minus regret of {y}, skill points; negative = {x} better)", "",
               "set | n | mean diff [95% CI] | p | Holm p | winner (formal 'beats') | S-a interval | S-b interval | outer draws",
               "---|---|---|---|---|---|---|---|---"]
        for r in [r for r in fam if r["family"] == f]:
            sa = "missing" if not np.isfinite(r.get("sa_lo", np.nan)) else f"[{100*r['sa_lo']:+.2f}, {100*r['sa_hi']:+.2f}]"
            sb = "missing" if not np.isfinite(r.get("sb_lo", np.nan)) else f"[{100*r['sb_lo']:+.2f}, {100*r['sb_hi']:+.2f}]"
            Lm.append(f"{L.LABELS[r['set']]} | {r['n_grid']} | {pct(r['mean_diff_regret_pts'])} [{pct(100*r['lo'])}, {pct(100*r['hi'])}] | "
                      f"{r['p']:.4f} | {r['holm_p']:.4f} | {r['winner']} | {sa} | {sb} | {r.get('outer_completed', 'n/a')}")
        Lm.append("")
    cols = ["nrps", "ce", "tvd", "brier", "regret_skill_pts", "spearman", "pearson", "ind_accuracy", "top1_agreement", "share_oracle_picked"]
    for regime in L.REGIMES:
        Lm += [f"## Held-out metric panel of the chosen judge, regime {regime}", "",
               "Means over completed draws (test items of each split, every human rating). nRPS on nominal SNLI/MNLI-m is a diagnostic in "
               "the label order contradiction, neutral, entailment. Correlations: mean over draws where defined (count undefined in "
               "`cells.csv`).", ""]
        for s in sets_for(regime, sets):
            Lm += [f"### {L.LABELS[s]} (primary: {L.PRIMARY[s]})", "", "n | path | " + " | ".join(cols) + " | most picked judge (share)",
                   "---|---|" + "---|" * len(cols) + "---"]
            for r in [r for r in cells if r["regime"] == regime and r["set"] == s]:
                vals = [f3(r[c]) if c != "regret_skill_pts" else pct(r[c]) for c in cols]
                Lm.append(f"{r['n_grid']} | {r['path']} | " + " | ".join(vals) + f" | {r['most_picked_judge']} ({r['most_picked_share']:.2f})")
            Lm.append("")
    return "\n".join(Lm) + "\n"


def make_figures(cells, fam, out, sets, draws):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    (out / "figures").mkdir(exist_ok=True)
    # categorical slots of the validated dataviz reference palette (validate_palette.js: all checks pass, light mode); markers are
    # the secondary encoding required by its contrast warning, and figure_values.csv is the table view
    col = {"path_A": "#2a78d6", "path_B": "#eb6834", "path_C": "#1baf7a", "path_C_uncal": "#eda100", "path_D": "#e87ba4",
           "path_E": "#008300", "random_pick": "#4a3aa7"}
    mk = {"path_A": "o", "path_B": "s", "path_C": "^", "path_C_uncal": "v", "path_D": "D", "path_E": "P", "random_pick": "X"}
    name = {"path_A": "A: Pearson, then calibrate", "path_B": "B: 3-fold CV calibrated proper score", "path_C": "C: raw proper score, then calibrate",
            "path_C_uncal": "C_uncal: raw proper score, no calibration", "path_D": "D: accuracy, then calibrate",
            "path_E": "E: Spearman, then calibrate", "random_pick": "random pick, then calibrate"}
    vals = []
    for regime in ("R1", "R2", "R3"):
        ss = sets_for(regime, sets)
        ncol = 4
        nrow = -(-(len(ss) + 1) // ncol)
        fig, axes = plt.subplots(nrow, ncol, figsize=(4.2 * ncol, 3.6 * nrow), squeeze=False)
        axes = axes.ravel()
        paths = L.PATHS_2WAY if regime != "R3" else [f"{p}|nocal" for p in L.SEL]
        for c, s in enumerate(ss):
            ax = axes[c]
            for p in paths:
                rows = [r for r in cells if r["regime"] == regime and r["set"] == s and r["path"] == p]
                x = np.array([r["n_grid"] for r in rows], float)
                y = np.array([r["regret_skill_pts"] for r in rows])
                lo, hi = np.array([r["regret_lo"] for r in rows]), np.array([r["regret_hi"] for r in rows])
                b = p.split("|")[0]
                ax.errorbar(x * (1 + 0.03 * (list(col).index(b) - 3)), y, yerr=[y - lo, hi - y], marker=mk[b], ms=4, lw=1.5, capsize=2,
                            color=col[b], label=name[b].replace(", then calibrate", "") if regime == "R3" else name[b])
                for r in rows:
                    vals.append(dict(figure=f"regret_by_budget_{regime}", regime=regime, set=s, path=p, n=r["n_grid"],
                                     mean_regret_skill_pts=r["regret_skill_pts"], lo=r["regret_lo"], hi=r["regret_hi"]))
            ax.set_xscale("log")
            ax.set_xticks(grid_for(regime))
            ax.set_xticklabels([str(v) for v in grid_for(regime)])
            ax.minorticks_off()
            ax.grid(True)
            ax.set_title(f"{L.LABELS[s]} ({L.PRIMARY[s]})", fontsize=9)
            ax.set_xlabel("Label budget n (single human ratings; log scale)", fontsize=7.5)
            ax.set_ylabel("Held-out test regret of the chosen judge\n(skill points, lower is better, 0 = oracle)", fontsize=7.5)
            ax.tick_params(labelsize=7)
        handles, labels = axes[0].get_legend_handles_labels()
        for ax in axes[len(ss):]:
            ax.remove()  # empty slots hold the legend only (no data axis is left without a grid)
        fig.legend(handles, labels, loc="lower right", fontsize=8, bbox_to_anchor=(0.98, 0.08),
                   title="selection path (pre-calibrated pool, no recalibration)" if regime == "R3" else "selection path")
        fig.suptitle(f"Experiment 81, regime {regime}: mean regret over {draws} random group-disjoint splits per point "
                     "(95% paired-bootstrap interval over splits, B = 4,000)", fontsize=9)
        fig.tight_layout(rect=(0, 0, 1, 0.93))
        fig.savefig(out / "figures" / f"regret_by_budget_{regime}.png", dpi=110)
        plt.close(fig)
    fig, axes = plt.subplots(3, 1, figsize=(15, 11))
    for ax, f, title in zip(axes, ("F1", "F3", "F4"), ("Family F1 (regime R2): regret of path C minus regret of path A (Pearson, then calibrate)",
                                                       "Family F3 (regime R3, pre-calibrated pool, no recalibration): raw proper-score selection minus Pearson selection",
                                                       "Family F4 (regime R2): regret of path C minus regret of path B (3-fold CV calibrated proper score)")):
        rows = [r for r in fam if r["family"] == f]
        grid = L.R3_GRID if f == "F3" else L.GRID
        step = len(grid) + 1
        for k, s in enumerate(sets):
            rs = [r for r in rows if r["set"] == s]
            x = np.arange(len(rs)) + k * step
            y = np.array([r["mean_diff_regret_pts"] for r in rs])
            lo, hi = 100 * np.array([r["lo"] for r in rs]), 100 * np.array([r["hi"] for r in rs])
            sig = [r["beats"] != 0 for r in rs]
            ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt="none", ecolor="0.4", capsize=3)
            ax.scatter(x, y, c=["#e34948" if g else "0.25" for g in sig], marker="o", s=26, zorder=3)
            ax.text(k * step + (len(grid) - 1) / 2, 1.01, L.LABELS[s], transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=8)
            for r in rs:
                vals.append(dict(figure="paired_differences", regime=r["regime"], set=s, path=f"{r['X']} minus {r['Y']}", n=r["n_grid"],
                                 mean_regret_skill_pts=r["mean_diff_regret_pts"], lo=100 * r["lo"], hi=100 * r["hi"]))
        ax.axhline(0, color="k", lw=0.8)
        ax.set_xticks([k * step + i for k in range(len(sets)) for i in range(len(grid))])
        ax.set_xticklabels([str(n) for _ in sets for n in grid], fontsize=8)
        ax.grid(True)
        ax.set_title(title + "; red = Holm-significant formal win (either direction)", fontsize=9, pad=16)
        ax.set_xlabel("Label budget n (single human ratings), grouped by dataset", fontsize=8)
        ax.set_ylabel("Paired difference in held-out regret\n(skill points; negative = first-named better)", fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "figures" / "paired_differences_F1_F3_F4.png", dpi=110)
    plt.close(fig)
    L.write_csv(out / "figures" / "figure_values.csv", vals)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=Path, default=L.EXP)
    ap.add_argument("--draws", type=int, default=L.R_DRAWS)
    ap.add_argument("--outer", type=int, default=L.B_OUTER)
    ap.add_argument("--sets", nargs="*", default=L.SETS)
    a = ap.parse_args()
    out = a.out.resolve()
    for sub in ("results", "figures", "_build"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    sets = [s for s in L.SETS if s in a.sets]
    tasks = [("P", reg, s, n, k) for reg in L.REGIMES for s in sets_for(reg, sets) for n in grid_for(reg) for k in range(a.draws)]
    tasks += [("O", reg, s, n, k) for reg in ("R1", "R2", "R3") for s in sets for n in grid_for(reg) for k in range(a.outer)]
    print(f"{len(tasks)} tasks ({a.draws} primary draws and {a.outer} outer draws per cell)", flush=True)
    _data()
    if a.workers == 1:
        res = [_task(t) for t in tasks]
    else:
        with mp.get_context("fork").Pool(a.workers) as pool:
            res = []
            for i, r in enumerate(pool.imap(_task, tasks, chunksize=16)):
                res.append(r)
                if (i + 1) % 20000 == 0:
                    print(f"  {i + 1} of {len(tasks)} tasks", flush=True)
    prim, outer, prow = {}, {}, []
    for t, r in zip(tasks, res):
        layer, reg, s, n, k = t
        if layer == "P":
            rec = dict(regime=reg, set=s, n_grid=n, draw=k, **r)
            prim.setdefault((reg, s, n), []).append(rec)
            prow.append(rec)
        else:
            outer.setdefault((reg, s, n), []).append(r)
    outer = {k: np.array(v, float) for k, v in outer.items()}
    fields = list(dict.fromkeys(k for r in prow for k in r))
    gz_csv(out / "results" / "draws_primary.csv.gz", prow, fields)
    orows = []
    for (reg, s, n), arr in outer.items():
        paths = L.PATHS_2WAY if L.REGIMES[reg][1] == "2way" else L.PATHS_3WAY
        for k, v in enumerate(arr):
            orows.append(dict(regime=reg, set=s, n_grid=n, outer_idx=k, skipped=int(v[0]), n_used=int(v[1]), n_rows=int(v[2]),
                              **{f"{p}:regret": v[3 + i] for i, p in enumerate(paths)}))
    gz_csv(out / "_build" / "outer_draws.csv.gz", orows, list(dict.fromkeys(k for r in orows for k in r)))
    cells, pairs, cellmean = summarize(prim, outer, sets)
    L.write_csv(out / "results" / "cells.csv", cells)
    L.write_csv(out / "results" / "pairs.csv", pairs)
    full = sets == L.SETS
    fam = families(pairs) if full else []
    if full:
        L.write_csv(out / "results" / "families.csv", fam)
        dec = L.decide(fam, cellmean)
        dec["n_tests_per_family"] = {f: sum(1 for r in fam if r["family"] == f) for f in L.FAMILIES}
        (out / "results" / "hypotheses.json").write_text(json.dumps(dec, indent=1, default=float) + "\n")
        (out / "results" / "summary_tables.md").write_text(tables_md(cells, fam, dec, sets))
        make_figures(cells, fam, out, sets, a.draws)
    import matplotlib
    import scipy
    man = dict(protocol="PROTOCOL.md (commit e092800)", draws_per_cell=a.draws, outer_draws_per_cell=a.outer, bootstrap_draws=L.B_BOOT,
               sets=sets, regimes={k: dict(seed_regime_idx=v[0], split=v[1], pool=v[2]) for k, v in L.REGIMES.items()},
               judges={s: _data()[s]["judges"] for s in sets}, pools={s: {k: [_data()[s]["judges"][j] for j in v] for k, v in _data()[s]["pools"].items()} for s in sets},
               r2_excluded_from_forecast_qa=L.r2_excluded(), python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
               matplotlib=matplotlib.__version__,
               input_sha256={"labels.json": sha(L.BUILD / "e28prep" / "labels.json"),
                             "summeval_consistency.npz": sha(L.BUILD / "e23inputs" / "summeval_consistency.npz"),
                             "summeval_relevance.npz": sha(L.BUILD / "e23inputs" / "summeval_relevance.npz")},
               outer_draws_csv_gz_sha256=sha(out / "_build" / "outer_draws.csv.gz"))
    (out / "results" / "run_manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    if full:
        print(json.dumps({k: v for k, v in dec.items() if k.startswith("verdict")}, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
