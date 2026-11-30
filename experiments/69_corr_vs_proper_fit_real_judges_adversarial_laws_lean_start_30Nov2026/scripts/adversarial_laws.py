"""Part 2: adversarial search over finite laws (population level, no data).

Question: when does "correlation-optimal readout, then affine least-squares recalibration"
give the same full forecast distribution as the Brier/RPS optimum (which is p* itself)?

Pipeline, for a finite law (items x with mass px, conditional laws p*(.|x) on 0..K-1):
  1. Pearson argmax over readouts is the set {a m + b : a > 0}, m = E[Y|x] (Lean: exp 68/69).
     We take a random member g = a m + b.
  2. Least-squares regression of Y on g over the joint law returns m exactly.
  3. A decoder D maps the recalibrated mean m(x) to a distribution on 0..K-1.
     Correlation carries no other information about p*(.|x), so a decoder is needed.
Decoders (fixed in advance, not fit to p*): 'bernoulli' (K = 2 only: (1-m, m)),
'binomial' (Binomial(K-1, m/(K-1))), 'maxent' (maximum-entropy law on 0..K-1 with mean m),
'oracle_by_mean' (in-hindsight: the px-weighted average of p* over items sharing the same m;
the best any decoder that sees only m can do).
"Match" = expected Brier (and RPS) of the decoded forecast equals the optimum within 1e-12.
Also: the Spearman variant (argmax = any strictly increasing h(m); we use h = m^3 after
shifting m to be positive) followed by the same least-squares step.
"""
from fractions import Fraction as F
import json
import math
import random
import sys
from pathlib import Path

SEED = 20261130_69
TOL = 1e-12
rng = random.Random(SEED)
OUT = Path(__file__).resolve().parents[1] / "results"


def rand_pmf(k, zero_prob=0.2):
    w = [0 if rng.random() < zero_prob else rng.randint(1, 9) for _ in range(k)]
    if sum(w) == 0:
        w[rng.randrange(k)] = 1
    s = sum(w)
    return [F(x, s) for x in w]


def brier_gap(px, P, Q):
    return float(sum(p * sum((F(q) - a) ** 2 if isinstance(q, F) else (q - float(a)) ** 2 for q, a in zip(Qx, Px))
                     for p, Px, Qx in zip(px, P, Q)))


def rps_gap(px, P, Q):
    tot = 0.0
    for p, Px, Qx in zip(px, P, Q):
        cp = cq = 0.0
        for k in range(len(Px) - 1):
            cp += float(Px[k]); cq += float(Qx[k])
            tot += float(p) * (cq - cp) ** 2
    return tot


def maxent(mean, K):
    """Maximum-entropy law on 0..K-1 with the given mean (exponential tilt of uniform)."""
    mu = float(mean)
    if mu <= 1e-15:
        return [1.0] + [0.0] * (K - 1)
    if mu >= K - 1 - 1e-15:
        return [0.0] * (K - 1) + [1.0]
    lo, hi = -60.0, 60.0
    for _ in range(200):
        lam = (lo + hi) / 2
        w = [math.exp(lam * k) for k in range(K)]
        m = sum(k * x for k, x in enumerate(w)) / sum(w)
        lo, hi = (lam, hi) if m < mu else (lo, lam)
    w = [math.exp(lam * k) for k in range(K)]
    s = sum(w)
    return [x / s for x in w]


def binomial(mean, K):
    n = K - 1
    t = F(mean) / n
    return [F(math.comb(n, k)) * t ** k * (1 - t) ** (n - k) for k in range(K)]


def ls_recalibrate(px, P, g, K):
    """Least-squares fit of Y on (1, g) over the joint law; returns fitted values (exact)."""
    vals = list(range(K))
    m = [sum(F(v) * a for v, a in zip(vals, Px)) for Px in P]
    Eg = sum(p * gi for p, gi in zip(px, g))
    EY = sum(p * mi for p, mi in zip(px, m))
    cov = sum(p * (gi - Eg) * (mi - EY) for p, gi, mi in zip(px, g, m))  # Cov(g, Y) = Cov(g, m)
    var = sum(p * (gi - Eg) ** 2 for p, gi in zip(px, g))
    slope = cov / var
    return [EY + slope * (gi - Eg) for gi in g], m


