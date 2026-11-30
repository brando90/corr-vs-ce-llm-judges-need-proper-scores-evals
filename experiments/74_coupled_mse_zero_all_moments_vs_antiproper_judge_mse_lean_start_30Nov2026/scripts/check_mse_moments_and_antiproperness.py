#!/usr/bin/env python3
"""Deterministic exact-fraction checks for Experiment 74:
Why E[(X - Y)^2] = 0 forces all moments k >= 1 to match, why positive MSE > 0
can leave the third moment unidentified, and why independent-draw judge MSE has
a positive lower bound under disagreement and can reward a distorted forecast.

Seed: 2026113074
"""
from __future__ import annotations

import random
import sys
from fractions import Fraction
from itertools import accumulate


SEED = 2026113074
NOISE_P = [(3, -2), (6, 0), (3, 2)]
NOISE_Q = [(8, -1), (4, 2)]


def joint_moments(rows: list[tuple[int, Fraction, Fraction]]) -> dict[str, object]:
    w_tot = Fraction(sum(w for w, _, _ in rows))
    ex = sum(w * x for w, x, _ in rows) / w_tot
    ey = sum(w * y for w, _, y in rows) / w_tot
    ex2 = sum(w * x * x for w, x, _ in rows) / w_tot
    ey2 = sum(w * y * y for w, _, y in rows) / w_tot
    exy = sum(w * x * y for w, x, y in rows) / w_tot
    mse = sum(w * (x - y) * (x - y) for w, x, y in rows) / w_tot
    var_x = ex2 - ex * ex
    var_y = ey2 - ey * ey
    cov = exy - ex * ey
    moments_x = [sum(w * (x ** k) for w, x, _ in rows) / w_tot for k in range(1, 7)]
    moments_y = [sum(w * (y ** k) for w, _, y in rows) / w_tot for k in range(1, 7)]
    return {
        "ex": ex,
        "ey": ey,
        "var_x": var_x,
        "var_y": var_y,
        "cov": cov,
        "mse": mse,
        "moments_x": moments_x,
        "moments_y": moments_y,
    }


def wasserstein2_sq_exact(
    rows: list[tuple[int, Fraction, Fraction]]
) -> Fraction:
    """Exact 1D W_2^2 for integer-weighted empirical rows via sorted atom pairing."""
    xs = sorted(x for w, x, _ in rows for _ in range(w))
    ys = sorted(y for w, _, y in rows for _ in range(w))
    assert len(xs) == len(ys) and len(xs) > 0
    return sum((a - b) * (a - b) for a, b in zip(xs, ys)) / Fraction(len(xs))


def cond_stats(counts: list[int]) -> dict[str, Fraction]:
    d = Fraction(sum(counts))
    mean = sum(Fraction(k * c) for k, c in enumerate(counts)) / d
    m2 = sum(Fraction(k * k * c) for k, c in enumerate(counts)) / d
    var = m2 - mean * mean
    return {"mean": mean, "var": var, "d": d}


def indep_pair_mse(q: list[int], p: list[int]) -> Fraction:
    dq = Fraction(sum(q))
    dp = Fraction(sum(p))
    total = Fraction(0)
    for x, qx in enumerate(q):
        for y, py in enumerate(p):
            total += Fraction(qx * py * (x - y) * (x - y))
    return total / (dq * dp)


def indicator_risks(q: list[Fraction], p: list[Fraction]) -> tuple[Fraction, Fraction]:
    """Enumerate the observed category for Brier and the normalized ordinal RPS."""
    thresholds = list(accumulate(q))[:-1]
    brier = sum(py * sum((qk - (k == y))**2 for k, qk in enumerate(q))
                for y, py in enumerate(p))
    rps = sum(py * sum((g - (y <= k))**2 for k, g in enumerate(thresholds))
              for y, py in enumerate(p)) / len(thresholds)
    return brier, rps


