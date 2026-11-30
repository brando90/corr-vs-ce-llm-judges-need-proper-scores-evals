"""Deterministic numerical checks for all 6 IRT theorem groups (Seed 20261130_72).

Tests every theorem on random instances (exact Fractions where rational, named tolerance
1e-11 for exp/log/sigmoid) AND explicitly tests every claimed-false statement as a
failing/refuted case. Prints PASS or FAIL per claim and exits nonzero on any failure.
Running twice produces byte-identical output.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
import random
import sys

SEED = 20261130_72
TOL = 1e-11


def sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    ex = math.exp(x)
    return ex / (1.0 + ex)


def logit(p: float) -> float:
    return math.log(p / (1.0 - p))


def bernoulli_kl(p: float, q: float) -> float:
    return p * math.log(p / q) + (1.0 - p) * math.log((1.0 - p) / (1.0 - q))


def cat_kl(p: list[float], q: list[float]) -> float:
    return sum(pk * math.log(pk / qk) for pk, qk in zip(p, q))


def check_group1_mle_strict_properness(rng: random.Random) -> tuple[bool, str]:
    """G1: Log-score / MLE strictly proper on observables when well-specified."""
    # Random categorical KL >= 0 and = 0 iff p == q
    max_neg = 0.0
    for _ in range(200):
        K = rng.randint(2, 6)
        pw = [rng.uniform(0.1, 3.0) for _ in range(K)]
        qw = [rng.uniform(0.1, 3.0) for _ in range(K)]
        p = [x / sum(pw) for x in pw]
        q = [x / sum(qw) for x in qw]
        kl_self = cat_kl(p, p)
        kl_diff = cat_kl(p, q)
        if abs(kl_self) > TOL or kl_diff < -TOL:
            return False, f"G1 categorical KL violated: self={kl_self}, diff={kl_diff}"
        if max(abs(a - b) for a, b in zip(p, q)) > 1e-3 and kl_diff <= 1e-10:
            return False, "G1 categorical KL failed strict positivity"
        max_neg = min(max_neg, kl_diff)

    # Well-specified 2PL global minimum: any q != p_true has strictly higher expected NLL
    J, I = 8, 6
    theta = [rng.gauss(0, 1) for _ in range(J)]
    a = [rng.uniform(0.5, 2.0) for _ in range(I)]
    b = [rng.gauss(0, 1) for _ in range(I)]
    w = [[rng.uniform(0.2, 2.0) for _ in range(I)] for _ in range(J)]
    P_true = [[sigmoid(a[i] * (theta[j] - b[i])) for i in range(I)] for j in range(J)]
    nll_true = sum(
        w[j][i] * (-P_true[j][i] * math.log(P_true[j][i]) - (1 - P_true[j][i]) * math.log(1 - P_true[j][i]))
        for j in range(J)
        for i in range(I)
    )
    # Perturb parameters -> NLL strictly increases
    a_pert = [ai + 0.25 for ai in a]
    P_pert = [[sigmoid(a_pert[i] * (theta[j] - b[i])) for i in range(I)] for j in range(J)]
    nll_pert = sum(
        w[j][i] * (-P_true[j][i] * math.log(P_pert[j][i]) - (1 - P_true[j][i]) * math.log(1 - P_pert[j][i]))
        for j in range(J)
        for i in range(I)
    )
    if not (nll_pert > nll_true + 1e-6):
        return False, "G1 well-specified 2PL perturbation did not increase NLL"

    # Refutation of claimed-false: MLE uniqueness does NOT hold in parameter space (theta, a, b)
    # Checked next in G2
    return True, f"200 categorical laws + 2PL global min checked (min KL >= {max_neg:.2e}, pert gap={nll_pert-nll_true:.4f})"


def check_group2_affine_sign_nonidentifiability(rng: random.Random) -> tuple[bool, str]:
    """G2: 1PL shift, 2PL affine/sign-flip, GRM positive-affine invariance."""
    max_err_2pl = 0.0
    max_err_sign = 0.0
    max_err_grm = 0.0
    max_err_grm_int = 0.0
    for _ in range(200):
        th = rng.gauss(0, 1.5)
        a = rng.uniform(0.3, 2.5)
        b = rng.gauss(0, 1.5)
        c = rng.choice([-1.0, 1.0]) * rng.uniform(0.3, 3.0)
        d = rng.gauss(0, 2.0)

        p0 = sigmoid(a * (th - b))
        p_aff = sigmoid((a / c) * ((c * th + d) - (c * b + d)))
        max_err_2pl = max(max_err_2pl, abs(p0 - p_aff))

        p_flip = sigmoid((-a) * ((-th) - (-b)))
        max_err_sign = max(max_err_sign, abs(p0 - p_flip))

        # GRM with K=4 ordered thresholds and c_pos > 0
        c_pos = rng.uniform(0.3, 3.0)
        taus = sorted([rng.gauss(0, 1.5) for _ in range(3)])
        cum0 = [1.0] + [sigmoid(a * th - t) for t in taus] + [0.0]
        cum1 = [1.0] + [sigmoid((a / c_pos) * (c_pos * th + d) - (t + a * d / c_pos)) for t in taus] + [0.0]
        for u, v in zip(cum0, cum1):
            max_err_grm_int = max(max_err_grm_int, abs(u - v))
        b_ks = sorted([rng.gauss(0, 1.5) for _ in range(3)])
        c_grm0 = [1.0] + [sigmoid(a * (th - bk)) for bk in b_ks] + [0.0]
        c_grm1 = [1.0] + [sigmoid((a / c_pos) * ((c_pos * th + d) - (c_pos * bk + d))) for bk in b_ks] + [0.0]
        for u, v in zip(c_grm0, c_grm1):
            max_err_grm = max(max_err_grm, abs(u - v))

    # Refutation of claimed-false: "affine invariance preserves ranking" FAILS for c < 0 (reverses ranking)
    th1, th2 = 0.5, 2.0
    c_neg = -1.5
    order_orig = th1 < th2
    order_flip = (c_neg * th1) < (c_neg * th2)
    if not (order_orig and not order_flip):
        return False, "G2 sign flip refutation failed"

    if max(max_err_2pl, max_err_sign, max_err_grm, max_err_grm_int) > TOL:
        return False, f"G2 invariance error exceeded tol: {max_err_2pl}, {max_err_sign}, {max_err_grm}, {max_err_grm_int}"
    return True, f"200 draws; max 2PL/sign/GRM diffs <= {max(max_err_2pl, max_err_sign, max_err_grm, max_err_grm_int):.2e}; sign-flip ranking reversal verified"


def check_group3_unidimensional_impossibility(rng: random.Random) -> tuple[bool, str]:
    """G3: 1D stochastic dominance (a>0) and rank-1 logit-diff det=0 (unrestricted a in R)."""
    # Positive a > 0 stochastic dominance + crossover impossibility
    for _ in range(200):
        th1, th2 = sorted([rng.gauss(0, 1.5) for _ in range(2)])
        if th2 - th1 < 1e-4:
            th2 += 0.5
        a = rng.uniform(0.1, 3.0)
        b = rng.gauss(0, 1.5)
        if not (sigmoid(a * (th2 - b)) > sigmoid(a * (th1 - b))):
            return False, "G3 stochastic dominance violated"

    # Rank-1 logit-difference determinant = 0 for ANY unrestricted 1D 2PL (a_i in R)
    max_det = 0.0
    for _ in range(200):
        th = [rng.gauss(0, 2) for _ in range(3)]
        a = [rng.gauss(0, 2) for _ in range(2)]  # unrestricted signs!
        b = [rng.gauss(0, 2) for _ in range(2)]
        L = [[a[i] * (th[j] - b[i]) for i in range(2)] for j in range(3)]
        d01 = L[1][0] - L[0][0]
        d02 = L[2][0] - L[0][0]
        d11 = L[1][1] - L[0][1]
        d12 = L[2][1] - L[0][1]
        det = abs(d01 * d12 - d02 * d11)
        max_det = max(max_det, det)
    if max_det > TOL:
        return False, f"G3 rank-1 determinant nonzero: {max_det}"

    # Refutation of claimed-false: "allowing negative discriminations a_i < 0 makes 1D 2PL universal on 3x2"
    # Witness matrix in logit space: L = [[0, 0], [1, 0], [0, 1]] (exact integers -> exact det = 1)
    L_wit = [[0, 0], [1, 0], [0, 1]]
    det_wit = (L_wit[1][0] - L_wit[0][0]) * (L_wit[2][1] - L_wit[0][1]) - (L_wit[2][0] - L_wit[0][0]) * (L_wit[1][1] - L_wit[0][1])
    if det_wit != 1:
        return False, "G3 witness det != 1"
    # Verify numerically via optimization that best 1D unrestricted 2PL has KL > 0 on P_wit
    from scipy.optimize import minimize
    P_wit = [[sigmoid(float(L_wit[j][i])) for i in range(2)] for j in range(3)]

    def kl_1d(vec):
        th = vec[:3]
        a = vec[3:5]
        c = vec[5:7]
        tot = 0.0
        for j in range(3):
            for i in range(2):
                q = sigmoid(a[i] * th[j] - c[i])
                p = P_wit[j][i]
                tot += bernoulli_kl(p, min(max(q, 1e-15), 1 - 1e-15))
        return tot

    best_kl = min(minimize(kl_1d, [rng.gauss(0, 1) for _ in range(7)], method="BFGS").fun for _ in range(10))
    if not (best_kl > 0.03):
        return False, f"G3 witness KL floor too small: {best_kl}"

    return True, f"200 draws; max 1D det={max_det:.2e}; rank-2 3x2 witness det={det_wit} gives min 1D unrestricted KL={best_kl:.5f} > 0"


def check_group4_local_independence(rng: random.Random) -> tuple[bool, str]:
    """G4: 2x2 product-law KL Pythagorean identity & CMI floor."""
    max_pyth_err = 0.0
    for _ in range(200):
        w = [rng.uniform(0.1, 3.0) for _ in range(4)]
        s = sum(w)
        p00, p01, p10, p11 = [x / s for x in w]
        m1 = [p00 + p01, p10 + p11]
        m2 = [p00 + p10, p01 + p11]
        q1_0 = rng.uniform(0.05, 0.95)
        q2_0 = rng.uniform(0.05, 0.95)
        q1 = [q1_0, 1.0 - q1_0]
        q2 = [q2_0, 1.0 - q2_0]

        P = [p00, p01, p10, p11]
        M = [m1[0] * m2[0], m1[0] * m2[1], m1[1] * m2[0], m1[1] * m2[1]]
        Q = [q1[0] * q2[0], q1[0] * q2[1], q1[1] * q2[0], q1[1] * q2[1]]
        lhs = cat_kl(P, Q)
        rhs = cat_kl(P, M) + bernoulli_kl(m1[0], q1[0]) + bernoulli_kl(m2[0], q2[0])
        max_pyth_err = max(max_pyth_err, abs(lhs - rhs))
        if lhs + TOL < cat_kl(P, M):
            return False, "G4 KL >= CMI violated"
    if max_pyth_err > TOL:
        return False, f"G4 Pythagorean identity error {max_pyth_err:.2e} > TOL"

    # Exact Fraction check on witness: p00=p11=2/5, p01=p10=1/10 -> marginals exactly 1/2, independence det != 0
    p00, p01, p10, p11 = F(2, 5), F(1, 10), F(1, 10), F(2, 5)
    assert p00 + p01 + p10 + p11 == 1
    assert p00 + p01 == F(1, 2) and p00 + p10 == F(1, 2)
    assert p00 * p11 - p01 * p10 == F(3, 20) != 0
    cmi_wit = cat_kl([float(p00), float(p01), float(p10), float(p11)], [0.25, 0.25, 0.25, 0.25])
    if not (cmi_wit > 0.19):
        return False, "G4 witness CMI too small"

    # Refutation of claimed-false: "matching both single-item marginals means product law matches joint law" -> FALSE (same marginals 1/2, joint KL = 0.1927 > 0)
    return True, f"200 draws; max Pythagorean err={max_pyth_err:.2e}; witness joint KL floor={cmi_wit:.5f} > 0 at exact uniform marginals"


def check_group5_discrimination_vs_properness(rng: random.Random) -> tuple[bool, str]:
    """G5: IRT discrimination a_j is shift-invariant and not strictly proper."""
    for _ in range(200):
        th = rng.gauss(0, 1.5)
        a = rng.uniform(0.2, 3.0)
        b = rng.gauss(0, 1.5)
        delta = rng.choice([-1.0, 1.0]) * rng.uniform(0.2, 3.0)
        p = sigmoid(a * (th - b))
        q = sigmoid(a * (th - (b + delta)))
        if abs(p - q) < 1e-9 or bernoulli_kl(p, q) <= 0.0 or (p - q) ** 2 <= 0.0:
            return False, "G5 shift failed to create positive KL/Brier"

    # Concrete 2-judge reversal witness: Judge A (a=2, b=3, shifted by +3) vs Judge B (a=1, b=0, calibrated to truth a=1, b=0)
    # Using exact rationals on Brier? Let's verify on 3 latent abilities {-1, 0, 1}:
    thetas = [-1.0, 0.0, 1.0]
    p_true = [sigmoid(1.0 * th) for th in thetas]
    q_A = [sigmoid(2.0 * (th - 3.0)) for th in thetas]  # higher discrimination a=2 > 1, shifted threshold!
    q_B = p_true[:]  # calibrated a=1
    ce_A = sum(-p * math.log(q) - (1 - p) * math.log(1 - q) for p, q in zip(p_true, q_A)) / 3
    ce_B = sum(-p * math.log(q) - (1 - p) * math.log(1 - q) for p, q in zip(p_true, q_B)) / 3
    brier_A = sum((p - q) ** 2 for p, q in zip(p_true, q_A)) / 3
    brier_B = sum((p - q) ** 2 for p, q in zip(p_true, q_B)) / 3
    # Refutation of claimed-false: "higher IRT discrimination a_j implies better proper score" -> FALSE!
    if not (2.0 > 1.0 and ce_A > ce_B + 1.0 and brier_A > brier_B + 0.1):
        return False, "G5 discrimination reversal witness failed"
    return True, f"200 draws + reversal witness: Judge A (a=2>1) has CE={ce_A:.3f} vs B={ce_B:.3f}, Brier_ex={brier_A:.3f} vs {brier_B:.3f}"


def check_group6_correlation_validation(rng: random.Random) -> tuple[bool, str]:
    """G6: Affine transform preserves corr=1 & rank=1 while MSE is unbounded; overall rank hides subgroup reversal."""
    # Exact Fraction check for cleared-denominator Cov(s', s)^2 = Var(s') * Var(s) and MSE > 0
    for _ in range(100):
        M = rng.randint(3, 8)
        s = [F(rng.randint(-10, 10), 1) for _ in range(M)]
        if len(set(s)) == 1:
            s[0] += 1
        c = F(rng.randint(1, 5), 1)
        d = F(rng.randint(-5, 5), 1)
        if c == 1 and d == 0:
            d = F(1)
        sp = [c * x + d for x in s]
        ms = sum(s) / M
        msp = sum(sp) / M
        cov = sum((x - ms) * (y - msp) for x, y in zip(s, sp)) / M
        vs = sum((x - ms) ** 2 for x in s) / M
        vsp = sum((y - msp) ** 2 for y in sp) / M
        mse = sum((y - x) ** 2 for x, y in zip(s, sp)) / M
        if cov <= 0 or cov * cov != vs * vsp or mse <= 0:
            return False, "G6 exact affine identity failed"

    # Subgroup reversal witness (exact Fractions): 3 models, 2 domains
    # Domain 1 true: [0, 3, 6]; Domain 2 true: [4, 2, 0]
    # Overall true means: [(0+4)/2=2, (3+2)/2=2.5, (6+0)/2=3] -> strictly increasing!
    # Predicted 1D IRT (mirrors Domain 1 / misses Domain 2): s_hat = [1, 2, 3]
    # Overall ranking matches (corr = +1!), Domain 2 ranking is strictly reversed (4 > 2 > 0 vs 1 < 2 < 3)!
    d1 = [F(0), F(3), F(6)]
    d2 = [F(4), F(2), F(0)]
    ov = [(x + y) / 2 for x, y in zip(d1, d2)]
    sh = [F(1), F(2), F(3)]
    assert ov[0] < ov[1] < ov[2] and sh[0] < sh[1] < sh[2]
    assert d2[0] > d2[1] > d2[2] and sh[0] < sh[1] < sh[2]
    # Refutation of claimed-false: "r_overall = 1 implies domain rankings are preserved" -> FALSE!
    return True, "100 exact-Fraction affine laws + 3-model 2-domain subgroup reversal witness verified"


def main() -> int:
    rng = random.Random(SEED)
    checks = [
        ("G1_mle_strict_properness", check_group1_mle_strict_properness),
        ("G2_affine_sign_nonidentifiability", check_group2_affine_sign_nonidentifiability),
        ("G3_unidimensional_impossibility", check_group3_unidimensional_impossibility),
        ("G4_local_independence_floor", check_group4_local_independence),
        ("G5_discrimination_vs_properness", check_group5_discrimination_vs_properness),
        ("G6_correlation_validation_blindness", check_group6_correlation_validation),
    ]
    all_ok = True
    n_pass = 0
    print(f"IRT Theorem Numerical Checks (seed={SEED}, tol={TOL})")
    for name, fn in checks:
        ok, msg = fn(rng)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {msg}")
        n_pass += int(ok)
        if not ok:
            all_ok = False
    print(f"SUMMARY: {n_pass}/{len(checks)} groups passed (ALL_OK={all_ok})")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
