#!/usr/bin/env python3
"""Exp 93 calibrator choice (PROTOCOL rule): converged share and within-labeled-draw 3-fold CV proper score per candidate. Reads no test-half outcome."""
import sys, json, importlib.util, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("e93", HERE / "run_exp93.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
M._init(sys.argv[1], False)
D = M.G["data"]; out = {}
for cand in ("F0", "F1", "F2", "F3"):
    M.CAL.update(M.CANDS[cand]); conv = tot = 0; cv = []
    for si, s in enumerate(M.SETS):
        P, C = D[s]["P"], D[s]["C"]; H = C / C.sum(1, keepdims=True); N, nj, K = P.shape; rule = M.RULE[s]
        rng = np.random.default_rng(np.random.SeedSequence([93, 7, si]))  # same draws for every candidate
        for n in (25, 100):
            for t in range(60):
                Li = rng.choice(N, min(n, N), replace=False); y = np.array([rng.choice(K, p=H[i]) for i in Li]); oh = np.eye(K)[y]
                folds = rng.permutation(len(Li)) % 3
                for j in range(nj):
                    M.FAIL[0] = M.FAIL[1] = 0
                    M.fit_cal(P[Li, j], oh); conv += M.FAIL[1] - M.FAIL[0]; tot += M.FAIL[1]
                    sc = np.zeros(len(Li))
                    for f in range(3):
                        te = folds == f
                        sc[te] = M.item_risk(M.apply_cal(M.fit_cal(P[Li[~te], j], oh[~te]), P[Li[te], j]), oh[te], rule)
                    cv.append(sc.mean())
    out[cand] = dict(converged_share=conv / tot, mean_cv_score=float(np.mean(cv)), n_fits=tot)
    print(cand, out[cand], flush=True)
ok = [c for c in out if out[c]["converged_share"] >= 0.99]
if ok:
    best = min(out[c]["mean_cv_score"] for c in ok); chosen = min(c for c in ok if out[c]["mean_cv_score"] <= best + 1e-4)
else:
    chosen = max(out, key=lambda c: out[c]["converged_share"])
out["chosen"] = chosen; print("CHOSEN", chosen)
(HERE.parent / "results" / "calibrator_choice.json").write_text(json.dumps(out, indent=2))