def run_family(K, n_laws, gen):
    rows = {d: dict(match_brier=0, match_rps=0, gaps=[]) for d in ("bernoulli", "binomial", "maxent", "oracle_by_mean")}
    ls_exact = 0; spearman_mean_match = 0; n = 0
    spearman_match_two_levels = 0  # matches where m takes at most 2 distinct values (any 2 points lie on a line)
    fixed_match_all_in_family = dict(binomial=[0, 0], maxent=[0, 0])  # [matches, matches whose every law equals the decoder's law]
    for _ in range(n_laws):
        nx = rng.randint(2, 6)
        w = [rng.randint(1, 9) for _ in range(nx)]
        px = [F(x, sum(w)) for x in w]
        P = gen(nx, K)
        m = [sum(F(v) * a for v, a in enumerate(Px)) for Px in P]
        if len(set(m)) == 1:
            continue
        n += 1
        a, b = F(rng.randint(1, 20), 7), F(rng.randint(-20, 20), 3)
        g = [a * mi + b for mi in m]
        mhat, _ = ls_recalibrate(px, P, g, K)
        ls_exact += mhat == m
        # Spearman variant: strictly increasing nonlinear h(m) = (m + 1)^3, then least squares
        h = [(mi + 1) ** 3 for mi in m]
        mh, _ = ls_recalibrate(px, P, h, K)
        spearman_mean_match += mh == m
        if mh == m and len(set(m)) <= 2:
            spearman_match_two_levels += 1
        # decoders
        groups = {}
        for i, mi in enumerate(m):
            groups.setdefault(mi, []).append(i)
        oracle = [None] * nx
        for mi, idx in groups.items():
            tot = sum(px[i] for i in idx)
            avg = [sum(px[i] * P[i][k] for i in idx) / tot for k in range(K)]
            for i in idx:
                oracle[i] = avg
        dec = {"oracle_by_mean": oracle, "maxent": [maxent(mi, K) for mi in mhat], "binomial": [binomial(mi, K) for mi in mhat]}
        if K == 2:
            dec["bernoulli"] = [[1 - mi, mi] for mi in mhat]
        for name, Q in dec.items():
            gb, gr = brier_gap(px, P, Q), rps_gap(px, P, Q)
            r = rows[name]
            r["match_brier"] += gb < TOL; r["match_rps"] += gr < TOL; r["gaps"].append(gb)
            if name in fixed_match_all_in_family and gb < TOL:
                fixed_match_all_in_family[name][0] += 1
                fixed_match_all_in_family[name][1] += all(
                    max(abs(float(q) - float(a)) for q, a in zip(Qx, Px)) < 1e-9 for Qx, Px in zip(Q, P))
    out = dict(K=K, n_laws=n, ls_recovers_mean_exactly=ls_exact, spearman_then_ls_recovers_mean=spearman_mean_match,
               spearman_matches_with_at_most_two_mean_values=spearman_match_two_levels,
               fixed_decoder_matches_where_every_item_law_is_in_family=fixed_match_all_in_family, decoders={})
    for name, r in rows.items():
        if not r["gaps"]:
            continue
        gs = sorted(r["gaps"])
        out["decoders"][name] = dict(match_brier=r["match_brier"], match_rps=r["match_rps"],
                                     min_brier_gap=gs[0], median_brier_gap=gs[len(gs) // 2])
    return out


def gen_random(nx, K):
    return [rand_pmf(K) for _ in range(nx)]


def gen_binomial_family(nx, K):
    return [binomial(F(rng.randint(0, 12 * (K - 1)), 12), K) for _ in range(nx)]


def gen_ties(nx, K):
    """Adversarial: pairs of items with the same mean but different laws (K >= 3)."""
    P = []
    while len(P) < nx:
        base = rand_pmf(K, 0.0)
        # mean-preserving spread: move mass eps from level 1 to levels 0 and 2 equally
        eps = min(base[1], F(1, 10))
        alt = list(base); alt[1] -= eps; alt[0] += eps / 2; alt[2] += eps / 2
        P += [base, alt]
    return P[:nx] if nx % 2 == 0 else P[:nx - 1] + [rand_pmf(K)]


def main():
    res = dict(seed=SEED, tolerance=TOL, families={})
    res["families"]["random_K2_control"] = run_family(2, 2000, gen_random)
    for K in (3, 4, 5):
        res["families"][f"random_K{K}"] = run_family(K, 2000, gen_random)
    res["families"]["binomial_family_K3_positive_control"] = run_family(3, 1000, gen_binomial_family)
    res["families"]["binomial_family_K5_positive_control"] = run_family(5, 1000, gen_binomial_family)
    res["families"]["mean_ties_K3_adversarial"] = run_family(3, 1000, gen_ties)
    OUT.mkdir(exist_ok=True)
    (OUT / "adversarial_laws.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    lines = ["| law family | laws | LS recovers m | Spearman+LS recovers m | decoder | Brier match | RPS match | min Brier gap | median Brier gap |", "|---|---|---|---|---|---|---|---|---|"]
    for fam, r in res["families"].items():
        for dname, d in r["decoders"].items():
            lines.append(f"| {fam} | {r['n_laws']} | {r['ls_recovers_mean_exactly']} | {r['spearman_then_ls_recovers_mean']} | {dname} | {d['match_brier']} | {d['match_rps']} | {d['min_brier_gap']:.3g} | {d['median_brier_gap']:.3g} |")
    lines.append("")
    lines.append("| law family | Spearman+LS matches | of which m has at most 2 values | fixed-decoder matches (binomial, maxent) | of which every item law is in the decoder family |")
    lines.append("|---|---|---|---|---|")
    for fam, r in res["families"].items():
        fm = r["fixed_decoder_matches_where_every_item_law_is_in_family"]
        lines.append(f"| {fam} | {r['spearman_then_ls_recovers_mean']} | {r['spearman_matches_with_at_most_two_mean_values']} | {fm['binomial'][0]}, {fm['maxent'][0]} | {fm['binomial'][1]}, {fm['maxent'][1]} |")
    (OUT / "adversarial_laws.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
