#!/usr/bin/env python3
"""Experiment 93 (protocol: ../PROTOCOL.md): copy of Exp 92 run_exp92.py with the fixed calibrator (CAL) and macro one-vs-rest correlations on SNLI/MNLI-m.

Run:  python run_exp92.py --labels86 PATH/labels.json [--workers 8] [--smoke]
CPU only, no model calls. Writes ../results/ (or ../results_smoke/ with --smoke, where human counts are shuffled across items so no real result is visible).
"""
from __future__ import annotations

import argparse, csv, hashlib, json, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import rankdata, kendalltau

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
SEED = 20261293
NOMINAL = {'chaosnli_snli', 'chaosnli_mnli'}
CANDS = {'F0': dict(clip=1e-6, ridge=1e-3, maxiter=500, gtol=1e-5), 'F1': dict(clip=1e-6, ridge=1e-3, maxiter=10000, gtol=1e-8),
         'F2': dict(clip=1e-3, ridge=1e-2, maxiter=2000, gtol=1e-5), 'F3': dict(clip=1e-3, ridge=1e-1, maxiter=2000, gtol=1e-5)}
CAL = dict(CANDS['F0'])
JUDGES = ["gpt-6-astra", "claude-opus-5-5", "kimi-k3", "glm-5.3", "deepseek-v4.1-flash"]
SETS86 = ["mhs_hate", "wiki_toxicity", "popquorn_offensiveness", "md_agreement"]
SETS59 = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990"]
SETS = SETS59 + SETS86
RULE = {s: ("brier" if s.startswith("chaosnli") else "nrps") for s in SETS}
GRID = [25, 50, 100, 200]
SPLITS, BOOT1 = 2, 2000
FAIL = [0, 0]  # per-split counters: failed / total calibrator fits
EQ = 0.01
G = {}  # global data, filled per process


def floor(p):
    p = np.asarray(p, float); k = p.shape[-1]; return (1 - k * 1e-6) * p + 1e-6


def item_risk(q, h, rule):
    """Per-item expected score of one random rating with distribution h (linear in h, so unbiased for single ratings)."""
    if rule == "brier":
        return (q * q).sum(-1) - 2 * (q * h).sum(-1) + 1.0
    F, Gc = np.cumsum(q, -1)[..., :-1], np.cumsum(h, -1)[..., :-1]
    return (F * F - 2 * F * Gc + Gc).mean(-1)


def feats(q):
    return np.column_stack([np.log(np.maximum(q, CAL["clip"])), np.ones(len(q))])


def fit_cal(q, cnt, ridge=None):
    ridge = CAL["ridge"] if ridge is None else ridge
    """Experiment 86 calibrator: multinomial affine map on log q, ridge toward identity."""
    x = feats(q); n, d = x.shape; k = q.shape[1]; tot = cnt.sum()
    def f(wf):
        W = wf.reshape(d, k); z = x @ W; z -= z.max(1, keepdims=True)
        lp = z - np.log(np.exp(z).sum(1, keepdims=True)); p = np.exp(lp)
        ll = -(cnt * lp).sum() / tot; g = x.T @ (p * cnt.sum(1, keepdims=True) - cnt) / tot
        pen = W.copy(); pen[-1] = 0; pen[:k, :] -= np.eye(k)
        return ll + 0.5 * ridge * (pen ** 2).sum(), (g + ridge * pen).ravel()
    w0 = np.zeros((d, k)); w0[:k, :] = np.eye(k)
    res = minimize(f, w0.ravel(), jac=True, method="L-BFGS-B", options={"maxiter": CAL["maxiter"], "gtol": CAL["gtol"]})
    FAIL[1] += 1; FAIL[0] += int(not res.success)
    return res.x.reshape(d, k)


def apply_cal(W, q):
    z = feats(q) @ W; z -= z.max(1, keepdims=True); e = np.exp(z); return floor(e / e.sum(1, keepdims=True))


def temp_apply(T, q):
    z = np.log(q) / T; z -= z.max(1, keepdims=True); e = np.exp(z); return floor(e / e.sum(1, keepdims=True))


