#!/usr/bin/env python3
"""Experiment 94 analysis (protocol: ../PROTOCOL.md, commit 1c686f3, written before any forecast was scored).

The replicate and Part 1/2 functions are copied verbatim from Exp 92 scripts/run_exp92.py (rep_task, part12, calibrator, selectors);
only the data loader, constants, sidedness (two-sided Holm) and the decision rule differ, as the protocol states.
Run: python run_exp94.py --items ITEMS.jsonl --forecasts DIR [--workers 32] [--smoke]
--smoke shuffles human counts across items so no real result is visible.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import rankdata, kendalltau

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
SEED = 20261294
JUDGES = ["meta-llama/Llama-3.1-8B-Instruct", "google/gemma-3-12b-it", "Qwen/Qwen2.5-7B-Instruct", "Qwen/Qwen2.5-1.5B-Instruct",
          "microsoft/Phi-3.5-mini-instruct", "mistralai/Mistral-7B-Instruct-v0.3",
          "google/gemma-3-27b-it"]  # AMENDMENT_02: one larger judge added before scoring
SETS = ["humicroedit", "sbic_offensive", "dynasent_r1", "dynasent_r2"]
FAMILY = {"humicroedit": "Humicroedit", "sbic_offensive": "SBIC", "dynasent_r1": "DynaSent", "dynasent_r2": "DynaSent"}
RULE = {s: "nrps" for s in SETS}
GRID = [25, 100]
SPLITS, BOOT1 = 50, 2000  # AMENDMENT_02: 50 splits per replicate
REPS_N = {25: 1000, 100: 1000}
FAIL = [0, 0]
EQ = 0.01
G = {}

def floor(p):
    p = np.asarray(p, float); k = p.shape[-1]; return (1 - k * 1e-6) * p + 1e-6


def item_risk(q, h, rule):
    """Per-item expected score of one random rating with distribution h (linear in h, so unbiased for single ratings)."""
    if rule == "brier":
        return (q * q).sum(-1) - 2 * (q * h).sum(-1) + 1.0
    F, Gc = np.cumsum(q, -1)[..., :-1], np.cumsum(h, -1)[..., :-1]
    return (F * F - 2 * F * Gc + Gc).mean(-1)


CAL = dict(clip=1e-3, ridge=1e-1, maxiter=2000)  # AMENDMENT_02: Exp 93 calibrator F3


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
    res = minimize(f, w0.ravel(), jac=True, method="L-BFGS-B", options={"maxiter": CAL["maxiter"]})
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


def rank_corr(x, y, pearson=False):
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    if not pearson:
        x, y = rankdata(x), rankdata(y)
    return float(np.corrcoef(x, y)[0, 1])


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



def load(items, fdir, smoke):
    its = [json.loads(l) for l in open(items) if l.strip()]
    fc = {}
    for j in JUDGES:
        f = Path(fdir) / (j.replace("/", "__") + ".jsonl")
        fc[j] = {r["id"]: r for r in (json.loads(l) for l in open(f) if l.strip())}
    data, gate = {}, {}
    for s in SETS:
        ids = [it for it in its if it["set"] == s]
        C = np.array([it["counts"] for it in ids], float)
        Ps = []
        for j in JUDGES:
            p = np.array([fc[j][it["id"]]["p_raw"] for it in ids], float)
            if s.startswith("dynasent"):  # PROTOCOL: neutral + mixed collapsed to the midpoint
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            assert p.shape == (len(ids), C.shape[1]) and np.all(np.isfinite(p)), (s, j, p.shape, C.shape)  # AMENDMENT_02
            Ps.append(floor(p)); gate[f"{s}|{j}"] = float(np.median([fc[j][it["id"]]["cand_mass"] for it in ids]))
        data[s] = dict(P=np.stack(Ps, 1), C=C, groups=np.arange(len(ids)), K=C.shape[1])
    if smoke:
        rng = np.random.default_rng(1)
        for s in SETS:
            data[s]["C"] = data[s]["C"][rng.permutation(len(data[s]["C"]))]
    sha = hashlib.sha256()
    for j in JUDGES:
        sha.update((Path(fdir) / (j.replace("/", "__") + ".jsonl")).read_bytes())
    meta = dict(items_sha256=hashlib.sha256(Path(items).read_bytes()).hexdigest(), forecasts_sha256=sha.hexdigest(), smoke=smoke,
                elicitation_gate_median_mass=gate, gate_failures=[k for k, v in gate.items() if v < 0.5])
    return data, meta


def _init(items, fdir, smoke, splits=None):
    global SPLITS
    if splits:
        SPLITS = splits
    G["data"], G["meta"] = load(items, fdir, smoke)


DIFFS = [("raw", "A", "C"), ("raw", "AP", "C"), ("raw", "K", "C"), ("raw", "Acc", "C"), ("tvd", "A", "C"), ("tvd", "AP", "C"), ("tvd", "K", "C"), ("tvd", "Acc", "C"),
         ("cal", "A", "B"), ("cal", "AP", "B"), ("cal", "A", "C"), ("cal", "AP", "C"), ("cal", "A", "B2")]


def rule94(summ, n, tgt, a, b, primary=True):
    """PROTOCOL decision rule: two-sided p, Holm across the 4 sets; units are skill points (x100)."""
    rows = {r["set"]: r for r in summ if r["n_grid"] == n}
    key = f"{tgt}_{a}_minus_{b}"
    m = {s: (100 * rows[s][key], 100 * rows[s][key + "_lo"], 100 * rows[s][key + "_hi"]) for s in SETS}
    p2 = [min(1.0, 2 * min(rows[s][key + "_p_up"], rows[s][key + "_p_dn"])) for s in SETS]
    ph = holm(p2)
    up = [s for i, s in enumerate(SETS) if ph[i] < 0.05 and m[s][0] > 0]
    dn = [s for i, s in enumerate(SETS) if ph[i] < 0.05 and m[s][0] < 0]
    small = [s for s in SETS if m[s][2] < 1.0]
    eq = [s for s in SETS if m[s][1] >= -1.0 and m[s][2] <= 1.0]
    fams = sorted(set(FAMILY.values()))
    if not primary:
        dec = "descriptive (secondary)"  # AMENDMENT_02: the +1-point REFUTED gate applies only to the primary raw-nRPS cells
    elif len(up) >= 3 and sorted({FAMILY[s] for s in up}) == fams and not dn:  # AMENDMENT_02: all 3 families
        dec = "CONFIRMED"
    elif dn or len(small) >= 3:
        dec = "REFUTED"
    else:
        dec = "INCONCLUSIVE"
    return dict(key=key, n=n, per_set_points=m, p_two_sided=dict(zip(SETS, p2)), p_holm=dict(zip(SETS, [float(x) for x in ph])),
                holm_sig_proper_better=up, holm_sig_corr_better=dn, ci_upper_below_1pt=small, equivalent_within_1pt=eq,
                families_proper_better=sorted({FAMILY[s] for s in up}), decision=dec)


def main():
    global SPLITS, BOOT1
    ap = argparse.ArgumentParser(); ap.add_argument("--items", required=True); ap.add_argument("--forecasts", required=True)
    ap.add_argument("--workers", type=int, default=16); ap.add_argument("--smoke", action="store_true"); ap.add_argument("--outdir", default="results")
    a = ap.parse_args()
    if a.smoke:
        for k in REPS_N: REPS_N[k] = 4
        BOOT1 = 20
    out = EXP / ("results_smoke" if a.smoke else a.outdir); out.mkdir(exist_ok=True)
    _init(a.items, a.forecasts, a.smoke); t0 = time.time()
    if G["meta"]["gate_failures"]:
        print("ELICITATION GATE FAILURES (replace with OLMo per PROTOCOL):", G["meta"]["gate_failures"]); sys.exit(2)
    hyp = dict(meta=G["meta"], reps_per_budget=REPS_N, splits=SPLITS, boot_part1=BOOT1, protocol="PROTOCOL.md (commit 1c686f3)")
    with Pool(a.workers, initializer=_init, initargs=(a.items, a.forecasts, a.smoke, SPLITS)) as pool:
        res = pool.starmap(part12, list(enumerate(SETS)))
    cells, strata, taus, h2 = [], [], {}, {}
    for r in res:
        s, p, b = r["set"], r["point"], r["boot"]
        for j, jn in enumerate(JUDGES):
            c = dict(set=s, judge=jn, n_items=r["n_items"], raw_skill=p["raw"][j], raw_lo=pci(b["raw"][:, j])[0], raw_hi=pci(b["raw"][:, j])[1],
                     cal_skill=p["cal"][j], cal_lo=pci(b["cal"][:, j])[0], cal_hi=pci(b["cal"][:, j])[1],
                     spearman=p["spear"][j], spear_lo=pci(b["spear"][:, j])[0], spear_hi=pci(b["spear"][:, j])[1],
                     pearson=p["pear"][j], pear_lo=pci(b["pear"][:, j])[0], pear_hi=pci(b["pear"][:, j])[1])
            cells.append(c)
            for t in range(3):
                strata.append(dict(set=s, judge=jn, tercile=["low", "mid", "high"][t], raw_skill=p["strat_raw"][t][j], cal_cost=p["strat_cost"][t][j],
                                   cal_cost_lo=pci(b["strat_cost"][:, t, j])[0], cal_cost_hi=pci(b["strat_cost"][:, t, j])[1]))
        cs = [c for c in cells if c["set"] == s]
        taus[s] = float(kendalltau([c["spearman"] for c in cs], [c["raw_skill"] for c in cs]).statistic)
        dmed = np.median(b["strat_cost"][:, 0, :], 1) - np.median(b["strat_cost"][:, 2, :], 1)
        h2[s] = dict(median_judge_cost_low_minus_high=float(np.median(p["strat_cost"][0]) - np.median(p["strat_cost"][2])), ci=pci(dmed))
    hyp["H1_descriptive"] = dict(kendall_tau_spearman_vs_raw_skill=taus,
                                 cells_spearman_ge_0p5_raw_skill_ci_below_0=[(c["set"], c["judge"]) for c in cells if c["spearman"] >= 0.5 and c["raw_hi"] < 0])
    hyp["H2_exploratory"] = h2
    write_csv(out / "part1_cells.csv", cells); write_csv(out / "part2_strata.csv", strata)
    print(f"part 1+2 done {time.time()-t0:.0f}s", flush=True)
    dfile = out / "part3_draws.jsonl.gz"; done = set(); rows = []
    if dfile.exists():
        try:
            with gzip.open(dfile, "rt") as fz:
                for l in fz:
                    try:
                        r = json.loads(l); rows.append(r); done.add((r["set"], r["n_grid"], r["rep"]))
                    except Exception:
                        continue
        except (EOFError, OSError):
            pass
    cnt = {}
    for r in rows:
        cnt[(r["set"], r["n_grid"], r["rep"])] = cnt.get((r["set"], r["n_grid"], r["rep"]), 0) + 1
    done = {k for k, v in cnt.items() if v == SPLITS}  # AMENDMENT_02: a replicate counts only with all its splits
    rows = [r for r in rows if (r["set"], r["n_grid"], r["rep"]) in done]
    tasks = [(si, ni, r) for ni in (1, 0) for si in range(len(SETS)) for r in range(REPS_N[GRID[ni]]) if (SETS[si], GRID[ni], r) not in done]
    print(f"part 3: {len(tasks)} tasks, {len(done)} done", flush=True)
    with Pool(a.workers, initializer=_init, initargs=(a.items, a.forecasts, a.smoke, SPLITS)) as pool, gzip.open(dfile, "at") as fh:
        for k, lst in enumerate(pool.imap_unordered(rep_task, tasks, chunksize=2)):
            for x in lst:
                fh.write(json.dumps(x) + "\n"); rows.append(x)
            if k % 200 == 0:
                fh.flush(); print(f"  {k}/{len(tasks)} {time.time()-t0:.0f}s", flush=True)
    summ = []
    for s in SETS:
        for n in GRID:
            rs = [r for r in rows if r["set"] == s and r["n_grid"] == n]
            if not rs:
                continue
            reps = sorted({r["rep"] for r in rs}); byrep = {k: [r for r in rs if r["rep"] == k] for k in reps}
            row = dict(set=s, n_grid=n, n_used_min=int(min(r["n_used"] for r in rs)), reps=len(reps), draws=len(rs),
                       fit_fail_share=float(sum(r["fit_fail"] for r in rs) / max(1, sum(r["fit_calls"] for r in rs))))
            for k in ("A", "AP", "K", "Acc", "C", "B", "B2"):
                for tgt in ("raw", "cal", "tvd"):
                    row[f"reg{tgt}_{k}"] = float(np.mean([r[f"reg{tgt}_{k}"] for r in rs]))
                row[f"tie_{k}"] = float(np.mean([r[f"tie_{k}"] for r in rs])); row[f"undef_{k}"] = float(np.mean([r[f"undef_{k}"] for r in rs]))
                row[f"share_oracle_raw_{k}"] = float(np.mean([r[f"pick_{k}"] == r["oracle_raw"] for r in rs]))
            for tgt, x1, x2 in DIFFS:
                dd = np.array([np.mean([r[f"reg{tgt}_{x1}"] - r[f"reg{tgt}_{x2}"] for r in byrep[k]]) for k in reps])
                key = f"{tgt}_{x1}_minus_{x2}"
                row[key] = float(np.mean(dd)); row[key + "_lo"], row[key + "_hi"] = pci(dd)
                row[key + "_p_up"] = float(((dd <= 0).sum() + 1) / (len(dd) + 1)); row[key + "_p_dn"] = float(((dd >= 0).sum() + 1) / (len(dd) + 1))  # AMENDMENT_02 floor
                row[key + "_point_mean_over_all_draws"] = float(np.mean([r[f"reg{tgt}_{x1}"] - r[f"reg{tgt}_{x2}"] for r in rs]))
            row["oracle_raw_skill"] = float(np.mean([r["oracle_raw_skill"] for r in rs]))
            summ.append(row)
    write_csv(out / "part3_selection.csv", summ)
    vs_s = rule94(summ, 100, "raw", "A", "C"); vs_p = rule94(summ, 100, "raw", "AP", "C")
    ds, dp = vs_s["decision"], vs_p["decision"]  # AMENDMENT_02: symmetric overall verdict
    if ds == "CONFIRMED" and dp == "CONFIRMED":
        verdict = "CONFIRMED"
    elif ds == "REFUTED" and dp == "REFUTED":
        verdict = "REFUTED"
    elif "CONFIRMED" in (ds, dp) and "REFUTED" in (ds, dp):
        verdict = f"SPLIT (vs Spearman {ds}, vs Pearson {dp})"
    elif ds == "CONFIRMED":
        verdict = "CONFIRMED AGAINST SPEARMAN ONLY"
    elif dp == "CONFIRMED":
        verdict = "CONFIRMED AGAINST PEARSON ONLY"
    else:
        verdict = f"INCONCLUSIVE (vs Spearman {ds}, vs Pearson {dp})"
    sec = {f"n{n}_{t}_{x}_minus_{y}": rule94(summ, n, t, x, y, primary=(t == "raw")) for n in GRID for (t, x, y) in DIFFS if not (n == 100 and t == "raw" and x in ("A", "AP"))}
    pooled = {}
    for x in ("A", "AP"):
        key = f"raw_{x}_minus_C"; per = {s: [] for s in SETS}
        for r in rows:
            if r["n_grid"] == 100:
                per[r["set"]].append((r["rep"], r[f"regraw_{x}"] - r["regraw_C"]))
        reps = sorted({k for s in SETS for k, _ in per[s]})
        mean_by = {s: {} for s in SETS}
        for s in SETS:
            acc = {}
            for k, v in per[s]:
                acc.setdefault(k, []).append(v)
            mean_by[s] = {k: np.mean(v) for k, v in acc.items()}
        common = [k for k in reps if all(k in mean_by[s] for s in SETS)]
        mm = np.array([np.mean([mean_by[s][k] for s in SETS]) for k in common])
        wf = np.array([1 / 3 if FAMILY[s] != "DynaSent" else 1 / 6 for s in SETS])  # AMENDMENT_02: per-family weights
        mf = np.array([np.sum(wf * np.array([mean_by[s][k] for s in SETS])) for k in common])
        pooled[key] = dict(mean_points_equal_sets=100 * float(mm.mean()), ci_points_equal_sets=[100 * v for v in pci(mm)],
                           mean_points_family_weighted=100 * float(mf.mean()), ci_points_family_weighted=[100 * v for v in pci(mf)])
    hyp.update(H4_primary=dict(vs_spearman=vs_s, vs_pearson=vs_p, verdict=verdict), secondary=sec, pooled_mean_over_sets=pooled)
    (out / "hypotheses.json").write_text(json.dumps(hyp, indent=2, default=float))
    print(f"done {time.time()-t0:.0f}s", flush=True)
    print(json.dumps(dict(verdict=verdict, vs_spearman=vs_s["decision"], vs_pearson=vs_p["decision"])))


if __name__ == "__main__":
    main()
