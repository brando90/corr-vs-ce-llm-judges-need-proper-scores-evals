#!/usr/bin/env python3
"""Exp 97 (POST HOC, descriptive): DynaSent checks on the Exp 94 data with the frozen Exp 94 analysis code, patched by text substitution:
 (1) adds a Cramer's V selector "V" (nominal association between argmax q and the single rating) to every replicate;
 (2) --fourway: keeps DynaSent's 4 classes (negative, neutral, mixed, positive; counts4, no collapse) and scores with the Brier rule,
     because nRPS assumes an ordinal scale that the 4 classes do not have.
Everything else (bootstrap, splits, seeds, calibrator, regret) is unchanged."""
import argparse, importlib.util, json, sys, types
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent
SRC = next(EXP.parent.glob("94_*/scripts/run_exp94.py"))
src = SRC.read_text()
def sub(old, new, count=1):
    global src
    assert src.count(old) >= count, old
    src = src.replace(old, new)
sub('("Acc", sAcc), ("C", -rawL)', '("Acc", sAcc), ("V", sV), ("C", -rawL)')
sub('sA, sAP, sK, sAcc, rawL, cvB, cvB2, rawT, calT, tvdT = (np.zeros(nj) for _ in range(10))', 'sA, sAP, sK, sAcc, rawL, cvB, cvB2, rawT, calT, tvdT, sV = (np.zeros(nj) for _ in range(11))')
sub('sK[j], sAcc[j] = kappa_acc(qL, y, K)', 'sK[j], sAcc[j] = kappa_acc(qL, y, K); sV[j] = cramers_v(qL, y, K)')
sub('for k in ("A", "AP", "K", "Acc", "C", "B", "B2"):', 'for k in ("A", "AP", "K", "Acc", "V", "C", "B", "B2"):')
sub('DIFFS = [("raw", "A", "C"),', 'DIFFS = [("raw", "V", "C"), ("tvd", "V", "C"), ("raw", "A", "C"),')
sub('def rep_task(args):', '''def cramers_v(q, y, K):
    a = q.argmax(1); T = np.zeros((K, K))
    np.add.at(T, (a, y), 1)
    T = T[T.sum(1) > 0][:, T.sum(0) > 0]
    r, c = T.shape
    if min(r, c) < 2:
        return -np.inf
    E = T.sum(1, keepdims=True) * T.sum(0, keepdims=True) / T.sum()
    chi2 = ((T - E) ** 2 / E).sum()
    return float(np.sqrt(chi2 / (T.sum() * (min(r, c) - 1))))


def rep_task(args):''')
ap = argparse.ArgumentParser(); ap.add_argument("--fourway", action="store_true"); a, rest = ap.parse_known_args()
if a.fourway:
    sub('C = np.array([it["counts"] for it in ids], float)', 'C = np.array([it["counts4"] for it in ids], float)')
    sub('if s.startswith("dynasent"):  # PROTOCOL', 'if False:  # Exp 97 fourway: no collapse; was PROTOCOL')
m = types.ModuleType("run_exp94"); m.__file__ = str(SRC); sys.modules["run_exp94"] = m
exec(compile(src, str(SRC), "exec"), m.__dict__)
m.SETS = ["dynasent_r1", "dynasent_r2"]; m.FAMILY = {s: "DynaSent" for s in m.SETS}; m.EXP = EXP
m.RULE = {s: ("brier" if a.fourway else "nrps") for s in m.SETS}
sys.argv = [str(SRC)] + rest
m.main()
od = EXP / rest[rest.index("--outdir") + 1]
h = json.loads((od / "hypotheses.json").read_text())
h["exp97"] = dict(post_hoc=True, fourway=a.fourway, rule=m.RULE, note="descriptive; single-family, 2 sets; Exp 94 decision labels in this file are not meaningful here")
(od / "hypotheses.json").write_text(json.dumps(h, indent=2, default=float))
