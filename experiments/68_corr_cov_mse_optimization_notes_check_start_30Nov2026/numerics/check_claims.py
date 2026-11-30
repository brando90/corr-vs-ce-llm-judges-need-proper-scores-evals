"""Deterministic numerical checks for claims C1-C4 (experiment 68).

Exact rational arithmetic (fractions.Fraction) wherever the quantity is rational;
randomized instances use a fixed seed. Prints PASS/FAIL per check; exits nonzero
on any FAIL. Claims stated as false are tested as failing cases (they must FAIL
to hold, i.e. a counterexample must be found).
"""
from fractions import Fraction as F
import math
import random
import sys

SEED = 20261130
TOL = 1e-9  # named tolerance for the few irrational (sqrt) quantities
rng = random.Random(SEED)
results = []


def check(name, ok):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)


def rand_pmf(k, allow_zero=False):
    w = [F(rng.randint(0 if allow_zero else 1, 9)) for _ in range(k)]
    if sum(w) == 0:
        w[0] = F(1)
    s = sum(w)
    return [x / s for x in w]


def mean(w, v):
    return sum(a * b for a, b in zip(w, v))


# ---------- C1: squared-loss decomposition and unique argmin ----------
ok_decomp = ok_argmin = ok_pos = True
for _ in range(500):
    nx, ny = rng.randint(1, 5), rng.randint(2, 6)
    px = rand_pmf(nx)
    yvals = [F(rng.randint(0, 5)) for _ in range(ny)]
    pyx = [rand_pmf(ny, allow_zero=True) for _ in range(nx)]
    m = [mean(pyx[x], yvals) for x in range(nx)]
    var = [mean(pyx[x], [(y - m[x]) ** 2 for y in yvals]) for x in range(nx)]
    f = [F(rng.randint(-10, 60), 10) for _ in range(nx)]
    lhs = sum(px[x] * mean(pyx[x], [(f[x] - y) ** 2 for y in yvals]) for x in range(nx))
    rhs = sum(px[x] * (f[x] - m[x]) ** 2 for x in range(nx)) + sum(px[x] * var[x] for x in range(nx))
    ok_decomp &= lhs == rhs
    risk_m = sum(px[x] * var[x] for x in range(nx))
    ok_argmin &= (lhs > risk_m) if f != m else (lhs == risk_m)
    if any(v > 0 for v in var):
        ok_pos &= risk_m > 0
check("C1 decomposition E(f-Y)^2 = E(f-m)^2 + E Var(Y|x) [exact, 500 random laws]", ok_decomp)
check("C1 unique argmin: risk(f) > risk(m) whenever f != m on a positive-mass x", ok_argmin)
check("C1 minimum risk E Var(Y|x) > 0 whenever some Var(Y|x) > 0", ok_pos)

# Brier and RPS strict propriety on random discrete p*
ok_b = ok_r = ok_bid = ok_rid = True
for _ in range(500):
    k = rng.randint(2, 6)
    p = rand_pmf(k, allow_zero=True)
    q = rand_pmf(k, allow_zero=True)

    def brier(q, p):
        return sum(p[y] * sum((q[j] - (1 if j == y else 0)) ** 2 for j in range(k)) for y in range(k))

    def cdf(v):
        out, s = [], F(0)
        for a in v:
            s += a
            out.append(s)
        return out

    def rps(q, p):  # unnormalized; thresholds 0..k-2 (last CDF term is 0)
        Q = cdf(q)
        return sum(p[y] * sum((Q[j] - (1 if y <= j else 0)) ** 2 for j in range(k - 1)) for y in range(k))

    gap_b = brier(q, p) - brier(p, p)
    ok_bid &= gap_b == sum((a - b) ** 2 for a, b in zip(q, p))
    P, Q = cdf(p), cdf(q)
    gap_r = rps(q, p) - rps(p, p)
    ok_rid &= gap_r == sum((Q[j] - P[j]) ** 2 for j in range(k - 1))
    ok_b &= (gap_b > 0) if q != p else gap_b == 0
    ok_r &= (gap_r > 0) if q != p else gap_r == 0
check("C1 Brier: S(q,p)-S(p,p) = sum_k (q_k-p_k)^2 [exact]", ok_bid)
check("C1 Brier strictly proper: gap > 0 iff q != p [500 random pmfs]", ok_b)
check("C1 RPS: S(q,p)-S(p,p) = sum_k (Q_k-P_k)^2 over CDFs [exact]", ok_rid)
check("C1 RPS strictly proper: gap > 0 iff q != p [500 random pmfs]", ok_r)

