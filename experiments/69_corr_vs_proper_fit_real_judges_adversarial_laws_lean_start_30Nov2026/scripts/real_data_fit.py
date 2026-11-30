"""Part 1 (pre-registered in PROTOCOL.md, commit 69ba09f): fit a post-hoc forecast map by
maximizing correlation versus minimizing a proper score, on frozen frontier-judge forecasts.

Run: python scripts/real_data_fit.py [--sensitivity]
Writes results/real_data_main.json, results/real_data_main.md, results/real_data_sensitivity.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.stats import pearsonr, spearmanr

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(next((REPO / "experiments").glob("57_*/scripts"))))
import frozen as FZ  # noqa: E402

L = FZ.L
OUT = HERE.parent / "results"
B = 2000
FLOOR = 1e-6
METHODS = ["pearson_fit", "spearman_fit", "brier_fit", "rps_fit", "ce_fit", "corr_ls_tilt", "corr_ls_maxent",
           "select_pearson", "select_spearman", "select_proper", "base_rate"]


def temper(q, tau):
    return L.temper(q, tau)


def forecast(theta, P):
    w = np.exp(theta[:5] - theta[:5].max()); w = w / w.sum()
    q = np.einsum("j,njk->nk", w, P)
    return temper(q, float(np.exp(np.clip(theta[5], -4, 4))))


def risk(q, counts, kind):
    return L.risk_items(q, counts, kind)


def tvd(q, counts):
    p = counts / counts.sum(1, keepdims=True)
    return 0.5 * np.abs(q - p).sum(1)


def tilt_to_mean(q, target):
    """Exponential tilt q(r) e^{lam r} per row so that its mean equals target (bisection)."""
    K = q.shape[1]; r = np.arange(K)
    lo = np.full(len(q), -50.0); hi = np.full(len(q), 50.0)
    lq = np.log(q)
    for _ in range(100):
        lam = (lo + hi) / 2
        z = lq + lam[:, None] * r; z -= z.max(1, keepdims=True); t = np.exp(z); t /= t.sum(1, keepdims=True)
        m = t @ r
        lo = np.where(m < target, lam, lo); hi = np.where(m < target, hi, lam)
    z = lq + ((lo + hi) / 2)[:, None] * r; z -= z.max(1, keepdims=True); t = np.exp(z); t /= t.sum(1, keepdims=True)
    return (1 - K * FLOOR) * t + FLOOR


def maxent_mean(target, K):
    return tilt_to_mean(np.full((len(target), K), 1.0 / K), target)


def fit(objective, P, starts):
    best = None
    for s in starts:
        r = minimize(objective, s, method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-6, fatol=1e-10))
        if best is None or r.fun < best.fun:
            best = r
    return best.x, float(best.fun)


def make_starts(rng):
    st = [np.zeros(6)]
    for j in range(5):
        x = np.zeros(6); x[j] = 3.0; st.append(x)
    for _ in range(2):
        st.append(np.concatenate([rng.normal(0, 1, 5), rng.normal(0, 0.5, 1)]))
    return st


def run_split(name, d, split_seed, do_boot=True):
    K = d["K"]; P = d["P"]; C = d["counts"]; r = np.arange(K)
    groups = np.array(d["groups"])
    ug = np.unique(groups)
    rng = np.random.default_rng(split_seed)
    perm = rng.permutation(len(ug))
    train_g = set(ug[perm[: len(ug) // 2]])
    tr = np.array([g in train_g for g in groups]); te = ~tr
    Ptr, Ctr, Pte, Cte = P[tr], C[tr], P[te], C[te]
    hbar_tr = (Ctr @ r) / Ctr.sum(1); hbar_te = (Cte @ r) / Cte.sum(1)
    primary = FZ.PRIMARY[name]
    starts = make_starts(np.random.default_rng(np.random.SeedSequence([20261130, 69, 99])))

    def neg_pearson(th):
        s = forecast(th, Ptr) @ r
        return 1.0 if s.std() < 1e-12 else -float(np.corrcoef(s, hbar_tr)[0, 1])

    def neg_spearman(th):
        s = forecast(th, Ptr) @ r
        return 1.0 if s.std() < 1e-12 else -float(spearmanr(s, hbar_tr)[0])

    objs = {"pearson_fit": neg_pearson, "spearman_fit": neg_spearman,
            "brier_fit": lambda th: float(risk(forecast(th, Ptr), Ctr, "brier").mean()),
            "rps_fit": lambda th: float(risk(forecast(th, Ptr), Ctr, "nrps").mean()),
            "ce_fit": lambda th: float(risk(forecast(th, Ptr), Ctr, "ce").mean())}
    thetas = {k: fit(f, Ptr, starts) for k, f in objs.items()}
    Q = {k: forecast(th, Pte) for k, (th, _) in thetas.items()}
    # correlation, then least squares on the readout, then decode
    th_c = thetas["pearson_fit"][0]
    s_tr = forecast(th_c, Ptr) @ r; s_te = forecast(th_c, Pte) @ r
    bcoef, acoef = np.polyfit(s_tr, hbar_tr, 1)
    shat = np.clip(acoef + bcoef * s_te, 1e-6, K - 1 - 1e-6)
    Q["corr_ls_tilt"] = tilt_to_mean(Q["pearson_fit"], shat)
    Q["corr_ls_maxent"] = maxent_mean(shat, K)
    # selection among raw judges
    pear = [pearsonr(Ptr[:, j] @ r, hbar_tr)[0] for j in range(5)]
    spear = [spearmanr(Ptr[:, j] @ r, hbar_tr)[0] for j in range(5)]
    prop = [risk(Ptr[:, j], Ctr, primary).mean() for j in range(5)]
    sel = {"select_pearson": int(np.argmax(pear)), "select_spearman": int(np.argmax(spear)), "select_proper": int(np.argmin(prop))}
    for k, j in sel.items():
        Q[k] = Pte[:, j]
    base = Ctr.sum(0) / Ctr.sum(); Q["base_rate"] = np.tile((1 - K * FLOOR) * base + FLOOR, (te.sum(), 1))
    proper_key = "brier_fit" if primary == "brier" else "rps_fit"
    # per-item test metrics
    items = {}
    for k, q in Q.items():
        items[k] = dict(brier=risk(q, Cte, "brier"), nrps=risk(q, Cte, "nrps"), ce=risk(q, Cte, "ce"), tvd=tvd(q, Cte))
    res = dict(dataset=name, K=K, n_train=int(tr.sum()), n_test=int(te.sum()), primary=primary, proper_key=proper_key,
               selected={k: FZ.JUDGES[j] for k, j in sel.items()},
               fitted={k: dict(train_objective=v[1], weights=list(np.round(np.exp(v[0][:5] - v[0][:5].max()) / np.exp(v[0][:5] - v[0][:5].max()).sum(), 4)),
                               tau=float(np.exp(np.clip(v[0][5], -4, 4)))) for k, v in thetas.items()},
               ls=dict(intercept=float(acoef), slope=float(bcoef)), methods={})
    for k, q in Q.items():
        s = q @ r
        m = {met: float(v.mean()) for met, v in items[k].items()}
        for met in ("brier", "nrps", "ce"):
            m["skill_" + met] = 1 - m[met] / float(items["base_rate"][met].mean())
        m["pearson"] = float(np.corrcoef(s, hbar_te)[0, 1]) if s.std() > 1e-12 else float("nan")
        m["spearman"] = float(spearmanr(s, hbar_te)[0]) if s.std() > 1e-12 else float("nan")
        res["methods"][k] = m
    # paired differences on the primary metric, group-clustered bootstrap
    diffs = {"C1_pearson_minus_proper": items["pearson_fit"][primary] - items[proper_key][primary],
             "C2_corr_ls_tilt_minus_proper": items["corr_ls_tilt"][primary] - items[proper_key][primary],
             "S_spearman_minus_proper": items["spearman_fit"][primary] - items[proper_key][primary],
             "S_corr_ls_maxent_minus_proper": items["corr_ls_maxent"][primary] - items[proper_key][primary],
             "S_select_pearson_minus_select_proper": items["select_pearson"][primary] - items["select_proper"][primary]}
    res["diffs"] = {}
    gte = groups[te]; ug_te, inv = np.unique(gte, return_inverse=True)
    brng = np.random.default_rng(np.random.SeedSequence([20261130, 69, FZ.DATASETS.index(name), 7]))
    W = None
    if do_boot:
        idx = brng.integers(0, len(ug_te), size=(B, len(ug_te)))
        Wg = np.stack([np.bincount(row, minlength=len(ug_te)) for row in idx]).astype(float)
        W = Wg[:, inv]
    for k, v in diffs.items():
        e = dict(estimate=float(v.mean()))
        if do_boot:
            bs = (W * v).sum(1) / W.sum(1)
            e.update(lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), p=L.boot_p(bs))
        res["diffs"][k] = e
    return res


def main():
    D, sha = FZ.load()
    OUT.mkdir(exist_ok=True)
    main_res = dict(bundle_sha256=sha, bootstrap_draws=B, protocol_commit="69ba09f", sets=[])
    for si, name in enumerate(FZ.DATASETS):
        seed = np.random.SeedSequence([20261130, 69, si])
        main_res["sets"].append(run_split(name, D[name], seed))
    # Holm over the ten primary tests
    tests = [(s["dataset"], c) for s in main_res["sets"] for c in ("C1_pearson_minus_proper", "C2_corr_ls_tilt_minus_proper")]
    ps = [next(s for s in main_res["sets"] if s["dataset"] == ds)["diffs"][c]["p"] for ds, c in tests]
    adj = L.holm(ps)
    for (ds, c), a in zip(tests, adj):
        next(s for s in main_res["sets"] if s["dataset"] == ds)["diffs"][c]["p_holm"] = float(a)
    (OUT / "real_data_main.json").write_text(json.dumps(main_res, indent=1) + "\n")
    if "--sensitivity" in sys.argv:
        sens = []
        for si, name in enumerate(FZ.DATASETS):
            for s in range(1, 11):
                r = run_split(name, D[name], np.random.SeedSequence([20261130, 69, si, s]), do_boot=False)
                sens.append(dict(dataset=name, split=s, C1=r["diffs"]["C1_pearson_minus_proper"]["estimate"],
                                 C2=r["diffs"]["C2_corr_ls_tilt_minus_proper"]["estimate"]))
        (OUT / "real_data_sensitivity.json").write_text(json.dumps(sens, indent=1) + "\n")
    print(json.dumps({s["dataset"]: s["diffs"] for s in main_res["sets"]}, indent=1))


if __name__ == "__main__":
    main()