def fit_temp(q, onehot):
    lq = np.log(q)
    def f(lt):
        z = lq / np.exp(lt); z -= z.max(1, keepdims=True); lp = z - np.log(np.exp(z).sum(1, keepdims=True)); return -(onehot * lp).sum(1).mean()
    return float(np.exp(minimize_scalar(f, bounds=(-3, 3), method="bounded").x))


def ovr_corr(q, y, K, pearson=False):
    """PROTOCOL defect 2: macro one-vs-rest correlation between q_c and 1[y = c], over classes where both vary."""
    v = [rank_corr(q[:, c], (y == c).astype(float), pearson) for c in range(K)]
    v = [x for x in v if np.isfinite(x)]
    return float(np.mean(v)) if v else -np.inf


def rank_corr(x, y, pearson=False):
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    if not pearson:
        x, y = rankdata(x), rankdata(y)
    return float(np.corrcoef(x, y)[0, 1])


# ---------------------------------------------------------------- data
def load(labels86, smoke):
    sys.path.insert(0, str(next((REPO / "experiments").glob("57_*/scripts"))))
    import frozen as Z
    d59, sha = Z.load()
    data = {}
    for s in SETS59:
        d = d59[s]
        grp = {g: i for i, g in enumerate(dict.fromkeys(d["groups"]))}
        data[s] = dict(P=np.asarray(d["P"], float), C=np.asarray(d["counts"], float), groups=np.array([grp[g] for g in d["groups"]]), K=int(d["K"]))
    lab = json.loads(Path(labels86).read_text())
    fdir = next((REPO / "experiments").glob("86_*")) / "api" / "forecasts"
    fc = {}
    for j in JUDGES:
        fc[j] = {r["id"]: r for r in (json.loads(l) for l in (fdir / f"{j}.jsonl").read_text().splitlines() if l.strip())}
    for s in SETS86:
        ids = sorted(i for i in lab if i.startswith(s + "/"))
        C = np.array([lab[i]["counts"] for i in ids], float)
        P = np.stack([floor(np.array([fc[j][i]["p"] for i in ids], float)) for j in JUDGES], 1)
        data[s] = dict(P=P, C=C, groups=np.arange(len(ids)), K=C.shape[1])
    if smoke:
        rng = np.random.default_rng(1)
        for s in SETS:
            data[s]["C"] = data[s]["C"][rng.permutation(len(data[s]["C"]))]
    meta = dict(bundle_sha256=sha, labels86_sha256=hashlib.sha256(Path(labels86).read_bytes()).hexdigest(), smoke=smoke)
    return data, meta


def _init(labels86, smoke, splits=None, cal=None):
    global SPLITS
    if cal:
        CAL.update(CANDS[cal])
    if splits:
        SPLITS = splits
    G["data"], G["meta"] = load(labels86, smoke)