# ---------- C2: iid counterexample and Cov<=Var under equal marginals ----------
# X, Y iid uniform on {0,1}
joint = {(a, b): F(1, 4) for a in (0, 1) for b in (0, 1)}
EX = sum(p * a for (a, b), p in joint.items()); EY = sum(p * b for (a, b), p in joint.items())
VX = sum(p * (a - EX) ** 2 for (a, b), p in joint.items())
cov = sum(p * (a - EX) * (b - EY) for (a, b), p in joint.items())
mse = sum(p * (a - b) ** 2 for (a, b), p in joint.items())
check("C2 iid Bernoulli(1/2): equal marginals, Cov = 0, E(X-Y)^2 = 1/2 = 2Var > 0", cov == 0 and mse == 2 * VX == F(1, 2))
check("C2 claimed-false 'p_X=p_Y => Cov=Var' FAILS on iid example (Cov=0, Var=1/4)", cov != VX)
ok_le = ok_eq = True
for _ in range(500):
    k = rng.randint(2, 5)
    vals = [F(rng.randint(0, 5)) for _ in range(k)]
    # random coupling with equal marginals: symmetrize a random joint
    J = [[F(rng.randint(0, 5)) for _ in range(k)] for _ in range(k)]
    S = [[J[i][j] + J[j][i] for j in range(k)] for i in range(k)]
    tot = sum(map(sum, S))
    if tot == 0:
        continue
    S = [[x / tot for x in r] for r in S]
    mx = sum(S[i][j] * vals[i] for i in range(k) for j in range(k))
    v = sum(S[i][j] * (vals[i] - mx) ** 2 for i in range(k) for j in range(k))
    c = sum(S[i][j] * (vals[i] - mx) * (vals[j] - mx) for i in range(k) for j in range(k))
    e = sum(S[i][j] * (vals[i] - vals[j]) ** 2 for i in range(k) for j in range(k))
    ok_le &= e == 2 * v - 2 * c and c <= v
    ok_eq &= (c == v) == (e == 0)
check("C2 equal marginals: E(X-Y)^2 = 2Var - 2Cov and Cov <= Var [500 symmetric couplings]", ok_le)
check("C2 equal marginals: Cov = Var iff E(X-Y)^2 = 0 (X=Y a.s.)", ok_eq)

# ---------- C3: standardized identity ----------
ok_z = ok_z1 = True
for _ in range(500):
    n = rng.randint(2, 12)
    x = [rng.gauss(0, 1) for _ in range(n)]
    y = [rng.gauss(0, 1) for _ in range(n)]
    def z(v):
        mu = sum(v) / n; s = math.sqrt(sum((a - mu) ** 2 for a in v) / n)
        return [(a - mu) / s for a in v]
    zx, zy = z(x), z(y)
    r = sum(a * b for a, b in zip(zx, zy)) / n
    msez = sum((a - b) ** 2 for a, b in zip(zx, zy)) / n
    ok_z &= abs(msez - 2 * (1 - r)) < TOL
    a, b = rng.uniform(0.1, 5), rng.uniform(-3, 3)
    y2 = [a * t + b for t in x]
    zy2 = z(y2)
    ok_z1 &= abs(sum((p - q) ** 2 for p, q in zip(zx, zy2)) / n) < TOL
check("C3 (1/n) sum (z_x - z_y)^2 = 2(1 - r) with 1/n standardization [500 random samples, tol 1e-9]", ok_z)
check("C3 Y = aX+b, a>0 => standardized MSE = 0 (r = 1)", ok_z1)
# claimed-false: corr = 0 => standardized MSE = 0
x = [F(-1), F(1), F(-1), F(1)]; y = [F(-1), F(-1), F(1), F(1)]  # already standardized, r = 0
r0 = sum(a * b for a, b in zip(x, y)) / 4
mz0 = sum((a - b) ** 2 for a, b in zip(x, y)) / 4
check("C3 claimed-false 'corr=0 => MSE_z=0' FAILS: r=0 gives MSE_z = 2", r0 == 0 and mz0 == 2)
# sample-sd caveat: with n-1 in the sd but 1/n averaging the identity becomes 2(n-1)/n (1-r)
n = 5; x = [rng.gauss(0, 1) for _ in range(n)]; y = [rng.gauss(0, 1) for _ in range(n)]
def zs(v):
    mu = sum(v) / n; s = math.sqrt(sum((a - mu) ** 2 for a in v) / (n - 1)); return [(a - mu) / s for a in v]
