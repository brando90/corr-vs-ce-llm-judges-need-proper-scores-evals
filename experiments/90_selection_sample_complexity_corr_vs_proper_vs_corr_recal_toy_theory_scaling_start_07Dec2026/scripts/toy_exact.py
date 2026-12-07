#!/usr/bin/env python3
"""Experiment 90 toy example in exact fractions (mirrors lean/SelectionSC/Basic.lean, Section 3). Writes results/toy_exact.json."""
from __future__ import annotations

import json
from fractions import Fraction as F
from pathlib import Path

PSTAR = [F(1, 10), F(3, 10), F(7, 10), F(9, 10)]
JUDGES = {
    "qCal": [F(1, 5), F(1, 5), F(4, 5), F(4, 5)],
    "qAff": [F(2, 5) + p / 4 for p in PSTAR],
    "qMono": [F(1, 10), F(1, 8), F(3, 20), F(9, 10)],
}


def mean(x):
    return sum(x) / len(x)


def cov(x, y):
    mx, my = mean(x), mean(y)
    return mean([(a - mx) * (b - my) for a, b in zip(x, y)])


def isotonic_excess(q, p):
    """Excess after the best recalibration that is a function of q: replace q by E[p* | q] (pooling equal q values),
    then pool adjacent violators. With strictly increasing q and p* this is p* itself."""
    groups = {}
    for a, b in zip(q, p):
        groups.setdefault(a, []).append(b)
    blocks = [[mean(groups[v]), len(groups[v])] for v in sorted(groups)]
    out = []
    for m, w in blocks:  # pool adjacent violators on equal-weight items
        out.append([m * w, w])
        while len(out) > 1 and out[-2][0] / out[-2][1] > out[-1][0] / out[-1][1]:
            s, c = out.pop()
            out[-1][0] += s
            out[-1][1] += c
    level = {}
    vals = sorted(groups)
    idx = 0
    for s, c in out:
        n = 0
        while n < c:
            level[vals[idx]] = s / c
            n += len(groups[vals[idx]])
            idx += 1
    return mean([(level[a] - b) ** 2 for a, b in zip(q, p)])


def rows():
    Vp = cov(PSTAR, PSTAR)
    out = {}
    for name, q in JUDGES.items():
        rho2 = cov(q, PSTAR) ** 2 / (cov(q, q) * Vp)
        out[name] = dict(
            forecasts=[str(x) for x in q],
            raw_brier_excess=mean([(a - b) ** 2 for a, b in zip(q, PSTAR)]),
            rho2=rho2,
            rho=float(rho2) ** 0.5,
            affine_recal_excess=Vp * (1 - rho2),
            monotone_recal_excess=isotonic_excess(q, PSTAR),
        )
    return out, Vp, mean([p * (1 - p) for p in PSTAR])


def main():
    r, Vp, bayes = rows()
    order = {k: sorted(r, key=lambda j: r[j][k]) for k in ("raw_brier_excess", "affine_recal_excess", "monotone_recal_excess")}
    order["pearson_desc"] = sorted(r, key=lambda j: -r[j]["rho2"])
    js = {name: {k: (str(v) if isinstance(v, F) else v) for k, v in d.items()} for name, d in r.items()}
    for name, d in r.items():
        js[name]["float"] = {k: float(v) for k, v in d.items() if isinstance(v, F)}
    res = dict(pstar=[str(p) for p in PSTAR], Vp=str(Vp), bayes_brier=str(bayes), judges=js, orders=order)
    out = Path(__file__).resolve().parents[1] / "results" / "toy_exact.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    for name, d in r.items():
        print(f"{name:6s} raw excess {d['raw_brier_excess']!s:>9} rho2 {d['rho2']!s:>10} affine-recal {d['affine_recal_excess']!s:>11} monotone-recal {d['monotone_recal_excess']}")
    print("orders", order)
    print("Vp", Vp, "Bayes Brier", bayes)


if __name__ == "__main__":
    main()
