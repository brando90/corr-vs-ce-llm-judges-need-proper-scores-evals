"""Exact check: a sampled score has lower Pearson correlation with a fresh human rating than the item mean,
but the same statement is false for Spearman and Kendall correlation.

Setting (all exact, Fractions; deterministic; standard library only).
  Two items, each with probability 1/2. A human rating Y given the item is drawn from p*(. | item):
    item A: Y = 1 with probability 1.
    item B: Y = 0 with probability 3/5 and Y = 3 with probability 2/5.
  Judge 1 outputs a sampled score S, a draw from p*(. | item) independent of Y given the item.
  Judge 2 outputs the item mean m(item) = E[Y | item]  (m(A) = 1, m(B) = 6/5).
  The correlation of a judge's score with the fresh human rating Y is computed on the population law
  (not on a sample): Pearson; Spearman (Pearson correlation of the mid-distribution ranks, which handles ties);
  Kendall tau-a and tau-b from the probability of concordant, discordant and tied pairs of two independent draws.

Printed claims (PASS/FAIL):
  1. Pearson: r(S, Y) = rho and r(m, Y) = sqrt(rho), where rho = Var(m) / Var(Y); so the sampled score is lower.
  2. Claimed-false: 'the sampled score has lower Spearman, Kendall tau-a and Kendall tau-b correlation than the item mean'
     fails: here the sampled score is higher on all three (and the item mean is negative).
  3. Exact-fraction check of the Pearson identities on 400 seeded random finite laws.
  4. A seeded search over small random finite laws (2 to 3 equally likely items, ratings on 0..3, probabilities in twelfths)
     finds further laws on which the sampled score has the higher Spearman correlation; the counts are printed.

Run:  python3 -I rank_correlation_counterexample.py     (exit 0 if every check passes, 1 otherwise)
"""
import math
import random
import sys
from fractions import Fraction as F

# item -> (probability, {rating: probability})
ITEMS = {"A": (F(1, 2), {1: F(1)}), "B": (F(1, 2), {0: F(3, 5), 3: F(2, 5)})}


def item_means(items):
    return {k: sum(v * p for v, p in dist.items()) for k, (_, dist) in items.items()}


def joint_sampled_vs_rating(items):
    """Law of (S, Y): S and Y are independent draws from p*(. | item) given the item."""
    joint = {}
    for _, (w, dist) in items.items():
        for s, ps in dist.items():
            for y, py in dist.items():
                joint[(s, y)] = joint.get((s, y), F(0)) + w * ps * py
    return joint


def joint_mean_vs_rating(items):
    """Law of (m, Y): m is the item mean, Y a draw from p*(. | item)."""
    means = item_means(items)
    joint = {}
    for k, (w, dist) in items.items():
        for y, py in dist.items():
            joint[(means[k], y)] = joint.get((means[k], y), F(0)) + w * py
    return joint


def marginal(joint, idx):
    out = {}
    for key, p in joint.items():
        out[key[idx]] = out.get(key[idx], F(0)) + p
    return out


def midrank(marg):
    """Mid-distribution function F(x-) + P(x)/2; Pearson correlation of these is the population Spearman correlation."""
    out, cum = {}, F(0)
    for x in sorted(marg):
        out[x] = cum + marg[x] / 2
        cum += marg[x]
    return out


def pearson_parts(joint, fx=lambda x: x, fy=lambda y: y):
    ex = sum(p * fx(a) for (a, b), p in joint.items())
    ey = sum(p * fy(b) for (a, b), p in joint.items())
    cov = sum(p * (fx(a) - ex) * (fy(b) - ey) for (a, b), p in joint.items())
    vx = sum(p * (fx(a) - ex) ** 2 for (a, b), p in joint.items())
    vy = sum(p * (fy(b) - ey) ** 2 for (a, b), p in joint.items())
    return cov, vx, vy


def pearson(joint):
    cov, vx, vy = pearson_parts(joint)
    return float(cov) / math.sqrt(float(vx * vy))


def spearman_parts(joint):
    rx, ry = midrank(marginal(joint, 0)), midrank(marginal(joint, 1))
    return pearson_parts(joint, lambda x: rx[x], lambda y: ry[y])


def spearman(joint):
    cov, vx, vy = spearman_parts(joint)
    return float(cov) / math.sqrt(float(vx * vy))


def spearman_order_key(joint):
    """Signed squared correlation preserves the order and is rational on these laws."""
    cov, vx, vy = spearman_parts(joint)
    return cov * abs(cov) / (vx * vy)


def kendall(joint):
    """Population Kendall tau-a and tau-b from two independent draws of the pair (score, rating)."""
    pairs = list(joint.items())
    concordant = discordant = tie_x = tie_y = F(0)
    for (a, b), p in pairs:
        for (c, d), q in pairs:
            weight = p * q
            if (a - c) * (b - d) > 0:
                concordant += weight
            elif (a - c) * (b - d) < 0:
                discordant += weight
            if a == c:
                tie_x += weight
            if b == d:
                tie_y += weight
    tau_a = concordant - discordant
    tau_b = float(tau_a) / math.sqrt(float((1 - tie_x) * (1 - tie_y)))
    return float(tau_a), tau_b


def rho_item(items):
    """Share of the rating variance that the item mean explains: Var(m) / Var(Y)."""
    j = joint_mean_vs_rating(items)
    cov, vx, vy = pearson_parts(j)
    return vx / vy, cov