zx, zy = zs(x), zs(y)
mx, my = sum(x) / n, sum(y) / n
r = sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
check("C3 caveat: (n-1)-sd z-scores averaged by 1/n give 2(n-1)/n (1-r), not 2(1-r)",
      abs(sum((a - b) ** 2 for a, b in zip(zx, zy)) / n - 2 * (n - 1) / n * (1 - r)) < TOL)

# ---------- C4: corr argmax and cov unboundedness ----------
def wcorr(w, u, v):
    mu, mv = mean(w, u), mean(w, v)
    c = sum(a * (b - mu) * (d - mv) for a, b, d in zip(w, u, v))
    su = sum(a * (b - mu) ** 2 for a, b in zip(w, u)); sv = sum(a * (d - mv) ** 2 for a, d in zip(w, v))
    return c / math.sqrt(su * sv)

ok_max = ok_aff = ok_cov = ok_strict = True
for _ in range(300):
    nx, ny = rng.randint(2, 5), rng.randint(2, 6)
    px = rand_pmf(nx); yvals = [F(rng.randint(0, 5)) for _ in range(ny)]
    pyx = [rand_pmf(ny, allow_zero=True) for _ in range(nx)]
    m = [mean(pyx[x], yvals) for x in range(nx)]
    if len(set(m)) == 1:
        continue
    # joint weights over (x, y)
    W = [px[x] * pyx[x][j] for x in range(nx) for j in range(ny)]
    Yv = [yvals[j] for x in range(nx) for j in range(ny)]
    lift = lambda f: [f[x] for x in range(nx) for j in range(ny)]
    cm = wcorr(W, lift(m), Yv)
    best_rand = -2
    for _ in range(50):
        f = [F(rng.randint(-20, 20), 4) for _ in range(nx)]
        if len(set(f)) == 1:
            continue
        cf = wcorr(W, lift(f), Yv)
        best_rand = max(best_rand, cf)
        # equality only for positive-affine copies of m (m[0] != m[1] not guaranteed; use a pivot pair)
        i0 = 0; i1 = next(i for i in range(nx) if m[i] != m[0])
        a_ = (f[i1] - f[i0]) / (m[i1] - m[i0])
        is_pos_affine = a_ > 0 and all(f[i] - f[i0] == a_ * (m[i] - m[i0]) for i in range(nx))
        if not is_pos_affine and abs(cf - cm) < TOL and all(p > 0 for p in px):
            ok_strict = False
        if cf > cm + TOL:
            ok_max = False
    ok_max &= best_rand <= cm + TOL
    a, b = F(rng.randint(1, 30), 7), F(rng.randint(-20, 20), 3)
    ok_aff &= abs(wcorr(W, lift([a * t + b for t in m]), Yv) - cm) < TOL
    # cov(a m, Y) = a cov(m, Y), cov(m,Y)=Var(m)>0, so unbounded
    covm = sum(w * (u - mean(W, lift(m))) * (y - mean(W, Yv)) for w, u, y in zip(W, lift(m), Yv))
    ok_cov &= covm > 0 and all(
        sum(w * (u - mean(W, lift([s * t for t in m]))) * (y - mean(W, Yv)) for w, u, y in zip(W, lift([s * t for t in m]), Yv)) == s * covm
        for s in (F(1), F(10), F(1000)))
check("C4 Corr(f,Y) <= Corr(E[Y|x],Y) for 50 random f per law [300 laws, tol 1e-9]", ok_max)
check("C4 equality Corr(f,Y) = Corr(m,Y) only when f is a positive affine copy of m", ok_strict)
check("C4 Corr(a m + b, Y) = Corr(m, Y) for a > 0", ok_aff)
check("C4 Cov(s m, Y) = s Cov(m, Y) with Cov(m,Y) = Var(m) > 0, so unbounded in s", ok_cov)
# negative a flips sign: positive affine needed
W = [F(1, 2), F(1, 2)]; u = [F(0), F(1)]
check("C4 a < 0 flips Corr sign (positivity of a is needed)", abs(wcorr(W, [-t for t in u], u) + 1) < TOL)
# Corr ignores everything but the conditional mean: two laws, same m(x), different p(y|x) shape -> same argmax set
# Law A: Y|x deterministic = m(x); law B: Y|x spread with same mean. Corr(f,Y) proportional across laws.
px = [F(1, 2), F(1, 2)]; m = [F(1), F(3)]
lawA = {0: {F(1): F(1)}, 1: {F(3): F(1)}}
lawB = {0: {F(0): F(1, 2), F(2): F(1, 2)}, 1: {F(1): F(1, 2), F(5): F(1, 2)}}
def corr_law(law, f):
    W = []; U = []; Y = []
    for x in (0, 1):
        for y, p in law[x].items():
            W.append(px[x] * p); U.append(f[x]); Y.append(y)
    return wcorr(W, U, Y)