def check_coupled_zero(rng: random.Random) -> None:
    transform_rng = random.Random(SEED)
    for t in range(500):
        n = rng.randint(2, 6)
        rows = [
            (rng.randint(1, 5), Fraction(v), Fraction(v))
            for v in (rng.randint(-4, 4) for _ in range(n))
        ]
        st = joint_moments(rows)
        w2_sq = wasserstein2_sq_exact(rows)
        assert st["mse"] == w2_sq == 0 and st["moments_x"] == st["moments_y"], t
        transform = {x: transform_rng.randint(-100, 100) for _, x, _ in rows}
        assert sum(w * transform[x] for w, x, _ in rows) == sum(
            w * transform[y] for w, _, y in rows
        ), t
        # Change one positive-weight row to exercise the other side of the iff.
        w, x, y = rows[0]
        off_diagonal = [(w, x + 1, y), *rows[1:]]
        expected_cost = Fraction(w, sum(weight for weight, _, _ in rows))
        perturbed = joint_moments(off_diagonal)
        expanded = ((perturbed["ex"] - perturbed["ey"]) ** 2
                    + perturbed["var_x"] + perturbed["var_y"] - 2 * perturbed["cov"])
        assert perturbed["mse"] == expanded == expected_cost > 0, t
        assert wasserstein2_sq_exact(off_diagonal) <= expected_cost, t
    # Only the positive-weight support must be diagonal at zero paired MSE.
    null_row = [(1, Fraction(2), Fraction(2)), (0, Fraction(-3), Fraction(7))]
    assert joint_moments(null_row)["mse"] == wasserstein2_sq_exact(null_row) == 0
    # An explicit coupling of equal marginals can still have positive paired MSE.
    swapped = [(1, Fraction(0), Fraction(1)), (1, Fraction(1), Fraction(0))]
    assert joint_moments(swapped)["mse"] == 1 and wasserstein2_sq_exact(swapped) == 0
    print("PASS coupled_mse_zero_moments_1_to_6_and_W2: diagonal=500/500, perturbed=500/500, "
          "zero-weight off-diagonal row has no effect")


def check_marginal_witness() -> None:
    assert sum(w for w, _ in NOISE_P) == sum(w for w, _ in NOISE_Q) == 12
    e_p1 = sum(Fraction(w * v) for w, v in NOISE_P) / 12
    e_q1 = sum(Fraction(w * v) for w, v in NOISE_Q) / 12
    var_p = sum(Fraction(w * v * v) for w, v in NOISE_P) / 12 - e_p1 * e_p1
    var_q = sum(Fraction(w * v * v) for w, v in NOISE_Q) / 12 - e_q1 * e_q1
    e_p3 = sum(Fraction(w * (v ** 3)) for w, v in NOISE_P) / 12
    e_q3 = sum(Fraction(w * (v ** 3)) for w, v in NOISE_Q) / 12
    assert e_p1 == e_q1 == 0 and var_p == var_q == 2
    assert e_p3 == 0 and e_q3 == 2
    print(f"PASS same_marginal_2nd_moments_diff_3rd: E[P]=E[Q]=0 Var=2 E[P^3]={e_p3} E[Q^3]={e_q3}")


def scaled_joint_rows(noise: list[tuple[int, int]], delta: Fraction) -> list[tuple[int, Fraction, Fraction]]:
    """Product of uniform Y on {-1,+1} and independent noise, with X = Y + delta*noise."""
    return [(w, y + delta * e, Fraction(y)) for y in (-1, 1) for w, e in noise]


