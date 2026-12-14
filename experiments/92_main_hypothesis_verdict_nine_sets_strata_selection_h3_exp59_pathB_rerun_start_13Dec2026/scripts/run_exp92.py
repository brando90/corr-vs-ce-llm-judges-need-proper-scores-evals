#!/usr/bin/env python3
"""Experiment 92 (protocol: ../PROTOCOL.md, committed before this script touched real labels).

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
SEED = 20261213
JUDGES = ["gpt-6-astra", "claude-opus-5-5", "kimi-k3", "glm-5.3", "deepseek-v4.1-flash"]
SETS86 = ["mhs_hate", "wiki_toxicity", "popquorn_offensiveness", "md_agreement"]
SETS59 = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990"]
SETS = SETS59 + SETS86
RULE = {s: ("brier" if s.startswith("chaosnli") else "nrps") for s in SETS}
GRID = [25, 50, 100, 200]
REPS, SPLITS, BOOT1 = 100, 10, 2000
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


def fit_cal(q, cnt, ridge=1e-3):
    """Experiment 86 calibrator: multinomial affine map on log q, ridge toward identity."""
    x = np.column_stack([np.log(q), np.ones(len(q))]); n, d = x.shape; k = q.shape[1]; tot = cnt.sum()
    def f(wf):
        W = wf.reshape(d, k); z = x @ W; z -= z.max(1, keepdims=True)
        lp = z - np.log(np.exp(z).sum(1, keepdims=True)); p = np.exp(lp)
        ll = -(cnt * lp).sum() / tot; g = x.T @ (p * cnt.sum(1, keepdims=True) - cnt) / tot
        pen = W.copy(); pen[-1] = 0; pen[:k, :] -= np.eye(k)
        return ll + 0.5 * ridge * (pen ** 2).sum(), (g + ridge * pen).ravel()
    w0 = np.zeros((d, k)); w0[:k, :] = np.eye(k)
    return minimize(f, w0.ravel(), jac=True, method="L-BFGS-B", options={"maxiter": 500}).x.reshape(d, k)


def apply_cal(W, q):
    z = np.column_stack([np.log(q), np.ones(len(q))]) @ W; z -= z.max(1, keepdims=True); e = np.exp(z); return floor(e / e.sum(1, keepdims=True))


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


def _init(labels86, smoke):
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
            wt = w * (terc == t); sbt = wt @ sb
            sr_t.append(1 - (wt @ sr) / sbt); sc_t.append((wt @ sr - wt @ sc) / sbt)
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


# ---------------------------------------------------------------- part 3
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
        perm = uniq[rng.permutation(len(uniq))]; poolg = perm[: len(perm) // 2]; testg = perm[len(perm) // 2:]
        idxP = np.concatenate([np.repeat(gi[g], mult[g]) for g in poolg]); idxT = np.concatenate([np.repeat(gi[g], mult[g]) for g in testg])
        n = min(GRID[ni], len(idxP))
        L = rng.choice(len(idxP), size=n, replace=False); Li = idxP[L]
        y = np.array([rng.choice(K, p=H[i]) for i in Li]); oh = np.eye(K)[y]
        Lg = grp[Li]; ulg = np.unique(Lg); fg = dict(zip(ulg[rng.permutation(len(ulg))], np.arange(len(ulg)) % 3)); folds = np.array([fg[g] for g in Lg])
        HT = H[idxT]
        base = floor(C[idxP].sum(0) / C[idxP].sum()); bt = item_risk(np.tile(base, (len(idxT), 1)), HT, rule).mean()
        sA, sAP, rawL, cvB, cvB2, rawT, calT = (np.zeros(nj) for _ in range(7))
        for j in range(nj):
            qL = P[Li, j]
            sA[j] = rank_corr(qL @ v, y.astype(float)); sAP[j] = rank_corr(qL @ v, y.astype(float), True)
            rawL[j] = item_risk(qL, oh, rule).mean()
            rawT[j] = item_risk(P[idxT, j], HT, rule).mean()
            calT[j] = item_risk(apply_cal(fit_cal(qL, oh), P[idxT, j]), HT, rule).mean()
            s1 = np.zeros(n); s2 = np.zeros(n)
            for f in range(3):
                te = folds == f
                if te.sum() == 0 or (~te).sum() == 0:
                    continue
                s1[te] = item_risk(apply_cal(fit_cal(qL[~te], oh[~te]), qL[te]), oh[te], rule)
                s2[te] = item_risk(temp_apply(fit_temp(qL[~te], oh[~te]), qL[te]), oh[te], rule)
            cvB[j] = s1.mean(); cvB2[j] = s2.mean()
        pk = dict(A=int(np.argmax(sA)), AP=int(np.argmax(sAP)), C=int(np.argmin(rawL)), B=int(np.argmin(cvB)), B2=int(np.argmin(cvB2)))
        oc, orw = int(np.argmin(calT)), int(np.argmin(rawT))
        rec = dict(set=s, n_grid=GRID[ni], n_used=int(n), rep=rep, split=sp, oracle_cal=oc, oracle_raw=orw, oracle_cal_skill=float(1 - calT[oc] / bt), oracle_raw_skill=float(1 - rawT[orw] / bt))
        for k, j in pk.items():
            rec[f"pick_{k}"] = j
            rec[f"regcal_{k}"] = float((calT[j] - calT[oc]) / bt)
            rec[f"regraw_{k}"] = float((rawT[j] - rawT[orw]) / bt)
        out.append(rec)
    return out


# ---------------------------------------------------------------- main
def pci(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))] if len(x) else [float("nan")] * 2


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


def main():
    global REPS, SPLITS, BOOT1
    ap = argparse.ArgumentParser(); ap.add_argument("--labels86", required=True); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--part", default="123")
    a = ap.parse_args()
    if a.smoke:
        REPS, SPLITS, BOOT1 = 3, 2, 20
    out = EXP / ("results_smoke" if a.smoke else "results"); out.mkdir(exist_ok=True)
    _init(a.labels86, a.smoke); t0 = time.time()
    hyp = dict(meta=G["meta"], reps=REPS, splits=SPLITS, boot_part1=BOOT1)
    if "1" in a.part:
        with Pool(a.workers, initializer=_init, initargs=(a.labels86, a.smoke)) as pool:
            res = pool.starmap(part12, list(enumerate(SETS)))
        cells, strata, h1sets, taus, pooled = [], [], [], {}, []
        h2 = {}
        for r in res:
            s, p, b = r["set"], r["point"], r["boot"]
            for j, jn in enumerate(JUDGES):
                c = dict(set=s, judge=jn, n_items=r["n_items"], raw_skill=p["raw"][j], raw_lo=pci(b["raw"][:, j])[0], raw_hi=pci(b["raw"][:, j])[1],
                         cal_skill=p["cal"][j], cal_lo=pci(b["cal"][:, j])[0], cal_hi=pci(b["cal"][:, j])[1],
                         spearman=p["spear"][j], spear_lo=pci(b["spear"][:, j])[0], spear_hi=pci(b["spear"][:, j])[1], pearson=p["pear"][j])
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
            h2[s] = dict(median_judge_cost_low_minus_high=pt, ci=pci(dmed))
        x, y = zip(*pooled)
        npos = sum(v["median_judge_cost_low_minus_high"] > 0 for v in h2.values()); nneg = sum(v["median_judge_cost_low_minus_high"] < 0 for v in h2.values())
        hyp["H1"] = dict(sets_with_dissociation=h1sets, n=len(h1sets), decision="supported" if len(h1sets) >= 2 else "not supported",
                         kendall_tau_spearman_vs_raw_skill_ranking=taus, pooled_45cell_spearman_of_spearman_vs_raw_skill=rank_corr(np.array(x), np.array(y)))
        hyp["H2"] = dict(per_set=h2, n_low_gt_high=npos, n_sig_low_gt_high=sum(v["ci"][0] > 0 for v in h2.values()), n_low_lt_high=nneg,
                         decision="supported" if npos >= 6 else ("refuted" if nneg >= 6 else "mixed"))
        write_csv(out / "part1_cells.csv", cells); write_csv(out / "part2_strata.csv", strata)
        print(f"part 1+2 done {time.time()-t0:.0f}s", flush=True)
    if "3" in a.part:
        tasks = [(si, ni, r) for si in range(len(SETS)) for ni in range(len(GRID)) for r in range(REPS)]
        with Pool(a.workers, initializer=_init, initargs=(a.labels86, a.smoke)) as pool:
            rows = [x for lst in pool.imap(rep_task, tasks, chunksize=4) for x in lst]
        write_csv(out / "part3_draws.csv", rows)
        summ = []; dec = {}
        for s in SETS:
            for n in GRID:
                rs = [r for r in rows if r["set"] == s and r["n_grid"] == n]
                reps = sorted({r["rep"] for r in rs})
                def repmean(f):
                    return np.array([np.mean([f(r) for r in rs if r["rep"] == k]) for k in reps])
                row = dict(set=s, n_grid=n, n_used=rs[0]["n_used"], draws=len(rs))
                for tgt in ("raw", "cal"):
                    for k in ("A", "AP", "C", "B", "B2"):
                        row[f"reg{tgt}_{k}"] = float(np.mean([r[f"reg{tgt}_{k}"] for r in rs]))
                    for k in ("C", "B", "B2"):
                        dd = repmean(lambda r, k=k, tgt=tgt: r[f"reg{tgt}_A"] - r[f"reg{tgt}_{k}"])
                        row[f"{tgt}_A_minus_{k}"] = float(np.mean([r[f"reg{tgt}_A"] - r[f"reg{tgt}_{k}"] for r in rs]))
                        row[f"{tgt}_A_minus_{k}_lo"], row[f"{tgt}_A_minus_{k}_hi"] = pci(dd)
                    dd = repmean(lambda r, tgt=tgt: r[f"reg{tgt}_AP"] - r[f"reg{tgt}_C"])
                    row[f"{tgt}_AP_minus_C"] = float(np.mean([r[f"reg{tgt}_AP"] - r[f"reg{tgt}_C"] for r in rs])); row[f"{tgt}_AP_minus_C_lo"], row[f"{tgt}_AP_minus_C_hi"] = pci(dd)
                for k in ("A", "C", "B", "B2"):
                    row[f"share_oracle_cal_{k}"] = float(np.mean([r[f"pick_{k}"] == r["oracle_cal"] for r in rs]))
                    row[f"share_oracle_raw_{k}"] = float(np.mean([r[f"pick_{k}"] == r["oracle_raw"] for r in rs]))
                row["oracle_cal_skill"] = float(np.mean([r["oracle_cal_skill"] for r in rs])); row["oracle_raw_skill"] = float(np.mean([r["oracle_raw_skill"] for r in rs]))
                summ.append(row)
        write_csv(out / "part3_selection.csv", summ)
        def at(n, key):
            return {r["set"]: (r[key], r[key + "_lo"], r[key + "_hi"]) for r in summ if r["n_grid"] == n}
        def rule3(m):
            up = [s for s, v in m.items() if v[1] > 0]; dn = [s for s, v in m.items() if v[2] < 0]; eq = [s for s, v in m.items() if v[1] >= -EQ and v[2] <= EQ]
            return dict(per_set=m, proper_better=up, corr_better=dn, equivalent_within_1pt=eq)
        h4 = rule3(at(100, "raw_A_minus_C")); h4["decision"] = "confirmed" if len(h4["proper_better"]) >= 5 else ("refuted" if len(h4["corr_better"]) >= 5 else "inconclusive")
        h3 = rule3(at(100, "cal_A_minus_C")); h3["decision"] = "proper better" if len(h3["proper_better"]) >= 5 else ("correlation better" if len(h3["corr_better"]) >= 5 else "correlation catches up (no consistent difference)")
        h3["sens_A_minus_B"] = rule3(at(100, "cal_A_minus_B")); h3["sens_A_minus_B2"] = rule3(at(100, "cal_A_minus_B2")); h3["sens_Pearson_minus_C"] = rule3(at(100, "cal_AP_minus_C"))
        h4["sens_Pearson_minus_C"] = rule3(at(100, "raw_AP_minus_C"))
        m5 = at(25, "cal_A_minus_B"); n5 = [s for s in SETS59 if m5[s][2] < 0]
        h5 = dict(per_set=m5, exp59_sets_A_better_than_B=n5, decision="reproduced" if len(n5) >= 3 else "not reproduced")
        hyp.update(H3=h3, H4=h4, H5=h5)
        print(f"part 3 done {time.time()-t0:.0f}s", flush=True)
    if "H1" in hyp and "H4" in hyp:
        if hyp["H4"]["decision"] == "refuted" or hyp["H1"]["decision"] != "supported":
            v = "REFUTED"
        elif hyp["H4"]["decision"] == "confirmed":
            v = "CONFIRMED"
        else:
            v = "INCONCLUSIVE"
        hyp["main_verdict"] = v
    prev = out / "hypotheses.json"
    if prev.exists() and a.part != "123":
        old = json.loads(prev.read_text()); old.update(hyp); hyp = old
    prev.write_text(json.dumps(hyp, indent=2, default=float))
    print(json.dumps({k: hyp.get(k, {}).get("decision") if isinstance(hyp.get(k), dict) else hyp.get(k) for k in ("H1", "H2", "H3", "H4", "H5", "main_verdict")}))


if __name__ == "__main__":
    main()