ratios = set()
for f in ([F(0), F(1)], [F(2), F(7)], [F(5), F(-1)]):
    ratios.add(round(corr_law(lawB, f) / corr_law(lawA, f), 12))
check("C4 Corr(f,Y) depends on p(y|x) only via m(x) and Var(Y): ratio law B / law A constant over f", len(ratios) == 1)
# bounded outputs: the covariance maximizer over f in [0,5] is a threshold step, not m
px = [F(1, 4)] * 4; m = [F(1), F(2), F(3), F(4)]; Em = mean(px, m)
best, bestf = None, None
grid = [F(i, 2) for i in range(11)]
import itertools
for f in itertools.product(grid, repeat=4):
    c = sum(p * a * (b - Em) for p, a, b in zip(px, f, m))
    if best is None or c > best:
        best, bestf = c, f
check("C4 extra: Cov(f,Y) over f in [0,5] (grid) is maximized by the step f=(0,0,5,5), not by m", bestf == (0, 0, 5, 5))
c_m = sum(p * a * (b - Em) for p, a, b in zip(px, m, m))
check("C4 extra: step's Cov = 5/2 > Cov(m,Y) = Var(m) = 5/4", best == F(5, 2) and c_m == F(5, 4))

# ---------- C5: raw sample MSE, forecast MSE, indicators ----------
ok_ind = ok_perf = ok_ge = ok_pt = True
found_violation = False
for _ in range(500):
    k = rng.randint(2, 6)
    v = [F(j) for j in range(k)]
    p = rand_pmf(k, allow_zero=True); q = rand_pmf(k, allow_zero=True)
    mp, mq = mean(p, v), mean(q, v)
    Vp = mean(p, [(a - mp) ** 2 for a in v]); Vq = mean(q, [(a - mq) ** 2 for a in v])
    raw = sum(q[i] * p[j] * (v[i] - v[j]) ** 2 for i in range(k) for j in range(k))
    ok_ind &= raw == (mq - mp) ** 2 + Vq + Vp
    ok_perf &= sum(p[i] * p[j] * (v[i] - v[j]) ** 2 for i in range(k) for j in range(k)) == 2 * Vp
    ok_ge &= raw >= Vp
    if raw < 2 * Vp:
        found_violation = True
    if mp.denominator == 1 and Vp > 0:  # point mass on the mean is a valid judge
        pt = [F(1) if v[i] == mp else F(0) for i in range(k)]
        rawpt = sum(pt[i] * p[j] * (v[i] - v[j]) ** 2 for i in range(k) for j in range(k))
        ok_pt &= rawpt == Vp and rawpt < 2 * Vp
check("C5a independent X~q, Y~p: E(X-Y)^2 = (E X - E Y)^2 + Var X + Var Y [exact, 500]", ok_ind)
check("C5a perfect judge q=p: E(X-Y)^2 = 2 Var(Y)", ok_perf)
check("C5a any judge: E(X-Y)^2 >= Var(Y)", ok_ge)
check("C5a claimed-false 'E(X-Y)^2 >= 2 Var(Y) for every judge' FAILS (a judge below 2Var found)", found_violation)
check("C5a point mass at E Y attains Var(Y) < 2 Var(Y): raw sample MSE prefers a degenerate judge", ok_pt)
# C5b: two laws with the same conditional mean have the same forecast-MSE minimizer
pA = [F(1, 2), F(0), F(1, 2)]; pB = [F(0), F(1), F(0)]; v = [F(0), F(1), F(2)]
grid = [F(i, 100) for i in range(0, 201)]
argA = min(grid, key=lambda c: mean(pA, [(c - a) ** 2 for a in v]))
argB = min(grid, key=lambda c: mean(pB, [(c - a) ** 2 for a in v]))
check("C5b forecast-MSE argmin is E[Y|x] = 1 for two different laws with mean 1", argA == argB == 1 and pA != pB)
# C5c: Brier = sum over k of squared error on indicators; indicator means = p_k
ok_c = True
for _ in range(300):
    k = rng.randint(2, 6); p = rand_pmf(k, allow_zero=True); q = rand_pmf(k, allow_zero=True)
    br = sum(p[y] * sum((q[j] - (1 if j == y else 0)) ** 2 for j in range(k)) for y in range(k))
    per_k = sum(sum(p[y] * (q[j] - (1 if j == y else 0)) ** 2 for y in range(k)) for j in range(k))
    ok_c &= br == per_k and all(sum(p[y] * (1 if j == y else 0) for y in range(k)) == p[j] for j in range(k))
    # K-1 indicator means determine p (last = 1 - sum)
    ok_c &= 1 - sum(p[:-1]) == p[-1]
