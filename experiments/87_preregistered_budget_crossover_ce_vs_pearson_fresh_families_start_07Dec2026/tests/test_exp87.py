"""Parity and sanity tests for scripts/lib87.py on synthetic data (no real labels are read). Run: python3 tests/test_exp87.py
Plain-loop re-implementation of the 27-transform grid, CE-fit, Pearson-fit and Pearson-then-calibrate, compared with the
vectorized code for the same training draws; plus skip-not-truncate and determinism checks."""
import sys, itertools
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import lib87 as L

rng = np.random.default_rng(1)
N, K = 70, 3
p = rng.dirichlet(np.ones(K), N)
counts = np.array([rng.multinomial(9, rng.dirichlet(np.ones(K) * 0.7)) for _ in range(N)])
scores = np.arange(K, dtype=float)
groups = [str(i) for i in range(N)]


def transform_loop(pi, coef):
    t, b, c = coef
    pi = (1 - K * 1e-6) * pi + 1e-6
    u = (np.arange(K) - (K - 1) / 2) / ((K - 1) / 2)
    z = np.log(pi) * t + b * u + c * u ** 2
    e = np.exp(z - z.max()); return e / e.sum()


def check_fits(n, d=1):
    fold = L.folds_of(groups, 0)
    f = 0
    test, pool = np.flatnonzero(fold == f), np.flatnonzero(fold != f)
    order, c = L.draw_training(counts, pool, d, 0, f, draws=4)
    Q = L.transforms(p); S = Q @ scores
    ce, pe, rp, it, cc = L.fit_all(Q, S, order, c, d, n, scores)
    qs = L.forecasts_for(Q, S, test, {"ce": ce, "pearson": pe, "rps": rp}, it, cc, d, scores)
    for r in range(4):
        items = order[r, :n]
        ce_loss, rho = [], []
        for coef in L.COEFFICIENTS:
            q = np.array([transform_loop(p[i], coef) for i in items])
            ce_loss.append(-(c[r, :n] * np.log(q)).sum() / (n * d))
            m = q @ scores; y = (c[r, :n] * scores).sum(-1) / d
            rho.append(np.corrcoef(m, y)[0, 1] if np.ptp(m) > 1e-12 and np.ptp(y) > 1e-12 else -np.inf)
        ce_ix = next(i for i, v in enumerate(ce_loss) if v <= min(ce_loss) + 1e-12)
        pe_ix = next(i for i, v in enumerate(rho) if v >= max(rho) - 1e-12)
        assert ce_ix == ce[r] and pe_ix == pe[r], (r, ce_ix, ce[r], pe_ix, pe[r])
        # Pearson-then-calibrate by loops: quartile bins of the Pearson-fit expected score on the training items
        coef = L.COEFFICIENTS[pe_ix]
        mtr = np.array([transform_loop(p[i], coef) @ scores for i in items])
        edges = np.quantile(mtr, [0.25, 0.5, 0.75])
        tot = c[r, :n].sum(0); h = (tot + 0.5) / (tot.sum() + 0.5 * K)
        for j, ti in enumerate(test):
            m = transform_loop(p[ti], coef) @ scores
            b = int((m > edges).sum()); sel = np.array([int((x > edges).sum()) == b for x in mtr])
            if sel.any():
                cnt = c[r, :n][sel].sum(0); pb = (cnt + 0.5) / (cnt.sum() + 0.5 * K)
            else:
                pb = h
            assert np.allclose(pb, qs["pcal"][r, j]), (r, j)
    return True


def test_skip_not_truncate():
    out, raw, cor, fold = L.run_set(p, counts, groups, 0, 1, scores)
    B = L.BUDGETS[1]
    assert np.isnan(out[:, B.index(256)]).all() and not np.isnan(out[:, B.index(8)]).any()   # pool is about 56 items


def test_determinism():
    a = L.run_set(p, counts, groups, 0, 1, scores)[0]; L._DRAWS.clear()
    b = L.run_set(p, counts, groups, 0, 1, scores)[0]
    assert np.array_equal(np.nan_to_num(a), np.nan_to_num(b))


if __name__ == "__main__":
    L.DRAWS = 6
    for n, d in ((8, 1), (24, 1), (12, 2)):
        check_fits(n, d); print("parity ok", n, d)
    test_skip_not_truncate(); print("skip ok")
    test_determinism(); print("deterministic ok")
    print("PASS")