def check_scaled_witness() -> None:
    scale_rng = random.Random(SEED)
    scales = [Fraction(1), Fraction(1, 2), Fraction(1, 10)]
    scales.extend(Fraction(scale_rng.randrange(1, 21), scale_rng.randrange(1, 30))
                  for _ in range(100))
    for delta in scales:
        rows1 = scaled_joint_rows(NOISE_P, delta)
        rows2 = scaled_joint_rows(NOISE_Q, delta)
        st1 = joint_moments(rows1)
        st2 = joint_moments(rows2)
        w2_1 = wasserstein2_sq_exact(rows1)
        w2_2 = wasserstein2_sq_exact(rows2)
        assert st1["ex"] == st2["ex"] == 0
        assert st1["ey"] == st2["ey"] == 0 and st1["var_y"] == st2["var_y"] == 1
        for rows in (rows1, rows2):
            assert {y for _, _, y in rows} == {-1, 1}
            assert sum(w for w, _, y in rows if y == 1) == 12
            assert sum(w for w, _, y in rows if y == -1) == 12
        assert st1["var_x"] == st2["var_x"] == 1 + 2 * delta**2
        assert st1["cov"] == st2["cov"] == 1
        for st in (st1, st2):
            r_squared = st["cov"] ** 2 / (st["var_x"] * st["var_y"])
            assert r_squared == 1 / (1 + 2 * delta**2)
        assert st1["mse"] == st2["mse"] == 2 * delta * delta > 0
        assert w2_1 <= st1["mse"] and w2_2 <= st2["mse"]
        assert st1["moments_x"][2] == 0 and st2["moments_x"][2] == 2 * (delta ** 3)
    print("PASS positive_mse_same_joint_2nd_moments_diff_3rd: fixed Y uniform on {-1,1}, "
          "delta=1,1/2,1/10 and 100 seeded rational draws, Var(X)=1+2*delta^2, "
          "Cov=1, r^2=1/(1+2*delta^2)")


def check_item_action_risks(q: list[int], p: list[int]) -> None:
    """Compare the direct product-law risk with the scalar and label-constrained optima."""
    ps = cond_stats(p)
    qs = cond_stats(q)
    labels = range(len(q))
    direct_risk = indep_pair_mse(q, p)
    rhs = (qs["mean"] - ps["mean"]) ** 2 + qs["var"] + ps["var"]
    assert direct_risk == rhs, (q, p)
    mean = ps["mean"]
    for action in (mean, mean + Fraction(1, 3)):
        risk = sum(c * (action - y) ** 2 for y, c in enumerate(p)) / ps["d"]
        assert risk == ps["var"] + (action - mean) ** 2
    # Also check integer actions against the restricted minimum.
    label_risks = [
        sum(c * (a - y) ** 2 for y, c in enumerate(p)) / ps["d"]
        for a in labels
    ]
    for label, risk in enumerate(label_risks):
        assert risk == ps["var"] + (label - mean) ** 2
    distances = [(a - mean) ** 2 for a in labels]
    nearest_distance = min(distances)
    minimum = ps["var"] + nearest_distance
    assert min(label_risks) == minimum
    mixture = sum(q[a] * label_risks[a] for a in labels) / qs["d"]
    assert mixture == direct_risk and mixture >= minimum, (q, p)
    supported_on_nearest = all(d == nearest_distance for d, c in zip(distances, q) if c > 0)
    assert (mixture == minimum) == supported_on_nearest, (q, p)