# ---------------------------------------------------------------- part 1 and 2
def part12(si, s):
    d = G["data"][s]; P, C, grp, rule = d["P"], d["C"], d["groups"], RULE[s]
    H = C / C.sum(1, keepdims=True); N, nj, K = P.shape; v = np.arange(K, dtype=float)
    ug = np.unique(grp); rng = np.random.default_rng(np.random.SeedSequence([SEED, 92, 1, si]))
    fold_g = dict(zip(ug[rng.permutation(len(ug))], np.arange(len(ug)) % 5)); fold = np.array([fold_g[g] for g in grp])
    base = np.zeros((N, K)); Qc = np.zeros_like(P)
    for f in range(5):
        tr, te = fold != f, fold == f
        base[te] = floor(C[tr].sum(0) / C[tr].sum())
        for j in range(nj):
            Qc[te, j] = apply_cal(fit_cal(P[tr, j], C[tr]), P[te, j])
    sb = item_risk(base, H, rule)
    sr = np.stack([item_risk(P[:, j], H, rule) for j in range(nj)], 1)
    sc = np.stack([item_risk(Qc[:, j], H, rule) for j in range(nj)], 1)
    hm = H @ v; xm = P @ v
    # agreement terciles
    a = H.max(1); order = rng.permutation(N); r = np.empty(N); r[order[np.lexsort((np.arange(N), a[order]))]] = np.arange(N)
    terc = np.minimum((r * 3 // N).astype(int), 2)  # 0 = low agreement, 2 = high
    gi = {g: np.where(grp == g)[0] for g in ug}
    boot = np.random.default_rng(np.random.SeedSequence([SEED, 92, 2, si]))
    stats = {k: [] for k in ("raw", "cal", "spear", "pear", "cost", "strat_raw", "strat_cost", "strat_spear")}
    def compute(w):
        out = {}
        out["raw"] = 1 - (w @ sr) / (w @ sb); out["cal"] = 1 - (w @ sc) / (w @ sb)
        idx = np.repeat(np.arange(N), w.astype(int))
        out["spear"] = np.array([rank_corr(xm[idx, j], hm[idx]) for j in range(nj)])
        out["pear"] = np.array([rank_corr(xm[idx, j], hm[idx], True) for j in range(nj)])
        sr_t, sc_t, sp_t = [], [], []
        for t in range(3):
            wt = w * (terc == t); sbt = wt @ sb; sball = (w @ sb) * wt.sum() / w.sum()  # AMENDMENT_01: cost scaled by the full-set mean base risk
            sr_t.append(1 - (wt @ sr) / sbt); sc_t.append((wt @ sr - wt @ sc) / sball)
            it = np.repeat(np.arange(N), wt.astype(int))
            sp_t.append([rank_corr(xm[it, j], hm[it]) for j in range(nj)])
        out["strat_raw"] = np.array(sr_t); out["strat_cost"] = np.array(sc_t); out["strat_spear"] = np.array(sp_t)
        return out
    point = compute(np.ones(N))
    for b in range(BOOT1):
        pick = boot.integers(0, len(ug), len(ug)); w = np.zeros(N)
        for g in ug[pick]:
            w[gi[g]] += 1
        o = compute(w)
        for k in stats:
            stats[k].append(o[k] if k in o else None)
    B = {k: np.array(v) for k, v in stats.items() if k in point}
    return dict(set=s, point={k: v.tolist() for k, v in point.items()}, boot={k: v for k, v in B.items()}, n_items=N, n_groups=len(ug),
                tercile_agreement=[[float(a[terc == t].min()), float(a[terc == t].max())] for t in range(3)])


# ---------------------------------------------------------------- part 3 (AMENDMENT_01: distinct labeled items, random tie-breaks, kappa/accuracy selectors, TVD target, fit diagnostics)
REPS_N = {25: 1000, 50: 250, 100: 1000, 200: 250}


def pick_max(v, rng):
    v = np.asarray(v, float); m = np.max(v)
    if not np.isfinite(m):
        return int(rng.integers(len(v))), 1, 1
    c = np.where(v >= m - 1e-12)[0]
    return int(rng.choice(c)), int(len(c) > 1), 0


def kappa_acc(q, y, K):
    a = q.argmax(1); po = float((a == y).mean())
    pe = sum((a == c).mean() * (y == c).mean() for c in range(K))
    kap = (po - pe) / (1 - pe) if 1 - pe > 1e-12 else -np.inf
    return kap, po


def rep_task(args):
    si, ni, rep = args
    s = SETS[si]; d = G["data"][s]; P, C, grp, rule = d["P"], d["C"], d["groups"], RULE[s]
    H = C / C.sum(1, keepdims=True); N, nj, K = P.shape; v = np.arange(K, dtype=float)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 92, si, ni, rep]))
    ug = np.unique(grp); gi = {g: np.where(grp == g)[0] for g in ug}
    draw = ug[rng.integers(0, len(ug), len(ug))]
    mult = {}
    for g in draw:
        mult[g] = mult.get(g, 0) + 1
    uniq = np.array(sorted(mult))
    out = []
    for sp in range(SPLITS):
        FAIL[0] = 0; FAIL[1] = 0
        perm = uniq[rng.permutation(len(uniq))]; poolg = perm[: len(perm) // 2]; testg = perm[len(perm) // 2:]
        idxP = np.concatenate([np.repeat(gi[g], mult[g]) for g in poolg]); idxT = np.concatenate([np.repeat(gi[g], mult[g]) for g in testg])
        uP = np.unique(idxP)  # distinct items: one rating per labeled item
        n = min(GRID[ni], len(uP))
        Li = rng.choice(uP, size=n, replace=False)
        y = np.array([rng.choice(K, p=H[i]) for i in Li]); oh = np.eye(K)[y]
        Lg = grp[Li]; ulg = np.unique(Lg); fg = dict(zip(ulg[rng.permutation(len(ulg))], np.arange(len(ulg)) % 3)); folds = np.array([fg[g] for g in Lg])
        HT = H[idxT]
        base = floor(C[idxP].sum(0) / C[idxP].sum()); bt = item_risk(np.tile(base, (len(idxT), 1)), HT, rule).mean()
        sA, sAP, sK, sAcc, rawL, cvB, cvB2, rawT, calT, tvdT = (np.zeros(nj) for _ in range(10))
        for j in range(nj):
            qL = P[Li, j]
            if s in NOMINAL:
                sA[j] = ovr_corr(qL, y, K); sAP[j] = ovr_corr(qL, y, K, True)
            else:
                sA[j] = rank_corr(qL @ v, y.astype(float)); sAP[j] = rank_corr(qL @ v, y.astype(float), True)
            sK[j], sAcc[j] = kappa_acc(qL, y, K)
            rawL[j] = item_risk(qL, oh, rule).mean()
            rawT[j] = item_risk(P[idxT, j], HT, rule).mean()
            tvdT[j] = 0.5 * np.abs(P[idxT, j] - HT).sum(1).mean()
            calT[j] = item_risk(apply_cal(fit_cal(qL, oh), P[idxT, j]), HT, rule).mean()
            s1 = np.zeros(n); s2 = np.zeros(n)
            for f in range(3):
                te = folds == f
                if te.sum() == 0 or (~te).sum() == 0:
                    continue
                s1[te] = item_risk(apply_cal(fit_cal(qL[~te], oh[~te]), qL[te]), oh[te], rule)
                s2[te] = item_risk(temp_apply(fit_temp(qL[~te], oh[~te]), qL[te]), oh[te], rule)
            cvB[j] = s1.mean(); cvB2[j] = s2.mean()
        pk, tie, const = {}, {}, {}
        for k, vec in (("A", sA), ("AP", sAP), ("K", sK), ("Acc", sAcc), ("C", -rawL), ("B", -cvB), ("B2", -cvB2)):
            pk[k], tie[k], const[k] = pick_max(vec, rng)
        oc, orw, otv = int(np.argmin(calT)), int(np.argmin(rawT)), int(np.argmin(tvdT))
        rec = dict(set=s, n_grid=GRID[ni], n_used=int(n), rep=rep, split=sp, oracle_cal=oc, oracle_raw=orw, oracle_cal_skill=float(1 - calT[oc] / bt),
                   oracle_raw_skill=float(1 - rawT[orw] / bt), fit_calls=FAIL[1], fit_fail=FAIL[0])
        for k, j in pk.items():
            rec[f"pick_{k}"] = j; rec[f"tie_{k}"] = tie[k]; rec[f"undef_{k}"] = const[k]
            rec[f"regcal_{k}"] = float((calT[j] - calT[oc]) / bt)
            rec[f"regraw_{k}"] = float((rawT[j] - rawT[orw]) / bt)
            rec[f"regtvd_{k}"] = float(tvdT[j] - tvdT[otv])
        out.append(rec)
    return out


# ---------------------------------------------------------------- main
def pci(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))] if len(x) else [float("nan")] * 2


