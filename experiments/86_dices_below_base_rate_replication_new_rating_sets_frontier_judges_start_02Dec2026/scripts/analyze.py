#!/usr/bin/env python3
"""Experiment 86 analysis (frozen in PROTOCOL.md): per set x judge raw and cross-fitted-calibrated nRPS skill over the
cross-fitted marginal base rate, item-bootstrap 95% CIs (4,000 draws), Pearson/Spearman/top-1/kappa, invalid rate, level bias.
Scoring, base, calibrator, folds and bootstrap follow Experiment 46 (scripts/judge_skill_ci.py, analyze_rank_reversal.py).
Usage: python analyze.py LABELS_JSON FORECAST_DIR OUT_DIR [--exclude-invalid]"""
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


def main(labels, fdir, out, exclude_invalid=False):
    lab = json.loads(Path(labels).read_text()); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    fc = {}
    for j in JUDGES:
        f = Path(fdir) / f"{j}.jsonl"
        if f.exists():
            fc[j] = {r["id"]: r for r in map(json.loads, f.read_text().splitlines()) if r}
    rows = []
    for si, s in enumerate(SETS):
        all_ids = sorted(i for i in lab if i.startswith(s + "/"))
        perm = np.random.default_rng(np.random.SeedSequence([SEED, 86, 100 + si])).permutation(len(all_ids))
        fold_of = {all_ids[j]: pos % 5 for pos, j in enumerate(perm)}
        for j in JUDGES:
            ids = [i for i in all_ids if i in fc.get(j, {}) and not (exclude_invalid and fc[j][i]["status"] != "valid")]
            if len(ids) < 20: continue
            C = np.array([lab[i]["counts"] for i in ids], float); H = C / C.sum(1, keepdims=True)
            Q = floor(np.array([fc[j][i]["p"] for i in ids], float)); fold = np.array([fold_of[i] for i in ids])
            base = np.zeros_like(H); Qc = np.zeros_like(Q)
            for f in range(5):
                tr, te = fold != f, fold == f; m = C[tr].sum(0); base[te] = floor(m / m.sum())
                Qc[te] = apply_cal(fit_cal(Q[tr], C[tr]), Q[te])
            sb = nrps(base, H)
            rng = np.random.default_rng(np.random.SeedSequence([SEED, 86, 99, si]))
            W = np.stack([np.bincount(rng.integers(0, len(ids), len(ids)), minlength=len(ids)) for _ in range(BOOT)]).astype(float)
            bb = W @ sb
            r = {"set": s, "judge": j, "n_items": len(ids), "invalid_rate": float(np.mean([fc[j][i]["status"] != "valid" for i in ids])),
                 "mean_raters_per_item": float(C.sum(1).mean()), "S_base": float(sb.mean())}
            for tag, q in (("raw", Q), ("calibrated", Qc)):
                sj = nrps(q, H); ss = 1 - (W @ sj) / bb
                r[f"skill_{tag}"] = float(1 - sj.mean() / sb.mean()); r[f"skill_{tag}_ci"] = [float(np.percentile(ss, 2.5)), float(np.percentile(ss, 97.5))]
            r.update(corr_stats(Q, H))
            hm = HARM[s]
            r["judge_harm_mass"] = float(Q[:, hm].sum(1).mean()); r["human_harm_rate"] = float(C[:, hm].sum() / C.sum())
            r["below_base"] = r["skill_raw_ci"][1] < 0; r["cal_above_base"] = r["skill_calibrated_ci"][0] > 0
            rows.append(r)
            print(f"{s:24s} {j:20s} n={len(ids)} inv={r['invalid_rate']:.2f} raw {r['skill_raw']:+.3f} [{r['skill_raw_ci'][0]:+.3f},{r['skill_raw_ci'][1]:+.3f}] "
                  f"cal {r['skill_calibrated']:+.3f} [{r['skill_calibrated_ci'][0]:+.3f},{r['skill_calibrated_ci'][1]:+.3f}] pear {r['pearson']:.2f} top1 {r['top1']:.2f} "
                  f"harm judge {r['judge_harm_mass']:.3f} human {r['human_harm_rate']:.3f}", flush=True)
    verdict = {}
    for s in SETS:
        rs = [r for r in rows if r["set"] == s]
        nb = sum(r["below_base"] for r in rs); nc = sum(r["cal_above_base"] for r in rs)
        below = [r for r in rs if r["below_base"]]
        verdict[s] = {"n_judges": len(rs), "n_below_base_raw": nb, "H1": "replicates" if nb >= 3 else ("partial" if nb >= 1 else "does_not_replicate"),
                      "H2_median_pearson_below_judges": float(np.median([r["pearson"] for r in below])) if below else None,
                      "H2": (bool(np.median([r["pearson"] for r in below]) > 0.3) if below else None),
                      "n_calibrated_above_base": nc, "H3": nc >= 4,
                      "H4_n_judges_under_harm": sum(r["judge_harm_mass"] < r["human_harm_rate"] for r in rs)}
    nrep = sum(v["H1"] == "replicates" for v in verdict.values())
    verdict["overall"] = {"sets_replicating": nrep, "verdict": "broad replication" if nrep >= 3 else ("mixed" if nrep >= 1 else "no replication")}
    tag = "_valid_only" if exclude_invalid else ""
    (out / f"judge_skill{tag}.json").write_text(json.dumps(rows, indent=1)); (out / f"verdict{tag}.json").write_text(json.dumps(verdict, indent=1))
    print(json.dumps(verdict, indent=1))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(*a[:3], exclude_invalid="--exclude-invalid" in sys.argv)
