"""Recompute Elangovan et al. (ICLR 2025, arXiv:2410.03775v3) App. A.8 Table 6 from their Table 5,
and their App. A.7 worked example from their Table 4.

What is printed (all deterministic, no randomness, standard library only):
  1. Table 6 recomputed from Table 5: Kendall tau-b, Spearman rho, the binned Jensen-Shannon quantity under
     (a) the natural-log square-root distance that scipy.spatial.distance.jensenshannon returns (the call in their App. A.7 code) and
     (b) Eq. 2's base-2 divergence, and Krippendorff's alpha (nominal, ordinal, interval) for each judge paired with the human medians.
  2. Krippendorff's alpha for four plausible data arrangements, to test whether any gives the printed -0.06 for both judges.
  3. The App. A.7 worked example (Table 4): the two bin values and the weighted total, both ways.
Each statement is printed as PASS or FAIL. A statement that the paper makes and that this script finds false
(the printed alpha, and the printed binned values being Eq. 2's base-2 divergence) is checked as a failing case:
PASS then means "the claim is false, as stated here".

Run:  python3 -I recompute_elangovan_table6.py        (exit 0 if every check passes, 1 otherwise)
"""
import itertools
import math
import statistics
import sys
from collections import Counter

# ---- Table 5 (App. A.8, p. 21): a toy data set of three items ----
T5_HUMAN = [[2, 2, 3], [1, 2, 2], [2, 3, 3]]  # three human labels per item
T5_MEDIAN = [2, 2, 3]  # the "human median (H)" column
T5_GOOD = [3, 1, 2]  # "Good model": one label per item
T5_POOR = [1, 3, 4]  # "Poor model"
T5_SCALE = [1, 2, 3, 4]
# ---- Table 6 as printed (App. A.8, p. 21): (good, poor) ----
T6_PRINTED = {"kendall": (0.00, 0.82), "spearman": (0.00, 0.87), "alpha": (-0.06, -0.06), "jsb": (0.56, 0.65)}
# ---- Table 4 (App. A.7, p. 19): the worked example; model gives two labels per item ----
T4_HUMAN = [[2, 2, 3], [1, 2, 2], [2, 3, 3]]
T4_MODEL = [[3, 2], [1, 1], [2, 2]]
T4_SCALE = [1, 2, 3]
# ---- values printed in App. A.7 for the worked example ----
A7_PRINTED = {"bin2": 0.31, "bin3": 0.56, "total": 0.39}


def distribution(values, scale):
    counts = Counter(values)
    return [counts.get(k, 0) / len(values) for k in scale]


def kl(p, q, log):
    return sum(a * log(a / b) for a, b in zip(p, q) if a > 0)


def js_divergence(p, q, log):
    """Jensen-Shannon divergence in the units of `log` (math.log: nats; math.log2: bits)."""
    m = [(a + b) / 2 for a, b in zip(p, q)]
    return 0.5 * kl(p, m, log) + 0.5 * kl(q, m, log)


def binned_jsd(human, machine, scale, log, root):
    """Their App. A.7 procedure. human[i]: the human labels of item i; machine[i]: the machine labels of item i
    (a list, possibly of length one). Items are binned by the median of their human labels; every human label and
    every machine label in a bin is pooled; the per-bin divergence is averaged with weights (items in bin)/(all items).
    root=True returns the average of square roots (what scipy.spatial.distance.jensenshannon returns);
    root=False returns the average of divergences (Eq. 2)."""
    bins = {}
    for h, m in zip(human, machine):
        key = statistics.median(h)
        bins.setdefault(key, ([], []))
        bins[key][0].extend(h)
        bins[key][1].extend(m)
    total = 0.0
    per_bin = {}
    for key, (hs, ms) in sorted(bins.items()):
        weight = sum(1 for h in human if statistics.median(h) == key) / len(human)
        div = js_divergence(distribution(hs, scale), distribution(ms, scale), log)
        value = math.sqrt(div) if root else div
        per_bin[key] = value
        total += weight * value
    return total, per_bin


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else math.nan


def spearman_rho(a, b):
    return pearson(ranks(a), ranks(b))


