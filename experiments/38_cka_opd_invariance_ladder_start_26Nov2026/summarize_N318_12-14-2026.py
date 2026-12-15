"""Old vs new tables for the Exp 38 VeriBench invariance ladder (added 12-14-2026, post hoc, not preregistered)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "results_12-14-2026"
fz = json.load(open(HERE / "results.json"))["datasets"]["veribench_fsc_exp09"]
rp = json.load(open(D / "results_veribench_N250_frozen_reproduction.json"))["dataset"]["veribench_fsc_exp09"]
nw = json.load(open(D / "results_veribench_N318_12-14-2026.json"))["dataset"]["veribench_fsc_exp09"]
cols = [("Old (N=250, frozen file)", fz), ("Old reproduced here (N=250)", rp), ("New (N=318)", nw)]


def f(x, d=4):
    return "inf" if x in (None, "inf") else f"{x:.{d}f}"


def pm(p, key):
    b = p[key]
    if b["mean"] == float("inf") or b["lo"] is None:
        return "inf"
    return f"{f(b['mean'])} [{f(b['lo'])}, {f(b['hi'])}]"


L = ["| Quantity | " + " | ".join(c for c, _ in cols) + " |", "| --- | " + " | ".join("---" for _ in cols) + " |"]
L.append("| ratings / items / test items | " + " | ".join(f"{b['summary']['n_ratings']} / {b['summary']['n_items']} / {b['n_test']}" for _, b in cols) + " |")
L.append("| temperature chosen on validation CE | " + " | ".join(f(b["fit"]["temperature"], 2) for _, b in cols) + " |")
for t in ("identity", "sign_flip", "reversal_permutation", "cycle_permutation", "orthogonal", "shear"):
    for key, lab in (("rps", "RPS"), ("ce", "CE"), ("brier", "Brier"), ("sqrt_rps", "sqrt(RPS)")):
        L.append(f"| {t}: {lab} | " + " | ".join(pm(b["transforms"][t]["proper"], key) for _, b in cols) + " |")
    for key, lab in (("linear_cka", "linear CKA"), ("normalized_opd", "normalized OPD"), ("cca_sq", "CCA sum of squares"), ("pearson_expected_rating", "Pearson, expected rating (secondary)")):
        L.append(f"| {t}: {lab} | " + " | ".join(f(b["transforms"][t][key]) for _, b in cols) + " |")
L += ["", "| Conditional collapse (held-out test rows) | " + " | ".join(c for c, _ in cols) + " |", "| --- | " + " | ".join("---" for _ in cols) + " |"]
for key in ("linear_cka_uncollapsed", "linear_cka_collapsed", "normalized_opd_uncollapsed", "normalized_opd_collapsed", "pearson_uncollapsed", "pearson_collapsed"):
    L.append(f"| {key} | " + " | ".join(f(b["collapse"][key]) for _, b in cols) + " |")
for pk in ("proper_uncollapsed", "proper_pointmass"):
    for key in ("rps", "ce", "brier", "sqrt_rps"):
        L.append(f"| {pk}: {key} | " + " | ".join(pm(b["collapse"][pk], key) for _, b in cols) + " |")
(D / "comparison_tables_N318_12-14-2026.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