def holm(p):
    p = np.asarray(p, float); m = len(p); order = np.argsort(p); adj = np.empty(m); run = 0
    for k, j in enumerate(order):
        run = max(run, min(1, (m - k) * p[j])); adj[j] = run
    return adj


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


FAMILY = {"chaosnli_snli": "ChaosNLI", "chaosnli_mnli": "ChaosNLI", "chaosnli_alphanli": "ChaosNLI", "dices350": "DICES", "dices990": "DICES",
          "mhs_hate": "MHS", "wiki_toxicity": "WikiTox", "popquorn_offensiveness": "POPQUORN", "md_agreement": "MD"}
DIFFS = [("cal", "A", "B"), ("cal", "AP", "B"), ("cal", "A", "C"), ("cal", "AP", "C"), ("cal", "A", "B2"), ("cal", "K", "B"), ("cal", "Acc", "B"),
         ("raw", "A", "C"), ("raw", "AP", "C"), ("raw", "K", "C"), ("raw", "Acc", "C"), ("tvd", "A", "C"), ("tvd", "AP", "C"), ("tvd", "K", "C"), ("tvd", "Acc", "C")]


def rule3(summ, n, tgt, a, b):
    rows = {r["set"]: r for r in summ if r["n_grid"] == n}
    key = f"{tgt}_{a}_minus_{b}"
    m = {s: (rows[s][key], rows[s][key + "_lo"], rows[s][key + "_hi"]) for s in SETS}
    hu = holm([rows[s][key + "_p_up"] for s in SETS]); hd = holm([rows[s][key + "_p_dn"] for s in SETS])
    up = [s for i, s in enumerate(SETS) if hu[i] < 0.05]; dn = [s for i, s in enumerate(SETS) if hd[i] < 0.05]
    eq = [s for s, v in m.items() if v[1] >= -EQ and v[2] <= EQ]
    fam_up = sorted({FAMILY[s] for s in up}); fam_dn = sorted({FAMILY[s] for s in dn})
    return dict(key=key, n=n, per_set=m, holm_sig_proper_better=up, holm_sig_corr_better=dn, ci_above_0=[s for s, v in m.items() if v[1] > 0],
                ci_below_0=[s for s, v in m.items() if v[2] < 0], equivalent_within_1pt=eq, families_proper_better=fam_up, families_corr_better=fam_dn)