def kendall_tau_b(a, b):
    concordant = discordant = ties_a = ties_b = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            da, db = a[i] - a[j], b[i] - b[j]
            if da == 0 and db == 0:
                continue
            if da == 0:
                ties_a += 1
            elif db == 0:
                ties_b += 1
            elif da * db > 0:
                concordant += 1
            else:
                discordant += 1
    den = math.sqrt((concordant + discordant + ties_a) * (concordant + discordant + ties_b))
    return (concordant - discordant) / den if den else math.nan


def krippendorff_alpha(units, metric):
    """Krippendorff's alpha from a coincidence matrix. units: list of lists of values; units with fewer than two
    values are dropped; a unit with m values adds 1/(m-1) to each ordered pair of its values."""
    units = [u for u in units if len(u) >= 2]
    values = sorted({v for u in units for v in u})
    o = {(c, k): 0.0 for c in values for k in values}
    for u in units:
        m = len(u)
        for i, j in itertools.permutations(range(m), 2):
            o[(u[i], u[j])] += 1.0 / (m - 1)
    n_c = {c: sum(o[(c, k)] for k in values) for c in values}
    n = sum(n_c.values())

    def delta2(c, k):
        if metric == "nominal":
            return 0.0 if c == k else 1.0
        if metric == "interval":
            return float((c - k) ** 2)
        if metric == "ordinal":
            lo, hi = min(c, k), max(c, k)
            s = sum(n_c[g] for g in values if lo <= g <= hi) - (n_c[c] + n_c[k]) / 2
            return s * s
        raise ValueError(metric)

    d_o = sum(o[(c, k)] * delta2(c, k) for c in values for k in values) / n
    d_e = sum(n_c[c] * n_c[k] * delta2(c, k) for c in values for k in values if c != k) / (n * (n - 1))
    return 1 - d_o / d_e


def alpha_arrangements(model):
    """Four ways to lay Table 5 out for alpha; each returns a list of units (lists of values)."""
    return {
        "1 human median + model (2 values per item)": [[a, b] for a, b in zip(T5_MEDIAN, model)],
        "2 three human labels + model (4 values per item)": [h + [x] for h, x in zip(T5_HUMAN, model)],
        "3 each human label paired with model (9 two-value units)": [[a, x] for h, x in zip(T5_HUMAN, model) for a in h],
        "4 humans only (3 values per item)": [list(h) for h in T5_HUMAN],
    }


def table6_row(model):
    machine = [[v] for v in model]
    return {
        "kendall": kendall_tau_b(T5_MEDIAN, model),
        "spearman": spearman_rho(T5_MEDIAN, model),
        "jsb_sqrt_natural_log": binned_jsd(T5_HUMAN, machine, T5_SCALE, math.log, True)[0],
        "jsb_base2_divergence": binned_jsd(T5_HUMAN, machine, T5_SCALE, math.log2, False)[0],
        "alpha_nominal": krippendorff_alpha(alpha_arrangements(model)["1 human median + model (2 values per item)"], "nominal"),
        "alpha_ordinal": krippendorff_alpha(alpha_arrangements(model)["1 human median + model (2 values per item)"], "ordinal"),
        "alpha_interval": krippendorff_alpha(alpha_arrangements(model)["1 human median + model (2 values per item)"], "interval"),
    }


def a7_example():
    sqrt_total, sqrt_bins = binned_jsd(T4_HUMAN, T4_MODEL, T4_SCALE, math.log, True)
    div_total, div_bins = binned_jsd(T4_HUMAN, T4_MODEL, T4_SCALE, math.log2, False)
    return {"sqrt_total": sqrt_total, "sqrt_bins": sqrt_bins, "base2_total": div_total, "base2_bins": div_bins}