def check_independent_judge(rng: random.Random) -> tuple[Fraction, Fraction]:
    valid = 0
    empty_laws = 0
    noiseless_laws = 0
    for t in range(500):
        m_items = rng.randint(2, 5)
        k_cats = 5
        item_w = [rng.randint(1, 4) for _ in range(m_items)]
        w_tot = Fraction(sum(item_w))
        p_items = [[rng.randint(0, 4) for _ in range(k_cats)] for _ in range(m_items)]
        q_items = [[rng.randint(0, 4) for _ in range(k_cats)] for _ in range(m_items)]
        # Ensure positive masses and at least one noisy item
        if any(sum(p) == 0 for p in p_items) or any(sum(q) == 0 for q in q_items):
            empty_laws += 1
            continue
        p_stats = [cond_stats(p) for p in p_items]
        e_cond_var = sum(Fraction(u) * ps["var"] for u, ps in zip(item_w, p_stats)) / w_tot
        if e_cond_var == 0:
            noiseless_laws += 1
            continue
        valid += 1
        mse_q = sum(
            Fraction(u) * indep_pair_mse(q, p)
            for u, q, p in zip(item_w, q_items, p_items)
        ) / w_tot
        mse_truth = sum(
            Fraction(u) * indep_pair_mse(p, p)
            for u, p in zip(item_w, p_items)
        ) / w_tot
        assert mse_truth == 2 * e_cond_var and mse_q >= e_cond_var > 0, t
        for q, p in zip(q_items, p_items):
            check_item_action_risks(q, p)
    # With no human disagreement, truthful sampling can attain zero risk.
    certain = [0, 2, 0]
    check_item_action_risks(certain, certain)
    assert indep_pair_mse(certain, certain) == cond_stats(certain)["var"] == 0
    # Concrete two-item anti-proper integer witness on {0, 1, 2}
    p_ex = [[1, 0, 1], [0, 2, 0]]  # item 0: (1/2, 0, 1/2) mean 1 var 1; item 1: (0, 1, 0) mean 1 var 0
    q_point = [[0, 2, 0], [0, 2, 0]]  # collapsed point mass at conditional mean m=1
    mse_point = (indep_pair_mse(q_point[0], p_ex[0]) + indep_pair_mse(q_point[1], p_ex[1])) / 2
    mse_true_ex = (indep_pair_mse(p_ex[0], p_ex[0]) + indep_pair_mse(p_ex[1], p_ex[1])) / 2
    assert mse_point == Fraction(1, 2) and mse_true_ex == Fraction(1)
    w2_point = sum(
        wasserstein2_sq_exact([(count, Fraction(1), Fraction(y)) for y, count in enumerate(p)])
        for p in p_ex
    ) / len(p_ex)
    assert w2_point == Fraction(1, 2)
    assert valid > 0
    print(f"PASS judge_indep_mse_decomposition_and_floor: valid={valid}/500 "
          f"(zero mass={empty_laws}, noiseless={noiseless_laws}), "
          f"integer-mean witness point={mse_point} < truth={mse_true_ex}, point W2^2={w2_point}, "
          "noiseless truthful risk=0")

    return mse_point, mse_true_ex


def check_false_claims(mse_point: Fraction, mse_truth: Fraction) -> None:
    assert mse_truth > mse_point > 0
    st1 = joint_moments(scaled_joint_rows(NOISE_P, Fraction(1)))
    st2 = joint_moments(scaled_joint_rows(NOISE_Q, Fraction(1)))
    assert st1["mse"] == st2["mse"] > 0 and st1["moments_x"][2] != st2["moments_x"][2]
    # The optimal scalar agrees for these two human laws, despite different second moments.
    noisy, point = cond_stats([1, 0, 1]), cond_stats([0, 2, 0])
    assert noisy["mean"] == point["mean"] == 1
    assert noisy["var"] + noisy["mean"]**2 == 2
    assert point["var"] + point["mean"]**2 == 1
    # For a uniform binary target both labels are equally far from the mean 1/2.
    # Every mixture of the labels ties truth. Predicting 1/2 requires a real action.
    binary = [1, 1]
    binary_truth = indep_pair_mse(binary, binary)
    real_mean = cond_stats(binary)["mean"]
    real_risk = ((real_mean - 0) ** 2 + (real_mean - 1) ** 2) / 2
    assert real_mean == binary_truth == Fraction(1, 2)
    assert real_risk == Fraction(1, 4)
    for categorical in ([1, 0], [0, 1], [1, 3]):
        assert cond_stats(categorical)["mean"] == Fraction(categorical[1], sum(categorical))
        assert indep_pair_mse(categorical, binary) == binary_truth
    # On the larger grid {0,1,2}, the two nearest labels tie. Label 2 is admissible
    # but raises risk as soon as it receives any positive mass.
    target = [1, 1, 0]
    for forecast in ([1, 0, 0], [0, 1, 0], [1, 3, 0]):
        assert indep_pair_mse(forecast, target) == binary_truth
    assert indep_pair_mse([1, 3, 1], target) > binary_truth
    print("PASS false_claims_rejected: universal truth optimality, attainable zero under noise, "
          "positive MSE identifies third moment, universal strict improvement on fixed labels "
          "(binary tie=1/2, real mean risk=1/4)")


