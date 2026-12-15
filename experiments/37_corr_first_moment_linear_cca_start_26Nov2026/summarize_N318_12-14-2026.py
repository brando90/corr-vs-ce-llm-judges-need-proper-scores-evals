"""Old vs new tables for the Exp 37 VeriBench FSC block (added 12-14-2026, post hoc, not preregistered)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "results_12-14-2026"
fz = json.load(open(HERE / "results.json"))["datasets"]["veribench_fsc_exp09"]
fz_status = json.load(open(HERE / "results.json"))["veribench_fsc"]
br_all = json.load(open(D / "results_veribench_native250_bridge.json"))
nw_all = json.load(open(D / "results_veribench_N318_12-14-2026.json"))
rp_all = json.load(open(D / "results_veribench_frozen_reproduction_a57b33bc.json"))
cols = [("Old frozen (262 ratings, 106 items: native_main + warm-up/setN)", fz, fz_status),
        ("Old reproduced here from the 11-24 clone (same 262)", rp_all["dataset"], rp_all["veribench_fsc"]),
        ("Bridge: native_main only, 11-26 sync (250 ratings, 100 items)", br_all["dataset"], br_all["veribench_fsc"]),
        ("New: native_main, 12-14-2026 snapshot (318 ratings, 100 items)", nw_all["dataset"], nw_all["veribench_fsc"])]


def f(x, d=4):
    if x is None:
        return "n/a"
    if isinstance(x, str):
        return x
    return f"{x:.{d}f}"


def est(block, key):
    e = block["judge"]["panel"][key]
    c = e["ci"]
    return f"{f(e['estimate'])} [{f(c['lo'])}, {f(c['hi'])}]"


L = []
hdr = "| Quantity | " + " | ".join(c[0] for c in cols) + " |"
sep = "| --- | " + " | ".join("---" for _ in cols) + " |"
L += ["### Data", "", hdr, sep]
for key in ("n_items", "n_ratings", "n_raters", "ratings_per_item_median", "ratings_per_item_max", "items_with_at_least_3", "items_with_at_least_4"):
    L.append(f"| {key} | " + " | ".join(str(s.get(key)) for _, _, s in cols) + " |")
L.append("| train / val / test items | " + " | ".join(f"{b['n_train_items']} / {b['n_val_items']} / {b['n_test_items']}" for _, b, _ in cols) + " |")
L += ["", "### Held-out proper scores of the CE head (test items, item-cluster 95% interval, B=1000)", "", hdr, sep]
for key, lab in (("rps", "RPS"), ("ce", "CE"), ("tvd", "TVD (plug-in)"), ("brier", "Brier"), ("sqrt_rps", "sqrt(RPS)")):
    L.append(f"| {lab} | " + " | ".join(est(b, key) for _, b, _ in cols) + " |")
L.append("| Pearson, E[grade] vs item mean (secondary) | " + " | ".join(
    f"{f(b['judge']['panel']['pearson_expected_vs_item_mean'])} [{f(b['judge']['panel']['pearson_ci']['lo'])}, {f(b['judge']['panel']['pearson_ci']['hi'])}]" for _, b, _ in cols) + " |")
L.append("| Spearman, E[grade] vs item mean (secondary) | " + " | ".join(f(b["judge"]["panel"]["spearman_expected_vs_item_mean"]) for _, b, _ in cols) + " |")
L.append("| uniform CE log(6) | " + " | ".join(f(b["judge"]["panel"]["uniform_ce"]) for _, b, _ in cols) + " |")
L += ["", "### Invariance attacks on the CE head (max |change| of canonical correlations; held-out CE after the map)", "", hdr, sep]
for att in ("reversal", "roll_permutation", "sign_flip_raw", "orthogonal_mix"):
    cells = []
    for _, b, _ in cols:
        a = b["judge"]["attacks"][att]
        ce = a["scores"]["ce"]
        cells.append(f"max dCCA {a['max_abs_cca_difference']:.1e}; CE {f(ce['estimate'])}")
    L.append(f"| {att} | " + " | ".join(cells) + " |")
L += ["", "### Collapse of within-item spread (point mass minus add-one forecast; interval is item bootstrap)", "", hdr, sep]


def coll(b, key):
    c = b[key]
    if not c.get("available"):
        return f"unavailable (n={c.get('n_items')})"
    def one(prefix, d):
        ci = c[d]
        return f"{f(c[prefix])} [{f(ci['lo'])}, {f(ci['hi'])}]"
    return (f"n={c['n_items']}; RPS {one('rps_point_minus_pmf','rps_diff_ci')}; CE {one('ce_point_minus_pmf','ce_diff_ci')}; "
            f"Brier {one('brier_point_minus_pmf','brier_diff_ci')}; Pearson {one('pearson_collapsed_minus_spread','pearson_diff_ci')}")
for key, lab in (("collapse_loro_test", "leave-one-rater-out, held-out test"), ("collapse_loro_full", "leave-one-rater-out, all items"),
                 ("collapse_half_test", "half-split, held-out test"), ("collapse_half_full", "half-split, all items")):
    L.append(f"| {lab} | " + " | ".join(coll(b, key) for _, b, _ in cols) + " |")
L += ["", "### Moment check on held-out items (one-pair Pearson of two ratings; half-mean Pearson)", "", hdr, sep]
for key, lab in (("pearson_one_pair", "Pearson, one rating pair"), ("r2_linear", "linear R^2"), ("n_items_half_means", "items with a half-mean pair"), ("pearson_half_means", "Pearson of half means")):
    L.append(f"| {lab} | " + " | ".join(f(b["moment_test"][key]) for _, b, _ in cols) + " |")
(D / "comparison_tables_N318_12-14-2026.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