check("C5c Brier = sum_k squared error of q_k on 1[Y=k]; indicator means p_k; K-1 of them determine p", ok_c)

# ---------- Brando's pages (transcription.md) ----------
ok_full = True; omitted_term_wrong = False
for _ in range(500):
    k = rng.randint(2, 5)
    xv = [F(rng.randint(0, 5)) for _ in range(k)]; yv = [F(rng.randint(0, 5)) for _ in range(k)]
    J = [F(rng.randint(0, 5)) for _ in range(k)]
    if sum(J) == 0:
        continue
    W = [j / sum(J) for j in J]
    mx, my = mean(W, xv), mean(W, yv)
    vx = mean(W, [(a - mx) ** 2 for a in xv]); vy = mean(W, [(b - my) ** 2 for b in yv])
    c = sum(w * (a - mx) * (b - my) for w, a, b in zip(W, xv, yv))
    e = mean(W, [(a - b) ** 2 for a, b in zip(xv, yv)])
    ok_full &= e == (mx - my) ** 2 + vx + vy - 2 * c
    if mx != my and e != vx + vy - 2 * c:
        omitted_term_wrong = True
check("Page 2: E(X-Y)^2 = (EX-EY)^2 + VarX + VarY - 2Cov [exact, 500 random joint laws]", ok_full)
check("Page 2 claimed-false: 'E(X-Y)^2 = VarX + VarY - 2Cov' without the mean term FAILS when EX != EY", omitted_term_wrong)
# Cov = 0 does not give p_X = p_Y: X = 0, Y fair coin, independent
W = [F(1, 2), F(1, 2)]; xv = [F(0), F(0)]; yv = [F(0), F(1)]
c = sum(w * (a - mean(W, xv)) * (b - mean(W, yv)) for w, a, b in zip(W, xv, yv))
check("Page 2 claimed-false: 'Cov = 0 => p_X = p_Y' FAILS (X=0, Y coin: Cov=0, laws differ)", c == 0 and mean(W, xv) != mean(W, yv))
# Page 3: N -> inf, perfect optimizer. Corr argmax {a m + b} plus least-squares recalibration recovers m;
# for binary Y this is all of p*; for K >= 3 two laws with equal m are not separated.
ok_recal = True
for _ in range(200):
    nx = rng.randint(2, 5); px = rand_pmf(nx); yvals = [F(0), F(1)]
    pyx = [rand_pmf(2) for _ in range(nx)]; m = [pyx[x][1] for x in range(nx)]
    if len(set(m)) == 1:
        continue
    a, b = F(rng.randint(1, 9), 3), F(rng.randint(-9, 9), 4)
    g = [a * t + b for t in m]
    # least squares of Y on (1, g) over the joint law: slope = Cov(g,Y)/Var(g), intercept = EY - slope Eg
    Eg = mean(px, g); EY = mean(px, m)
    covgY = sum(px[x] * (g[x] - Eg) * (m[x] - EY) for x in range(nx))
    varg = sum(px[x] * (g[x] - Eg) ** 2 for x in range(nx))
    sl = covgY / varg; ic = EY - sl * Eg
    rec = [ic + sl * t for t in g]
    ok_recal &= rec == m and all([1 - r, r] == pyx[x] for x, r in enumerate(rec))
check("Page 3: binary Y, corr argmax a m + b recalibrated by least squares recovers m and hence p*(.|x) [exact, 200 laws]", ok_recal)
pA = [F(1, 2), F(0), F(1, 2)]; pB = [F(0), F(1), F(0)]
check("Page 3: K = 3, laws (1/2,0,1/2) and (0,1,0) share m = 1, so no function of m separates them", mean(pA, [F(0), F(1), F(2)]) == mean(pB, [F(0), F(1), F(2)]) and pA != pB)

n_fail = sum(not ok for _, ok in results)
print(f"SUMMARY seed={SEED} checks={len(results)} failures={n_fail}")
sys.exit(1 if n_fail else 0)
