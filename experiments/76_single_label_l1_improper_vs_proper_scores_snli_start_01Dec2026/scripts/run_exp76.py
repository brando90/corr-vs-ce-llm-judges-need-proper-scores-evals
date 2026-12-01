"""Experiment 76: single-label L1 (= 2 TVD to a one-hot label) versus Brier / log loss on SNLI.

Usage: python run_exp76.py [--out ../results]
Reads the frozen Experiment 39 bundle via the Experiment 57 loader and the ChaosNLI-SNLI raw jsonl (old_labels).
Deterministic (seeded). See PROTOCOL.md for the pre-registered design.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("frozen", next((REPO / "experiments").glob("57_*/scripts/frozen.py")))
FZ = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(FZ)

SEED = 20261201
EPS = 1e-6
K = 3
TGRID = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 4.0, float("inf")]
NBOOT = 2000
OLD = {"contradiction": 0, "neutral": 1, "entailment": 2}  # bundle order [c, n, e]
RULES = ["l1", "brier", "logloss", "rps"]


def floor(q):
    return (1 - K * EPS) * q + EPS


def temper(q, T):
    q = np.asarray(q, float)
    if T == 0.0:
        m = q.max(axis=-1, keepdims=True)
        h = (np.isclose(q, m, rtol=0, atol=1e-12)).astype(float)
        return h / h.sum(axis=-1, keepdims=True)
    if np.isinf(T):
        return np.full_like(q, 1.0 / q.shape[-1])
    with np.errstate(divide="ignore"):
        lq = np.log(q) / T
    lq = lq - lq.max(axis=-1, keepdims=True)
    w = np.exp(lq)
    return w / w.sum(axis=-1, keepdims=True)


def score_all_labels(q):
    """[N, K] forecast -> dict rule -> [N, K] score for each possible label y."""
    qf = floor(q)
    N = q.shape[0]
    out = {r: np.empty((N, K)) for r in RULES}
    cq = np.cumsum(qf, axis=1)[:, :-1]
    for y in range(K):
        e = np.zeros(K); e[y] = 1
        out["l1"][:, y] = np.abs(qf - e).sum(1)
        out["brier"][:, y] = ((qf - e) ** 2).sum(1)
        out["logloss"][:, y] = -np.log(qf[:, y])
        ce = np.cumsum(e)[:-1]
        out["rps"][:, y] = ((cq - ce) ** 2).sum(1) / (K - 1)
    return out


def tvd(q, p):
    return 0.5 * np.abs(floor(q) - p).sum(1)


class Boot:
    """Group-clustered percentile bootstrap with fixed weights shared by all contrasts (paired)."""

    def __init__(self, groups, seed_parts, n=NBOOT):
        _, gidx = np.unique(groups, return_inverse=True)
        G = gidx.max() + 1
        rng = np.random.default_rng(np.random.SeedSequence([SEED, 76, *seed_parts]))
        cnt = np.stack([np.bincount(rng.integers(0, G, G), minlength=G) for _ in range(n)])
        self.W = cnt[:, gidx].astype(float)

    def ci(self, v):
        v = np.asarray(v, float)
        d = self.W @ v / self.W.sum(1)
        m = float(v.mean())
        lo, hi = np.percentile(d, [2.5, 97.5])
        p = 2 * min((d <= 0).mean(), (d >= 0).mean())
        return {"mean": m, "lo": float(lo), "hi": float(hi), "p": float(max(p, 1.0 / len(d)))}


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj


def load():
    data, sha = FZ.load()
    d = data["chaosnli_snli"]
    E39 = next((REPO / "experiments").glob("39_*"))
    rawp = E39 / "data" / "raw" / "chaosNLI_snli.jsonl"
    raw = {}
    for line in open(rawp):
        r = json.loads(line)
        raw[r["uid"]] = r
    ids = [i.split("/", 1)[1] for i in d["ids"]]
    old = [[OLD[x] for x in raw[i]["old_labels"]] for i in ids]
    for i, c in zip(ids, d["counts"]):  # alignment check: raw [e, n, c] reversed = bundle [c, n, e]
        assert list(np.array(raw[i]["label_count"])[[2, 1, 0]]) == list(c)
    rb, _ = FZ.L.load_bundle()
    r = rb["chaosnli_snli"]
    assert [str(x) for x in r["ids"]] == list(d["ids"])
    d["dev_idx"], d["test_idx"], d["judge_valid"] = np.asarray(r["dev_idx"]), np.asarray(r["test_idx"]), np.asarray(r["judge_valid"])
    return d, old, sha, hashlib.sha256(open(rawp, "rb").read()).hexdigest()


def splits(d, old):
    N = len(d["ids"])
    yA, pA, pB, yB, yC, pC = [], [], [], [], [], []
    for i in range(N):
        rng = np.random.default_rng(np.random.SeedSequence([SEED, 76, i]))
        r = rng.permutation(d["ratings"][i])
        yA.append(int(r[0]))
        pA.append(np.bincount(r[1:50], minlength=K) / 49.0)
        pB.append(np.bincount(r[50:], minlength=K) / 50.0)
        o = list(old[i])
        j = int(rng.integers(len(o)))
        yB.append(o[j])
        rest = o[:j] + o[j + 1:]
        yC.append(o[j])
        pC.append(np.bincount(rest, minlength=K) / len(rest))
    return (np.array(yA), np.array(pA), np.array(pB), np.array(yB), np.array(yC), np.array(pC))


def bases(d, pA):
    B = {FZ.SHORT[j]: d["P"][:, jj, :] for jj, j in enumerate(FZ.JUDGES)}
    B["Oracle"] = pA
    return B


def per_item(q, y, pref):
    """Per-item single-label scores (label y), panel scores (E over reference pref) and TVD to pref."""
    S = score_all_labels(q)
    N = len(y)
    single = {r: S[r][np.arange(N), y] for r in RULES}
    panel = {r: (S[r] * pref).sum(1) for r in RULES}
    return single, panel, tvd(q, pref)


def calib_T(q, counts, idx):
    """T* minimizing dev log loss against all ratings (counts), grid log T in [-3, 3] step 0.01."""
    best = None
    for lt in np.round(np.arange(-3, 3.0001, 0.01), 2):
        qt = floor(temper(q[idx], float(np.exp(lt))))
        ll = float(-(counts[idx] * np.log(qt)).sum() / counts[idx].sum())
        if best is None or ll < best[0]:
            best = (ll, float(np.exp(lt)))
    return best[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "results"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d, old, sha, rawsha = load()
    yA, pA, pB, yB, yC, pC = splits(d, old)
    groups = np.array(d["groups"])
    N = len(yA)
    boot = Boot(groups, [1])
    res = {"meta": {"bundle_sha256": sha, "raw_snli_sha256": rawsha, "n_items": N, "eps": EPS, "n_boot": NBOOT,
                    "n_groups": int(len(np.unique(groups))), "label_order": ["contradiction", "neutral", "entailment"],
                    "judge_valid_frac": {FZ.SHORT[j]: float(np.mean(d.get("judge_valid", np.ones((N, 5)))[:, k]))
                                         for k, j in enumerate(FZ.JUDGES)} if "judge_valid" in d else None}}
    B = bases(d, pA)

    # ---------- curves (design A)
    curves = []
    cache = {}
    for name, q in B.items():
        for T in TGRID:
            qt = temper(q, T)
            s, pn, tv = per_item(qt, yA, pB)
            cache[(name, T)] = (s, pn, tv)
            row = {"base": name, "T": T}
            for r in RULES:
                row[f"single_{r}"] = boot.ci(s[r])
                row[f"panel_{r}"] = boot.ci(pn[r])
            row["tvd_to_pB"] = boot.ci(tv)
            curves.append(row)
    res["curves_A"] = curves

    def mean_of(name, T, kind, r=None):
        s, pn, tv = cache[(name, T)]
        return float((tv if kind == "tvd" else (s if kind == "single" else pn)[r]).mean())

    def contrast(n1, T1, n2, T2, kind, r=None):
        s1, p1, t1 = cache[(n1, T1)]
        s2, p2, t2 = cache[(n2, T2)]
        if kind == "tvd":
            return boot.ci(t1 - t2)
        x1 = (s1 if kind == "single" else p1)[r]
        x2 = (s2 if kind == "single" else p2)[r]
        return boot.ci(x1 - x2)

    H = {}
    # H1: monotone L1 in decreasing T (panel and single); argmax(oracle) beats oracle on single L1
    order = [float("inf"), 4.0, 2.0, 1.5, 1.0, 0.75, 0.5, 0.25, 0.0]
    mono = {}
    for name in B:
        for kind in ["panel", "single"]:
            v = [mean_of(name, T, kind, "l1") for T in order]
            mono[f"{name}|{kind}"] = {"values_T_inf_to_0": v, "strictly_decreasing": bool(all(x > y for x, y in zip(v, v[1:]))),
                                      "argmin_T": order[int(np.argmin(v))]}
    n_mono = sum(mono[f"{n}|panel"]["strictly_decreasing"] for n in B)
    c_or = contrast("Oracle", 0.0, "Oracle", 1.0, "single", "l1")
    H["H1"] = {"monotone": mono, "n_strict_panel": n_mono, "argmax_minus_oracle_single_l1": c_or,
               "pass": bool(n_mono >= 5 and c_or["hi"] < 0)}
    # H2
    h2 = {}
    for r in ["brier", "logloss"]:
        for T in [0.0, 0.5, 2.0]:
            h2[f"{r}|oracle_T{T}_minus_T1"] = contrast("Oracle", T, "Oracle", 1.0, "single", r)
            h2[f"{r}|oracle_T{T}_minus_T1|panel"] = contrast("Oracle", T, "Oracle", 1.0, "panel", r)
    argminT = {}
    for name in B:
        for r in ["brier", "logloss"]:
            for kind in ["single", "panel"]:
                v = [mean_of(name, T, kind, r) for T in TGRID]
                argminT[f"{name}|{r}|{kind}"] = TGRID[int(np.argmin(v))]
    ok2 = all(h2[f"{r}|oracle_T{T}_minus_T1"]["lo"] > 0 for r in ["brier", "logloss"] for T in [0.0, 0.5, 2.0])
    ok2 &= all(argminT[f"{n}|{r}|single"] > 0 for n in B if n != "Oracle" for r in ["brier", "logloss"])
    H["H2"] = {"contrasts": h2, "argmin_T": argminT, "pass": bool(ok2)}
    # H3: (honest, argmax) reversals, Holm over 12
    pairs = list(B)
    tests = []
    for name in pairs:
        cl = contrast(name, 1.0, name, 0.0, "single", "l1")      # honest - argmax; >0 means L1 prefers argmax
        cb = contrast(name, 1.0, name, 0.0, "single", "brier")   # <0 means Brier prefers honest
        tests.append((name, cl, cb))
    adj = holm([t[1]["p"] for t in tests] + [t[2]["p"] for t in tests])
    rev = {}
    for i, (name, cl, cb) in enumerate(tests):
        rev[name] = {"l1_honest_minus_argmax": cl, "brier_honest_minus_argmax": cb,
                     "holm_l1": float(adj[i]), "holm_brier": float(adj[i + len(tests)]),
                     "reversal": bool(cl["mean"] > 0 and cb["mean"] < 0 and adj[i] < 0.05 and adj[i + len(tests)] < 0.05)}
    nj = sum(rev[n]["reversal"] for n in pairs if n != "Oracle")
    H["H3"] = {"pairs": rev, "n_judge_reversals": nj, "oracle_reversal": rev["Oracle"]["reversal"],
               "pass": bool(rev["Oracle"]["reversal"] and nj >= 3)}
    # H3 exploratory: 45 pairs among 10 judge forecasters
    F = [(n, T) for n in pairs if n != "Oracle" for T in (1.0, 0.0)]
    pl, raw_tests = [], []
    for i in range(len(F)):
        for j in range(i + 1, len(F)):
            cl = contrast(*F[i], *F[j], "single", "l1")
            cb = contrast(*F[i], *F[j], "single", "brier")
            pl.append((F[i], F[j], cl, cb))
    adj = holm([t[2]["p"] for t in pl] + [t[3]["p"] for t in pl])
    n_rev, n_sign = 0, 0
    exp_pairs = []
    for k, (f1, f2, cl, cb) in enumerate(pl):
        sig = adj[k] < 0.05 and adj[k + len(pl)] < 0.05
        opp = np.sign(cl["mean"]) != np.sign(cb["mean"])
        n_sign += int(opp)
        n_rev += int(opp and sig)
        exp_pairs.append({"a": f"{f1[0]}@T{f1[1]}", "b": f"{f2[0]}@T{f2[1]}", "l1": cl, "brier": cb,
                          "holm_l1": float(adj[k]), "holm_brier": float(adj[k + len(pl)]), "sig_reversal": bool(opp and sig)})
    H["H3_exploratory"] = {"n_pairs": len(pl), "n_sign_disagree": n_sign, "n_sig_reversals": n_rev, "pairs": exp_pairs}
    # H4: TVD to pB
    c4 = contrast("Oracle", 0.0, "Oracle", 1.0, "tvd")
    tv_or = [mean_of("Oracle", T, "tvd") for T in TGRID]
    argmin_tvd = {n: TGRID[int(np.argmin([mean_of(n, T, "tvd") for T in TGRID]))] for n in B}
    judge_tvd = {n: contrast(n, 0.0, n, 1.0, "tvd") for n in B if n != "Oracle"}
    nj4 = sum(v["mean"] > 0 for v in judge_tvd.values())
    H["H4"] = {"oracle_argmax_minus_honest_tvd": c4, "oracle_tvd_by_T": dict(zip([str(t) for t in TGRID], tv_or)),
               "argmin_T_tvd": argmin_tvd, "judge_argmax_minus_honest_tvd": judge_tvd, "n_judges_honest_better": nj4,
               "pass": bool(c4["lo"] > 0 and argmin_tvd["Oracle"] in (0.75, 1.0, 1.5) and nj4 >= 4)}
    # H5: calibrated T* on dev, evaluated on test
    dev, test = np.asarray(d.get("dev_idx")), np.asarray(d.get("test_idx"))
    if dev.size == 0 or test.size == 0:
        raise SystemExit("bundle lacks dev/test indices")
    btest = Boot(groups[test], [5])
    h5 = {}
    for name in B:
        if name == "Oracle":
            continue
        q = B[name]
        Ts = calib_T(q, d["counts"], dev)
        sT, pT, _ = per_item(temper(q, Ts)[test], yA[test], pB[test])
        s0, p0, _ = per_item(temper(q, 0.0)[test], yA[test], pB[test])
        s1, p1, _ = per_item(q[test], yA[test], pB[test])
        h5[name] = {"T_star": Ts,
                    "logloss_Tstar_minus_argmax": btest.ci(sT["logloss"] - s0["logloss"]),
                    "brier_Tstar_minus_argmax": btest.ci(sT["brier"] - s0["brier"]),
                    "l1_Tstar_minus_argmax": btest.ci(sT["l1"] - s0["l1"]),
                    "logloss_Tstar_minus_raw": btest.ci(sT["logloss"] - s1["logloss"]),
                    "brier_Tstar_minus_raw": btest.ci(sT["brier"] - s1["brier"])}
    H["H5"] = {"judges": h5, "n_test": int(test.size),
               "pass": bool(all(v["logloss_Tstar_minus_argmax"]["mean"] < 0 and v["brier_Tstar_minus_argmax"]["mean"] < 0
                                for v in h5.values()))}
    res["hypotheses"] = H

    # ---------- secondary designs B-SNLI and C-SNLI-only: signs of H1-H3 contrasts
    sec = {}
    pChaos = d["counts"] / d["counts"].sum(1, keepdims=True)
    for dname, y, poracle, pref in [("B_SNLI", yB, pChaos, pChaos), ("C_SNLI_only", yC, pC, pChaos)]:
        Bd = dict(B); Bd["Oracle"] = poracle
        out = {}
        for name, q in Bd.items():
            s1, _, t1 = per_item(q, y, pref)
            s0, _, t0 = per_item(temper(q, 0.0), y, pref)
            out[name] = {"l1_honest_minus_argmax": boot.ci(s1["l1"] - s0["l1"]),
                         "brier_honest_minus_argmax": boot.ci(s1["brier"] - s0["brier"]),
                         "logloss_honest_minus_argmax": boot.ci(s1["logloss"] - s0["logloss"]),
                         "l1_by_T": [float(per_item(temper(q, T), y, pref)[0]["l1"].mean()) for T in order]}
        sec[dname] = out
    res["secondary"] = sec

    # ---------- identity check on real forecasts: panel L1 == 1 + sum q (1 - 2 pB) (floored q)
    q = floor(B["Astra"])
    lhs = (score_all_labels(B["Astra"])["l1"] * pB).sum(1)
    rhs = 1 + (q * (1 - 2 * pB)).sum(1)
    res["meta"]["identity_max_abs_err"] = float(np.abs(lhs - rhs).max())

    with open(os.path.join(a.out, "exp76_results.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True, default=lambda o: float(o) if isinstance(o, np.floating) else str(o))
    print(json.dumps({k: v.get("pass") for k, v in H.items() if isinstance(v, dict) and "pass" in v}, indent=1))


if __name__ == "__main__":
    main()
