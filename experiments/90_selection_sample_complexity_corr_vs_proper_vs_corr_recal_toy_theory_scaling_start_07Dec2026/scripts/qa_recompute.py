#!/usr/bin/env python3
"""Experiment 90 QA: independent recomputation of headline raw-target numbers without lib90/run_sweep code paths.

Own scoring formulas, own split and draw loop, different seeds. Compares mean regret (T_raw, k = 1) of the correlation and raw-proper
rulers with results/summary.json; agreement is expected within Monte Carlo and split noise. Writes results/qa_recompute.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data90 as D  # noqa: E402  (data loading only)

RES = HERE.parent / "results"


def exp_score(q, h, rule):
    if rule == "brier":
        return ((q - h) ** 2).sum(-1) + (h * (1 - h)).sum(-1)  # E_y sum_k (q_k - 1{y=k})^2
    F, G = np.cumsum(q, -1)[..., :-1], np.cumsum(h, -1)[..., :-1]
    return ((F - G) ** 2 + G * (1 - G)).mean(-1)


def one_label(q, y, rule):
    K = q.shape[-1]
    return exp_score(q, np.eye(K)[y][:, None, :].repeat(q.shape[1], 1), rule)


def run(name, N, reps=200, draws=25):
    d = D.load_all()[0][name]
    P, C, rule = d["P"], d["counts"], d["rule"]
    groups = np.array(d["groups"])
    ug = np.unique(groups)
    rng = np.random.default_rng(424242)
    e = P @ np.arange(d["K"])
    regP, regS = [], []
    for _ in range(reps):
        pg = set(rng.permutation(ug)[: len(ug) // 2])
        inpool = np.array([g in pg for g in groups])
        pool, tr = np.flatnonzero(inpool), np.flatnonzero(~inpool)
        h = C[tr] / C[tr].sum(1, keepdims=True)
        T = exp_score(P[tr], h[:, None, :].repeat(P.shape[1], 1), rule).mean(0)
        hb = C[tr].sum(0) / C[tr].sum()
        hb = (1 - len(hb) * 1e-6) * hb + 1e-6
        base = exp_score(np.tile(hb, (len(tr), 1))[:, None, :], h[:, None, :], rule).mean()
        for _ in range(draws):
            Li = rng.choice(pool, size=min(N, len(pool)), replace=False)
            y = np.array([rng.choice(d["ratings"][i][d["ratings"][i] >= 0]) for i in Li])
            s = one_label(P[Li], y, rule).mean(0)
            r = np.array([np.corrcoef(e[Li, j], y)[0, 1] if e[Li, j].std() > 1e-12 and y.std() > 1e-12 else -np.inf for j in range(P.shape[1])])
            r = np.nan_to_num(r, nan=-np.inf)
            pP = rng.choice(np.flatnonzero(r == r.max()))
            pS = rng.choice(np.flatnonzero(s == s.min()))
            regP.append(100 * (T[pP] - T.min()) / base)
            regS.append(100 * (T[pS] - T.min()) / base)
    return float(np.mean(regP)), float(np.mean(regS)), float(np.std(regP) / np.sqrt(reps * draws)), float(np.std(regS) / np.sqrt(reps * draws))


def main():
    S = json.loads((RES / "summary.json").read_text())
    out = []
    for name, N in (("dices350", 64), ("chaosnli_mnli", 64), ("dices990", 32), ("veribench_rv1", 16)):
        rp, rs, sp, ss = run(name, N)
        row = next(c for c in S["sets"][name]["cells"] if c["N"] == N and c["k"] == 1)
        rec = dict(set=name, N=N, qa_corr_raw=rp, main_corr_raw=row["P|raw|regret"], qa_proper_raw=rs, main_proper_raw=row["S|raw|regret"],
                   mc_se_corr=sp, mc_se_proper=ss)
        rec["agree"] = abs(rp - rec["main_corr_raw"]) < 0.15 * max(1, rp) + 4 * sp and abs(rs - rec["main_proper_raw"]) < 0.15 * max(1, rs) + 4 * ss
        out.append(rec)
        print(rec)
    (RES / "qa_recompute.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