def check_indicator_scores(rng: random.Random) -> None:
    n_brier = 0
    for _ in range(300):
        k_cats = rng.randint(2, 6)
        p_c = [rng.randint(0, 5) for _ in range(k_cats)]
        q_c = [rng.randint(0, 5) for _ in range(k_cats)]
        dp = sum(p_c)
        dq = sum(q_c)
        if dp == 0 or dq == 0:
            continue
        p_prob = [Fraction(c, dp) for c in p_c]
        q_prob = [Fraction(c, dq) for c in q_c]
        for forecast in (q_prob, p_prob):
            # Include q=p deliberately so zero-excess checks never rely on a chance match.
            brier, rps = indicator_risks(forecast, p_prob)
            brier_floor = 1 - sum(pk**2 for pk in p_prob)
            brier_excess = sum((qk - pk)**2 for qk, pk in zip(forecast, p_prob))
            cdf_p = list(accumulate(p_prob))[:-1]
            cdf_q = list(accumulate(forecast))[:-1]
            rps_floor = sum(f * (1 - f) for f in cdf_p) / (k_cats - 1)
            rps_excess = sum((g - f)**2 for g, f in zip(cdf_q, cdf_p)) / (k_cats - 1)
            assert brier - brier_floor == brier_excess and rps - rps_floor == rps_excess
            assert (brier_excess == 0) == (rps_excess == 0) == (forecast == p_prob)
            noisy = sum(pk > 0 for pk in p_prob) > 1
            assert (brier_floor > 0) == (rps_floor > 0) == noisy
            if brier_excess == 0:
                for m in range(1, 7):
                    assert sum(k**m * qk for k, qk in enumerate(forecast)) == sum(
                        k**m * pk for k, pk in enumerate(p_prob))
        n_brier += 1
    p_witness = [Fraction(1, 2), Fraction(0), Fraction(1, 2)]
    q_witness = [Fraction(0), Fraction(1), Fraction(0)]
    assert indicator_risks(p_witness, p_witness) == (Fraction(1, 2), Fraction(1, 4))
    assert indicator_risks(q_witness, p_witness) == (Fraction(2), Fraction(1, 2))
    # Both scores have zero truthful risk on a deterministic item. A forecast
    # can differ on a zero-weight item without changing either population risk.
    truth_risks = indicator_risks(q_witness, q_witness)
    other_risks = indicator_risks(p_witness, q_witness)
    assert truth_risks == (0, 0) and all(risk > 0 for risk in other_risks)
    item_weights = (1, 0)
    for item_risks in zip(truth_risks, other_risks):
        assert sum(w * risk for w, risk in zip(item_weights, item_risks)) == 0
    assert n_brier > 0
    print(f"PASS indicator_mse_Brier_and_normalized_RPS: valid pairs={n_brier}/300 "
          f"(zero mass={300-n_brier}), also truth on each; witness Brier truth=1/2, point=2; "
          "normalized RPS truth=1/4, point=1/2")


def main() -> int:
    if not __debug__:
        print("FAIL assertions disabled. Run Python without -O.", file=sys.stderr)
        return 1
    print(f"Exact Fraction checks, seed={SEED}")
    rng = random.Random(SEED)
    check_coupled_zero(rng)
    check_marginal_witness()
    check_scaled_witness()
    mse_point, mse_truth = check_independent_judge(rng)
    check_false_claims(mse_point, mse_truth)
    check_indicator_scores(rng)
    print("ALL 6 CHECK GROUPS PASSED")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError:
        print("FAIL exact-fraction check (see traceback for the failed assertion).", file=sys.stderr)
        raise