def decide(r, better_label="proper better"):
    if len(r["holm_sig_proper_better"]) >= 5:
        return better_label
    if len(r["holm_sig_corr_better"]) >= 5:
        return "correlation better"
    if len(r["equivalent_within_1pt"]) >= 5:
        return "equivalent (correlation catches up)"
    return "inconclusive"


def main():
    global SPLITS, BOOT1
    ap = argparse.ArgumentParser(); ap.add_argument("--labels86", required=True); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--splits", type=int, default=10); ap.add_argument("--budgets", default="25,100"); ap.add_argument("--outdir", default="results"); ap.add_argument("--cal", default="F0")
    a = ap.parse_args(); SPLITS = a.splits; CAL.update(CANDS[a.cal])
    bud = [int(x) for x in a.budgets.split(",")]
    for k in list(REPS_N):
        if k not in bud: REPS_N[k] = 0
    if a.smoke:
        for k in REPS_N: REPS_N[k] = 3
        BOOT1 = 20
    out = EXP / ("results_smoke" if a.smoke else a.outdir); out.mkdir(exist_ok=True)
    _init(a.labels86, a.smoke); t0 = time.time()
    hyp = dict(calibrator=a.cal, cal_params=CAL, meta=G["meta"], reps_per_budget=REPS_N, splits=a.splits, boot_part1=BOOT1, protocol="Exp 93 PROTOCOL.md")
    with Pool(a.workers, initializer=_init, initargs=(a.labels86, a.smoke, a.splits, a.cal)) as pool:
        res = pool.starmap(part12, list(enumerate(SETS)))
    cells, strata, h1sets, taus, pooled, h2 = [], [], [], {}, [], {}
    for r in res:
        s, p, b = r["set"], r["point"], r["boot"]
        for j, jn in enumerate(JUDGES):
            c = dict(set=s, judge=jn, n_items=r["n_items"], raw_skill=p["raw"][j], raw_lo=pci(b["raw"][:, j])[0], raw_hi=pci(b["raw"][:, j])[1],
                     cal_skill=p["cal"][j], cal_lo=pci(b["cal"][:, j])[0], cal_hi=pci(b["cal"][:, j])[1],
                     spearman=p["spear"][j], spear_lo=pci(b["spear"][:, j])[0], spear_hi=pci(b["spear"][:, j])[1],
                     pearson=p["pear"][j], pear_lo=pci(b["pear"][:, j])[0], pear_hi=pci(b["pear"][:, j])[1])
            cells.append(c); pooled.append((c["spearman"], c["raw_skill"]))
            for t in range(3):
                strata.append(dict(set=s, judge=jn, tercile=["low", "mid", "high"][t], agree_min=r["tercile_agreement"][t][0], agree_max=r["tercile_agreement"][t][1],
                                   raw_skill=p["strat_raw"][t][j], cal_cost=p["strat_cost"][t][j], cal_cost_lo=pci(b["strat_cost"][:, t, j])[0], cal_cost_hi=pci(b["strat_cost"][:, t, j])[1],
                                   spearman=p["strat_spear"][t][j]))
        cs = [c for c in cells if c["set"] == s]
        if any(c["spearman"] >= 0.5 and c["raw_hi"] < 0 for c in cs):
            h1sets.append(s)
        taus[s] = float(kendalltau([c["spearman"] for c in cs], [c["raw_skill"] for c in cs]).statistic)
        dmed = np.median(b["strat_cost"][:, 0, :], 1) - np.median(b["strat_cost"][:, 2, :], 1)
        pt = float(np.median(p["strat_cost"][0]) - np.median(p["strat_cost"][2]))
        h2[s] = dict(median_judge_cost_low_minus_high=pt, ci=pci(dmed), p_up=float((dmed <= 0).mean()), p_dn=float((dmed >= 0).mean()))
    x, y = zip(*pooled)
    hu = holm([h2[s]["p_up"] for s in SETS]); hd = holm([h2[s]["p_dn"] for s in SETS])
    nup = sum(hu < 0.05); ndn = sum(hd < 0.05)
    hyp["H1"] = dict(note="descriptive synthesis of already-seen cells (AMENDMENT_01: not part of the verdict rule)", sets_with_dissociation=h1sets, n=len(h1sets),
                     kendall_tau_spearman_vs_raw_skill_ranking=taus, pooled_45cell_spearman_of_spearman_vs_raw_skill=rank_corr(np.array(x), np.array(y)))
    hyp["H2"] = dict(per_set=h2, n_point_low_gt_high=sum(v["median_judge_cost_low_minus_high"] > 0 for v in h2.values()), n_holm_sig_low_gt_high=int(nup), n_holm_sig_low_lt_high=int(ndn),
                     decision="supported" if nup >= 5 else ("refuted" if ndn >= 5 else "mixed"))
    write_csv(out / "part1_cells.csv", cells); write_csv(out / "part2_strata.csv", strata)
    print(f"part 1+2 done {time.time()-t0:.0f}s", flush=True)
    # part 3, resumable: draws appended to part3_draws.jsonl
    import gzip
    dfile = out / "part3_draws.jsonl.gz"; done = set(); rows = []  # gzip members appended per task (disk-light, resumable)
    if dfile.exists():
        try:
            with gzip.open(dfile, "rt") as fz:
                for l in fz:
                    if l.strip():
                        try:
                            r = json.loads(l)
                        except Exception:
                            continue
                        rows.append(r); done.add((r["set"], r["n_grid"], r["rep"]))
        except (EOFError, OSError):
            pass
    tasks = [(si, ni, r) for ni in (2, 0, 1, 3) for si in range(len(SETS)) for r in range(REPS_N[GRID[ni]]) if (SETS[si], GRID[ni], r) not in done]
    print(f"part 3: {len(tasks)} tasks to run, {len(done)} done", flush=True)
    with Pool(a.workers, initializer=_init, initargs=(a.labels86, a.smoke, a.splits, a.cal)) as pool, gzip.open(dfile, "at") as fh:
        for k, lst in enumerate(pool.imap_unordered(rep_task, tasks, chunksize=2)):
            for x in lst:
                fh.write(json.dumps(x) + "\n"); rows.append(x)
            if k % 500 == 0:
                fh.flush(); print(f"  {k}/{len(tasks)} {time.time()-t0:.0f}s", flush=True)
    summ = []
    for s in SETS:
        for n in GRID:
            rs = [r for r in rows if r["set"] == s and r["n_grid"] == n]
            if not rs:
                continue
            reps = sorted({r["rep"] for r in rs}); byrep = {k: [r for r in rs if r["rep"] == k] for k in reps}
            row = dict(set=s, n_grid=n, n_used_mean=float(np.mean([r["n_used"] for r in rs])), n_used_min=int(min(r["n_used"] for r in rs)), reps=len(reps), draws=len(rs),
                       fit_fail_share=float(sum(r["fit_fail"] for r in rs) / max(1, sum(r["fit_calls"] for r in rs))))
            for k in ("A", "AP", "K", "Acc", "C", "B", "B2"):
                for tgt in ("raw", "cal", "tvd"):
                    row[f"reg{tgt}_{k}"] = float(np.mean([r[f"reg{tgt}_{k}"] for r in rs]))
                row[f"tie_{k}"] = float(np.mean([r[f"tie_{k}"] for r in rs])); row[f"undef_{k}"] = float(np.mean([r[f"undef_{k}"] for r in rs]))
                row[f"share_oracle_cal_{k}"] = float(np.mean([r[f"pick_{k}"] == r["oracle_cal"] for r in rs]))
                row[f"share_oracle_raw_{k}"] = float(np.mean([r[f"pick_{k}"] == r["oracle_raw"] for r in rs]))
            for tgt, x1, x2 in DIFFS:
                dd = np.array([np.mean([r[f"reg{tgt}_{x1}"] - r[f"reg{tgt}_{x2}"] for r in byrep[k]]) for k in reps])
                key = f"{tgt}_{x1}_minus_{x2}"
                row[key] = float(np.mean([r[f"reg{tgt}_{x1}"] - r[f"reg{tgt}_{x2}"] for r in rs]))
                row[key + "_lo"], row[key + "_hi"] = pci(dd)
                row[key + "_p_up"] = float((dd <= 0).mean()); row[key + "_p_dn"] = float((dd >= 0).mean())
            row["oracle_cal_skill"] = float(np.mean([r["oracle_cal_skill"] for r in rs])); row["oracle_raw_skill"] = float(np.mean([r["oracle_raw_skill"] for r in rs]))
            summ.append(row)
    write_csv(out / "part3_selection.csv", summ)
    h4 = rule3(summ, 100, "raw", "A", "C"); h4["decision"] = decide(h4)
    h4["sens"] = {f"{t}_{x}_minus_C": rule3(summ, 100, t, x, "C") for t in ("raw", "tvd") for x in ("A", "AP", "K", "Acc") if not (t == "raw" and x == "A")}
    for v in h4["sens"].values(): v["decision"] = decide(v)
    h3 = rule3(summ, 100, "cal", "A", "B"); h3["decision"] = decide(h3)
    h3["sens"] = {k: rule3(summ, 100, "cal", *k.split("-")) for k in ("AP-B", "A-C", "AP-C", "A-B2", "K-B", "Acc-B")}
    for v in h3["sens"].values(): v["decision"] = decide(v)
    m5 = rule3(summ, 25, "cal", "AP", "B"); n5 = [s for s in SETS59 if m5["per_set"][s][2] < 0]
    h5 = dict(m5, exp59_sets_corr_better_ci=n5, decision="reproduced" if len(n5) >= 3 else "not reproduced")
    hyp.update(H3=h3, H4=h4, H5=h5)
    hyp["main_verdict"] = "CONFIRMED" if h4["decision"] == "proper better" else ("REFUTED" if h4["decision"] == "correlation better" else "INCONCLUSIVE")
    (out / "hypotheses.json").write_text(json.dumps(hyp, indent=2, default=float))
    print(f"part 3 done {time.time()-t0:.0f}s", flush=True)
    print(json.dumps({k: hyp[k].get("decision") for k in ("H2", "H3", "H4", "H5")} | {"main": hyp["main_verdict"]}))


if __name__ == "__main__":
    main()
