#!/usr/bin/env python3
"""Experiment 86 analysis (frozen in PROTOCOL.md): per set x judge raw and cross-fitted-calibrated nRPS skill over the
cross-fitted marginal base rate, item-bootstrap 95% CIs (4,000 draws), Pearson/Spearman/top-1/kappa, invalid rate, level bias.
Scoring, base, calibrator, folds and bootstrap follow Experiment 46 (scripts/judge_skill_ci.py, analyze_rank_reversal.py).
Usage: python analyze.py LABELS_JSON FORECAST_DIR OUT_DIR  (writes OUT_DIR/results.json: primary + sensitivities, Amendment 01)"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.stats import rankdata

SETS = ["mhs_hate", "wiki_toxicity", "popquorn_offensiveness", "md_agreement"]
JUDGES = ["gpt-6-astra", "claude-opus-5-5", "kimi-k3", "glm-5.3", "deepseek-v4.1-flash"]
# indices of the "harmful" categories for the level-bias read-out (H4)
HARM = {"mhs_hate": [2], "wiki_toxicity": [0, 1], "popquorn_offensiveness": [2, 3, 4], "md_agreement": [1]}
SEED, BOOT = 20261202, 4000


def floor(p):
    p = np.asarray(p, float); k = p.shape[-1]; return (1 - k * 1e-6) * p + 1e-6


def nrps(q, h):
    F, G = np.cumsum(q, -1)[:, :-1], np.cumsum(h, -1)[:, :-1]
    return (F * F - 2 * F * G + G).mean(-1)  # expected per-rating nRPS over the item's own ratings (unbiased risk)


def mode_w(r):
    t = r >= r.max(1, keepdims=True) - 1e-12; return t / t.sum(1, keepdims=True)


def corr_stats(q, h):
    k = q.shape[1]; v = np.arange(k, dtype=float); x, y = q @ v, h @ v
    pear = np.corrcoef(x, y)[0, 1] if x.std() > 0 and y.std() > 0 else np.nan
    spear = np.corrcoef(rankdata(x), rankdata(y))[0, 1] if x.std() > 0 and y.std() > 0 else np.nan
    top1 = float((mode_w(q) * mode_w(h)).sum(1).mean())
    a, b = q.argmax(1), h.argmax(1); po = (a == b).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in range(k)); kappa = (po - pe) / (1 - pe) if 1 - pe > 1e-12 else np.nan
    return {"pearson": float(pear), "spearman": float(spear), "top1": top1, "kappa": float(kappa)}


def fit_cal(q, cnt, ridge=1e-3):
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


VALID = ("valid", "valid_fallback_parse")
FLAG = 0.05  # Amendment 01: invalid-rate flag (was 10%)


def load_fc(d):
    fc = {}
    for j in JUDGES:
        f = Path(d) / f"{j}.jsonl"
        if f.exists():
            rows = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
            ids = [r["id"] for r in rows]
            assert len(ids) == len(set(ids)), f"duplicate ids in {f}"
            fc[j] = {r["id"]: r for r in rows}
    return fc


def cell(s, si, j, ids, Q, C, fold_of, equal_items=False):
    H = C / C.sum(1, keepdims=True); fold = np.array([fold_of[i] for i in ids])
    base = np.zeros_like(H); Qc = np.zeros_like(Q)
    for f in range(5):
        tr, te = fold != f, fold == f
        m = H[tr].mean(0) if equal_items else C[tr].sum(0) / C[tr].sum()
        base[te] = floor(m); Qc[te] = apply_cal(fit_cal(Q[tr], H[tr] if equal_items else C[tr]), Q[te])
    sb = nrps(base, H)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 86, 99, si]))
    W = np.stack([np.bincount(rng.integers(0, len(ids), len(ids)), minlength=len(ids)) for _ in range(BOOT)]).astype(float)
    bb = W @ sb
    r = {"set": s, "judge": j, "n_items": len(ids), "mean_raters_per_item": float(C.sum(1).mean()), "S_base": float(sb.mean())}
    for tag, q in (("raw", Q), ("calibrated", Qc)):
        sj = nrps(q, H); ss = 1 - (W @ sj) / bb
        r[f"skill_{tag}"] = float(1 - sj.mean() / sb.mean()); r[f"skill_{tag}_ci"] = [float(np.percentile(ss, 2.5)), float(np.percentile(ss, 97.5))]
        if tag == "raw": r["p_one_sided_skill_ge_0"] = float((ss >= 0).mean())  # Amendment 01 (E3): share of draws with skill >= 0
    r.update(corr_stats(Q, H))
    r["top1_marginal_mode"] = float((mode_w(base) * mode_w(H)).sum(1).mean())  # Amendment 01 (E1): descriptive comparator
    hm = HARM[s]
    r["judge_harm_mass"] = float(Q[:, hm].sum(1).mean()); r["human_harm_item_mean"] = float(H[:, hm].sum(1).mean()); r["human_harm_pooled"] = float(C[:, hm].sum() / C.sum())
    r["below_base"] = bool(r["skill_raw_ci"][1] < 0); r["cal_above_base"] = bool(r["skill_calibrated_ci"][0] > 0)
    return r


def holm(p):
    p = np.asarray(p, float); m = len(p); order = np.argsort(p); adj = np.empty(m); run = 0
    for k, j in enumerate(order):
        run = max(run, min(1, (m - k) * p[j])); adj[j] = run
    return adj


def nanmed(x):
    x = [v for v in x if v is not None and np.isfinite(v)]; return float(np.median(x)) if x else None


def verdicts(rows, flagged=()):
    v = {}
    for s in SETS:
        rs = [r for r in rows if r["set"] == s and (r["set"], r["judge"]) not in flagged]
        nb = sum(r["below_base"] for r in rs); below = [r for r in rs if r["below_base"]]
        if len(rs) < 3: h1 = "indeterminate"
        else: h1 = "replicates" if nb >= 3 else ("partial" if nb >= 1 else "does_not_replicate")
        mp = nanmed([r["pearson"] for r in below])
        v[s] = {"n_judges": len(rs), "n_below_base_raw": nb, "below_judges": [r["judge"] for r in below], "H1": h1,
                "H2_median_pearson_below_judges": mp, "H2": (mp > 0.3) if mp is not None else None,
                "n_calibrated_above_base": sum(r["cal_above_base"] for r in rs), "H3": sum(r["cal_above_base"] for r in rs) >= 4,
                "H4_n_judges_under_harm_item_mean": sum(r["judge_harm_mass"] < r["human_harm_item_mean"] for r in rs),
                "n_holm_sig_below": sum(r.get("holm_p", 1) < 0.05 for r in rs)}
    nrep = sum(x["H1"] == "replicates" for x in v.values())
    v["overall"] = {"sets_replicating": nrep, "verdict": "broad replication" if nrep >= 3 else ("mixed" if nrep >= 1 else "no replication")}
    return v


def run(lab, fc, mode):
    rows = []
    for si, s in enumerate(SETS):
        all_ids = sorted(i for i in lab if i.startswith(s + "/"))
        perm = np.random.default_rng(np.random.SeedSequence([SEED, 86, 100 + si])).permutation(len(all_ids))
        fold_of = {all_ids[j]: pos % 5 for pos, j in enumerate(perm)}
        common = [i for i in all_ids if all(i in fc.get(j, {}) and fc[j][i]["status"] in VALID for j in JUDGES)]
        for j in JUDGES:
            if j not in fc: continue
            if mode == "common_valid": ids = common
            elif mode == "exclude_invalid": ids = [i for i in all_ids if i in fc[j] and fc[j][i]["status"] in VALID]
            else: ids = [i for i in all_ids if i in fc[j]]
            if len(ids) < 10:
                rows.append({"set": s, "judge": j, "n_items": len(ids), "skipped": True}); continue
            C = np.array([lab[i]["counts"] for i in ids], float); Q = floor(np.array([fc[j][i]["p"] for i in ids], float))
            r = cell(s, si, j, ids, Q, C, fold_of, equal_items=(mode == "equal_items"))
            r["invalid_rate"] = float(np.mean([fc[j][i]["status"] not in VALID for i in ids]))
            r["status_counts"] = {st: sum(fc[j][i]["status"] == st for i in ids) for st in sorted({fc[j][i]["status"] for i in ids})}
            r["complete"] = len(ids) == len(all_ids)
            rows.append(r)
    good = [r for r in rows if not r.get("skipped")]
    for r, hp in zip(good, holm([r["p_one_sided_skill_ge_0"] for r in good])): r["holm_p"] = float(hp)
    return rows


def main(labels, fdir, out):
    lab = json.loads(Path(labels).read_text()); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    fc = load_fc(fdir)
    complete = all(j in fc and all(i in fc[j] for i in lab) for j in JUDGES)
    allres = {"complete": complete}
    modes = ["primary", "exclude_invalid", "common_valid", "equal_items"]
    rq = Path(fdir).parent / "forecasts_requery"
    if rq.exists():  # E2 secondary: truncated items replaced by their max_tokens 8,192 re-query
        fcr = load_fc(rq); fc2 = {j: dict(v) for j, v in fc.items()}
        for j, d in fcr.items():
            for i, r in d.items(): fc2[j][i] = r
        modes.append("requery_substituted")
    for mode in modes:
        rows = run(lab, fc2 if mode == "requery_substituted" else fc, "primary" if mode == "requery_substituted" else mode)
        good = [r for r in rows if not r.get("skipped")]
        flagged = {(r["set"], r["judge"]) for r in good if r["invalid_rate"] > FLAG} if mode == "primary" else set()
        v = verdicts(good)
        if mode == "primary":
            v["flagged_cells_invalid_gt_5pct"] = sorted(map(list, flagged)); v["without_flagged"] = verdicts(good, flagged)
        allres[mode] = {"rows": rows, "verdict": v}
        print(f"=== {mode} (complete={complete})")
        for r in good:
            print(f"{r['set']:24s} {r['judge']:20s} n={r['n_items']} inv={r['invalid_rate']:.3f} raw {r['skill_raw']:+.3f} [{r['skill_raw_ci'][0]:+.3f},{r['skill_raw_ci'][1]:+.3f}] holm {r['holm_p']:.3f} "
                  f"cal {r['skill_calibrated']:+.3f} [{r['skill_calibrated_ci'][0]:+.3f},{r['skill_calibrated_ci'][1]:+.3f}] pear {r['pearson']:.2f} top1 {r['top1']:.2f} (marg {r['top1_marginal_mode']:.2f}) "
                  f"harm {r['judge_harm_mass']:.3f} vs {r['human_harm_item_mean']:.3f}", flush=True)
        print(json.dumps({k: (x if k == "overall" else {kk: x[kk] for kk in ("n_below_base_raw", "H1", "H2", "H3", "n_holm_sig_below")} if isinstance(x, dict) and "H1" in x else x) for k, x in v.items() if k != "without_flagged"}))
    if not complete:
        print("INCOMPLETE: not every judge has a forecast for every frozen request; verdicts are provisional")
    (out / "results.json").write_text(json.dumps(allres, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