def random_items(rng, n_items, n_levels, den=12):
    """A random finite law: n_items equally likely items; each has a rating distribution on 0..n_levels-1 in multiples of 1/den."""
    items = {}
    for k in range(n_items):
        cuts = sorted(rng.randint(0, den) for _ in range(n_levels - 1))
        probs = [F(b - a, den) for a, b in zip([0] + cuts, cuts + [den])]
        items[k] = (F(1, n_items), {v: p for v, p in enumerate(probs) if p > 0})
    return items


def reversal_search(seed=77, draws=3000):
    """Over random laws (positive between-item and positive within-item variance, at least two distinct score values),
    count those on which the sampled score has a HIGHER and those on which it has an EQUAL Spearman correlation with
    a fresh rating compared with the item mean. Returns (valid, higher, equal)."""
    rng = random.Random(seed)
    valid = higher = equal = 0
    for _ in range(draws):
        items = random_items(rng, rng.randint(2, 3), rng.randint(2, 4))
        sampled, mean = joint_sampled_vs_rating(items), joint_mean_vs_rating(items)
        var_between, var_rating = pearson_parts(mean)[1], pearson_parts(sampled)[2]
        if var_between == 0 or var_between == var_rating:
            continue
        if len(marginal(mean, 0)) < 2 or len(marginal(sampled, 0)) < 2:
            continue
        valid += 1
        a, b = spearman_order_key(sampled), spearman_order_key(mean)
        if a == b:
            equal += 1
        elif a > b:
            higher += 1
    return valid, higher, equal


def identity_check(seed=20261128, draws=400):
    """Exact-fraction check of the Pearson theorem on seeded random finite laws with positive variances.
    Returns (laws_checked, all_identities_hold)."""
    rng = random.Random(seed)
    checked, ok = 0, True
    for _ in range(draws):
        items = random_items(rng, rng.randint(2, 4), rng.randint(2, 5))
        sampled, mean = joint_sampled_vs_rating(items), joint_mean_vs_rating(items)
        cov_s, var_s, var_y = pearson_parts(sampled)
        cov_m, var_m, _ = pearson_parts(mean)
        if var_m == 0 or var_y == 0:
            continue
        checked += 1
        rho = var_m / var_y
        ok = ok and var_s == var_y and cov_s == var_m and cov_m == var_m
        ok = ok and (cov_s * cov_s) / (var_s * var_y) == rho * rho and (cov_m * cov_m) / (var_m * var_y) == rho
        ok = ok and (rho < 1) == (var_y - var_m > 0)
        if var_y - var_m > 0:
            ok = ok and pearson(sampled) < pearson(mean)
    return checked, ok


def main(out=print):
    fails = []

    def check(name, ok):
        out(("PASS " if ok else "FAIL ") + name)
        if not ok:
            fails.append(name)

    sampled, mean = joint_sampled_vs_rating(ITEMS), joint_mean_vs_rating(ITEMS)
    rho, _ = rho_item(ITEMS)
    out("== Two equally likely items; A: Y = 1 always; B: Y = 0 w.p. 3/5, Y = 3 w.p. 2/5 ==")
    out(f"item means: A = {item_means(ITEMS)['A']}, B = {item_means(ITEMS)['B']}; rho = Var(item mean) / Var(Y) = {rho} = {float(rho):.6f}")
    rows = {
        "Pearson": (pearson(sampled), pearson(mean)),
        "Spearman": (spearman(sampled), spearman(mean)),
        "Kendall tau-a": (kendall(sampled)[0], kendall(mean)[0]),
        "Kendall tau-b": (kendall(sampled)[1], kendall(mean)[1]),
    }
    out(f"{'correlation with a fresh rating Y':<36}{'sampled score S':>18}{'item mean':>14}")
    for name, (s, m) in rows.items():
        out(f"{name:<36}{s:>+18.4f}{m:>+14.4f}")
    out("")
    check("Pearson: the sampled score has correlation rho and the item mean has sqrt(rho), so the sampled score is lower",
          abs(rows["Pearson"][0] - float(rho)) < 1e-12 and abs(rows["Pearson"][1] - math.sqrt(float(rho))) < 1e-12
          and rows["Pearson"][0] < rows["Pearson"][1])
    reversed_on_all = all(rows[k][0] > rows[k][1] for k in ("Spearman", "Kendall tau-a", "Kendall tau-b"))
    check("claimed-false 'the sampled score has lower Spearman and Kendall correlation than the item mean' fails: it is higher on all three",
          reversed_on_all)
    check("the item mean has negative Spearman and Kendall correlation with the fresh rating here",
          rows["Spearman"][1] < 0 and rows["Kendall tau-a"][1] < 0 and rows["Kendall tau-b"][1] < 0)
    checked, identities_ok = identity_check()
    out(f"exact Pearson identities on {checked} of 400 seeded random finite laws with positive variances: "
        f"Cov(S,Y) = Cov(item mean,Y) = Var(item mean), Var(S) = Var(Y), r(S)^2 = rho^2, r(item mean)^2 = rho, and r(S) < r(item mean) whenever rho < 1")
    check("the Pearson identities hold exactly on every seeded random finite law", identities_ok and checked > 200)
    valid, higher, equal = reversal_search()
    out(f"seeded search (seed 77, 3000 draws): of {valid} valid draws, the sampled score has a higher Spearman correlation than the item mean on {higher}, "
        f"an equal one on {equal} and a lower one on {valid - higher - equal}")
    check("a seeded search finds draws with higher Spearman correlation for the sampled score", higher >= 1)
    if fails:
        out("FAILED: " + "; ".join(fails))
        return 1
    out("ALL CHECKS PASS (every check ran)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
