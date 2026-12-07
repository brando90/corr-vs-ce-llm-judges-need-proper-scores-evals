"""Experiment 89 (12-07-2026): restate Exp 79's H79-3 human-floor closure on every panel with its stored 95% intervals, against BOTH floors.
Reads only stored Exp 79 output (results/h79_3_closure.csv); no model, no new fit.
Usage: python3 restate89.py EXP79_RESULTS_DIR OUT_DIR
Writes closure_restated.csv, closure_restated.md, summary.json, fig1_closure_vs_floors.png (grid on)."""
import csv, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CE_THRESHOLD, PEARSON_THRESHOLD, TOL = 0.75, 0.55, 1e-6
NAMES = {"chaosnli_snli": "SNLI", "chaosnli_mnli": "MNLI-m", "chaosnli_alphanli": "alphaNLI", "dices350": "DICES-350", "dices990": "DICES-990", "hs2": "HelpSteer2"}
METHODS = ("ce", "pearson", "pearson_logit_cal")
FLOORS = ("lovo", "bayes")


def status_vs(lo, hi, thr, direction):
    """'reached' = whole interval at or above thr; 'missed' = whole interval below thr; else 'unresolved'. direction 'up': claim is closure >= thr; 'down': claim is closure < thr."""
    if direction == "up":
        return "reached" if lo >= thr else ("missed" if hi < thr else "unresolved")
    return "below" if hi < thr else ("above" if lo >= thr else "unresolved")


def main(rdir, out_dir):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(Path(rdir) / "h79_3_closure.csv")))
    out = []
    for r in rows:
        u, v = float(r["uniform"]), float(r["value"])
        rec = {"dataset": r["dataset"], "panel": NAMES[r["dataset"]], "judge": r["judge"], "N_max": int(r["N_max"]), "metric": r["metric"], "method": r["method"],
               "ordinal": int(r["ordinal_K_ge_3"]), "uniform": u, "value": v}
        for fl, col in (("lovo", "lovo_floor"), ("bayes", "bayes_floor")):
            fv = float(r[col]); key = "closure_vs_" + fl
            stored = float(r[key])
            recomputed = (u - v) / (u - fv)
            assert abs(stored - recomputed) < TOL, (r["dataset"], r["method"], fl, stored, recomputed)      # integrity: stored closure = (uniform - score) / (uniform - floor)
            rec.update({fl + "_floor": fv, fl: stored, fl + "_lo": float(r[key + "_lo"]), fl + "_hi": float(r[key + "_hi"])})
        out.append(rec)
    summ = {"integrity": "stored closure equals (uniform - score) / (uniform - floor) to 1e-6 on all %d rows" % len(out)}
    for fl in FLOORS:
        ce = [x for x in out if x["method"] == "ce"]
        st = {x["panel"]: status_vs(x[fl + "_lo"], x[fl + "_hi"], CE_THRESHOLD, "up") for x in ce}
        pe = {x["panel"]: status_vs(x[fl + "_lo"], x[fl + "_hi"], PEARSON_THRESHOLD, "down") for x in out if x["method"] == "pearson" and x["ordinal"]}
        summ[fl] = {"ce_ge_75_status": st, "ce_reached": sum(v == "reached" for v in st.values()), "ce_missed": sum(v == "missed" for v in st.values()),
                    "ce_unresolved": sum(v == "unresolved" for v in st.values()), "of_ce": len(ce),
                    "raw_pearson_lt_55_status_ordinal": pe, "raw_pearson_below": sum(v == "below" for v in pe.values()), "of_pearson_ordinal": len(pe)}
    (out_dir / "summary.json").write_text(json.dumps(summ, indent=1))
    cols = ["panel", "judge", "N_max", "metric", "method", "uniform", "value", "lovo_floor", "lovo", "lovo_lo", "lovo_hi", "bayes_floor", "bayes", "bayes_lo", "bayes_hi"]
    with open(out_dir / "closure_restated.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(cols)
        for x in out:
            w.writerow([x[c] if isinstance(x[c], (str, int)) else f"{x[c]:.6f}" for c in cols])
    # markdown table for the CE and raw Pearson rows
    def cell(x, fl):
        return f"{x[fl]:.3f} [{x[fl + '_lo']:.3f}, {x[fl + '_hi']:.3f}]"
    md = ["| panel | judge | N_max | metric | CE vs LOVO [95%] | CE vs unbiased floor [95%] | raw Pearson vs LOVO [95%] | raw Pearson vs unbiased [95%] | Pearson-then-cal vs LOVO | vs unbiased |", "|---|---|---|---|---|---|---|---|---|---|"]
    by = {(x["dataset"], x["method"]): x for x in out}
    for ds in NAMES:
        c, p, q = by[(ds, "ce")], by[(ds, "pearson")], by[(ds, "pearson_logit_cal")]
        md.append(f"| {c['panel']} | {c['judge']} | {c['N_max']} | {c['metric']} | {cell(c, 'lovo')} | {cell(c, 'bayes')} | {cell(p, 'lovo')} | {cell(p, 'bayes')} | {cell(q, 'lovo')} | {cell(q, 'bayes')} |")
    (out_dir / "closure_restated.md").write_text("\n".join(md) + "\n")
    # figure: CE closure with 95% interval on every panel against both floors; grid on
    fig, ax = plt.subplots(figsize=(8, 4.6))
    xs = np.arange(len(NAMES))
    for off, fl, lab, col in ((-0.12, "lovo", "vs leave-one-vote-out floor", "#1f77b4"), (0.12, "bayes", "vs unbiased (U-statistic) floor", "#d62728")):
        ys = [by[(ds, "ce")][fl] for ds in NAMES]
        lo = [by[(ds, "ce")][fl] - by[(ds, "ce")][fl + "_lo"] for ds in NAMES]
        hi = [by[(ds, "ce")][fl + "_hi"] - by[(ds, "ce")][fl] for ds in NAMES]
        ax.errorbar(xs + off, ys, yerr=[lo, hi], fmt="o", color=col, capsize=3, label=lab)
    ax.axhline(CE_THRESHOLD, color="k", ls="--", lw=1, label="75% threshold (H79-3)")
    ax.set_xticks(xs); ax.set_xticklabels(list(NAMES.values()), rotation=20)
    ax.set_ylabel("share of uniform-to-floor gap closed by the CE judge at N_max")
    ax.set_title("Exp 89: CE closure with 95% intervals, both floors (from Exp 79 outputs)", fontsize=9)
    ax.grid(True); ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout(); fig.savefig(out_dir / "fig1_closure_vs_floors.png", dpi=150)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
