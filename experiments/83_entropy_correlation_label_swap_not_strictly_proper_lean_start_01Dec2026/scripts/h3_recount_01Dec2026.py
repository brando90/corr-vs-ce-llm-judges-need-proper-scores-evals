"""Recount of the exploratory H3 in Experiment 83 from results/exp83_real_results.json.

Reads only the committed JSON. Pure Python (itertools, math, json). Deterministic.
Usage: python3 -I h3_recount_01Dec2026.py <path to exp83_real_results.json>
H3 compares, over forecaster pairs, the order given by entropy correlation (EC, higher is better)
with the order given by minus panel Brier (higher is better). A pair is TIED on a metric when the two
values differ by at most TOL (so floating-point noise does not create fake orderings).
"""
import itertools, json, math, sys

TOL = 1e-12
d = json.load(open(sys.argv[1]))
F = d["forecasters"]
names = list(F)


def count(names_subset):
    ec = {n: F[n]["EC"] for n in names_subset}
    nb = {n: -F[n]["panel_brier"] for n in names_subset}
    pairs = list(itertools.combinations(names_subset, 2))
    n0 = len(pairs)
    exact_ec = sum(1 for a, b in pairs if ec[a] == ec[b])
    noise_ec = sum(1 for a, b in pairs if ec[a] != ec[b] and abs(ec[a] - ec[b]) <= TOL)
    tied_ec = exact_ec + noise_ec
    tied_nb = sum(1 for a, b in pairs if abs(nb[a] - nb[b]) <= TOL)
    conc = disc = 0
    for a, b in pairs:
        de, dn = ec[a] - ec[b], nb[a] - nb[b]
        if abs(de) <= TOL or abs(dn) <= TOL:
            continue
        if de * dn > 0:
            conc += 1
        else:
            disc += 1
    n1, n2 = tied_ec, tied_nb  # pairs tied on one metric (no joint ties here; checked below)
    both = sum(1 for a, b in pairs if abs(ec[a] - ec[b]) <= TOL and abs(nb[a] - nb[b]) <= TOL)
    denom = math.sqrt((n0 - n1) * (n0 - n2))
    tau_b = (conc - disc) / denom if denom else float("nan")
    return dict(pairs=n0, exact_ec_ties=exact_ec, float_noise_ec_ties=noise_ec, ec_ties=tied_ec,
                brier_ties=tied_nb, joint_ties=both, untied=conc + disc, concordant=conc,
                discordant=disc, tau_b=round(tau_b, 4))


base = lambda s: s.split(" / ")[0]
honest = [n for n in names if " / " not in n and not n.startswith("p_hat_A")]
bases = [n for n in names if " / " not in n]
print("stored H3 line:", d["H3"])
print("all 18 forecasters :", count(names))
print("6 bases (identity) :", count(bases))
print("5 honest judges    :", count(honest))

# Check the sentence the amendment relies on: relabeled copies share EC with their base but have a worse panel Brier.
ok = True
for b in bases:
    for v in (" / cyclic", " / reverse"):
        c = b + v
        same_ec = abs(F[c]["EC"] - F[b]["EC"]) <= 1e-9
        worse = F[c]["panel_brier"] > F[b]["panel_brier"]
        ok &= same_ec and worse
        print(f"{c:45s} EC equal to base: {same_ec}  panel Brier {F[b]['panel_brier']:.4f} -> {F[c]['panel_brier']:.4f}  worse: {worse}")

# Per-claim checks: PASS or FAIL, exit status 1 if any fails.
all18 = count(names)
stored = d["H3"]
checks = [
    ("18 forecasters give C(18, 2) = 153 pairs", all18["pairs"] == 153),
    ("untied + EC-tied + Brier-tied - jointly tied = pairs", all18["untied"] + all18["ec_ties"] + all18["brier_ties"] - all18["joint_ties"] == all18["pairs"]),
    ("concordant + discordant = untied", all18["concordant"] + all18["discordant"] == all18["untied"]),
    ("the stored line (ec_exact_ties + untied_pairs) exceeds the number of pairs", stored["ec_exact_ties"] + stored["untied_pairs"] > all18["pairs"]),
    ("all relabeled copies share EC with their base and are worse on panel Brier", ok),
]
for label, passed in checks:
    print(("PASS  " if passed else "FAIL  ") + label)
sys.exit(0 if all(passed for _, passed in checks) else 1)

