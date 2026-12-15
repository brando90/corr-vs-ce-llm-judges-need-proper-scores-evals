"""Build the old(250) vs new(318) table for the Exp 36 VeriBench native_main matrix (added 12-14-2026, post hoc)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
fz = json.load(open(HERE / "results.json"))["matrices"]["veribench_fsc_native_main"]
rp = json.load(open(HERE / "results_12-14-2026/results_veribench_native_main_N250_frozen_reproduction.json"))["matrix"]
nw = json.load(open(HERE / "results_12-14-2026/results_veribench_native_main_N318_12-14-2026.json"))["matrix"]


def f(x, d=4):
    return "inf" if x == "inf" or x is None else f"{x:.{d}f}"


def ci(block, key):
    c = block["ci"][key]
    return f"[{f(c['lo'])}, {f(c['hi'])}]" if c["lo"] is not None else "[n/a]"


lines = []
lines.append("| Head (objective) | Metric | Old (N=250, frozen file) | Old reproduced here (N=250) | New (N=318) |")
lines.append("| --- | --- | --- | --- | --- |")
for obj in ("ce", "brier", "rps", "pearson", "mse"):
    for m, label in (("rps", "RPS"), ("ce", "CE"), ("brier", "Brier"), ("sqrt_rps", "sqrt(RPS)")):
        cells = []
        for blk in (fz, rp, nw):
            row = blk["rows"][obj]
            cells.append(f"{f(row['point'][m])} {ci(row, m)}")
        lines.append(f"| {obj} | {label} | " + " | ".join(cells) + " |")
    for m, label in (("pearson_r", "Pearson r (secondary)"), ("spearman_rho", "Spearman rho (secondary)")):
        cells = []
        for blk in (fz, rp, nw):
            row = blk["rows"][obj]
            cells.append(f"{f(row['point'][m])} {ci(row, m)}")
        lines.append(f"| {obj} | {label} | " + " | ".join(cells) + " |")
lines.append("")
lines.append("| Reference forecast | Metric | Old frozen | Old reproduced | New |")
lines.append("| --- | --- | --- | --- | --- |")
for ref in ("uniform", "marginal"):
    for m in ("rps", "ce", "brier", "sqrt_rps"):
        lines.append(f"| {ref} (train-marginal for 'marginal') | {m} | {f(fz[ref]['point'][m])} | {f(rp[ref]['point'][m])} | {f(nw[ref]['point'][m])} |")
lines.append(f"| shuffle control (CE head, shuffled features) | CE | {f(fz['shuffle_ce'])} | {f(rp['shuffle_ce'])} | {f(nw['shuffle_ce'])} |")
lines.append("")
lines.append("| | Old (frozen) | New |")
lines.append("| --- | --- | --- |")
for k in ("n_items", "n_ratings", "ratings_per_item_min", "ratings_per_item_median", "ratings_per_item_max"):
    lines.append(f"| {k} | {fz['summary'][k]} | {nw['summary'][k]} |")
lines.append(f"| train / val / test items | {fz['n_train']} / {fz['n_val']} / {fz['n_test']} | {nw['n_train']} / {nw['n_val']} / {nw['n_test']} |")
(HERE / "results_12-14-2026" / "comparison_tables_N318_12-14-2026.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