def main(out=print):
    fails = []

    def check(name, ok):
        out(("PASS " if ok else "FAIL ") + name)
        if not ok:
            fails.append(name)

    def close(a, b, tol=0.005):
        return abs(a - b) < tol

    good, poor = table6_row(T5_GOOD), table6_row(T5_POOR)

    out("== 1. Elangovan et al. App. A.8 Table 6 recomputed from Table 5 ==")
    for name, model, row in (("good", T5_GOOD, good), ("poor", T5_POOR, poor)):
        out(f"[{name}] model values {model} vs human median {T5_MEDIAN}")
        out(f"  Kendall tau-b                                 {row['kendall']:.4f}")
        out(f"  Spearman rho                                  {row['spearman']:.4f}")
        out(f"  JSb natural-log sqrt distance (scipy-style)   {row['jsb_sqrt_natural_log']:.4f}")
        out(f"  JSb base-2 divergence (Eq. 2 as printed)      {row['jsb_base2_divergence']:.4f}")
        out(f"  Krippendorff alpha nominal                    {row['alpha_nominal']:+.4f}")
        out(f"  Krippendorff alpha ordinal                    {row['alpha_ordinal']:+.4f}")
        out(f"  Krippendorff alpha interval                   {row['alpha_interval']:+.4f}")
    check("Table 6 Kendall tau-b: the printed 0.00 and 0.82 are reproduced",
          all(close(row["kendall"], printed) for row, printed in zip((good, poor), T6_PRINTED["kendall"])))
    check("Table 6 Spearman rho: the printed 0.00 and 0.87 are reproduced",
          all(close(row["spearman"], printed) for row, printed in zip((good, poor), T6_PRINTED["spearman"])))
    check("Table 6 binned JSD: the printed 0.56 and 0.65 are the natural-log square-root distance",
          all(close(row["jsb_sqrt_natural_log"], printed) for row, printed in zip((good, poor), T6_PRINTED["jsb"])))
    check("claimed-false 'the printed 0.56 and 0.65 are Eq. 2's base-2 divergence' fails: Eq. 2 gives 0.46 and 0.64",
          close(good["jsb_base2_divergence"], 0.46) and close(poor["jsb_base2_divergence"], 0.64)
          and all(not close(row["jsb_base2_divergence"], printed) for row, printed in zip((good, poor), T6_PRINTED["jsb"])))
    out("")

    out("== 2. Krippendorff alpha under four data arrangements (printed value: -0.06 for both judges) ==")
    reproduced = []
    for label in alpha_arrangements(T5_GOOD):
        out(label)
        for name, model in (("good", T5_GOOD), ("poor", T5_POOR)):
            units = alpha_arrangements(model)[label]
            out(f"   {name:<5} " + "  ".join(f"{m}={krippendorff_alpha(units, m):+.4f}" for m in ("nominal", "ordinal", "interval")))
    for label in alpha_arrangements(T5_GOOD):
        for metric in ("nominal", "ordinal", "interval"):
            if all(close(krippendorff_alpha(alpha_arrangements(m)[label], metric), printed)
                   for m, printed in zip((T5_GOOD, T5_POOR), T6_PRINTED["alpha"])):
                reproduced.append((label, metric))
    check("claimed-false 'the printed alpha of -0.06 for both judges is reproduced' fails: no arrangement and no metric gives it", not reproduced)
    out("")

    out("== 3. App. A.7 worked example (Table 4: items A, B, C; model labels [3,2], [1,1], [2,2]) ==")
    ex = a7_example()
    out(f"  per-bin natural-log square-root distance: bin 2 = {ex['sqrt_bins'][2]:.6f}, bin 3 = {ex['sqrt_bins'][3]:.6f}")
    out(f"  weighted total, natural-log square-root distance: {ex['sqrt_total']:.6f}")
    out(f"  weighted total, Eq. 2 base-2 divergence:          {ex['base2_total']:.6f}")
    rounded_bin_total = (2 * round(ex['sqrt_bins'][2], 2) + round(ex['sqrt_bins'][3], 2)) / 3
    out(f"  weighted sum of the rounded bin values 2/3 x 0.31 + 1/3 x 0.56 = {rounded_bin_total:.4f}")
    check("A.7: the printed bin values 0.31 and 0.56 are the natural-log square-root distances",
          close(ex["sqrt_bins"][2], A7_PRINTED["bin2"], 0.005) and close(ex["sqrt_bins"][3], A7_PRINTED["bin3"], 0.005))
    check("A.7: weighting the rounded bin distances gives 0.39 to two decimals; weighting the unrounded distances gives 0.40",
          round(rounded_bin_total, 2) == A7_PRINTED["total"] and round(ex["sqrt_total"], 2) == 0.40)
    check("A.7: the weighted square-root distance is 0.395605 and the weighted base-2 divergence is 0.246276",
          abs(ex["sqrt_total"] - 0.395605) < 5e-7 and abs(ex["base2_total"] - 0.246276) < 5e-7)
    out("")

    if fails:
        out("FAILED: " + "; ".join(fails))
        return 1
    out("ALL CHECKS PASS (every check ran)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
