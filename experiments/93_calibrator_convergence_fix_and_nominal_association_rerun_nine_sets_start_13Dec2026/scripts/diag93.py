
import sys, json, collections, importlib.util, numpy as np
from scipy.optimize import minimize
R = str(__import__('pathlib').Path(__file__).resolve().parents[3])
E92 = R + "/experiments/92_main_hypothesis_verdict_nine_sets_strata_selection_h3_exp59_pathB_rerun_start_13Dec2026/scripts/run_exp92.py"
spec = importlib.util.spec_from_file_location("e92", E92); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
M._init(sys.argv[1], False)
D = M.G["data"]
def fit_dbg(q, cnt, ridge=1e-3):
    x = np.column_stack([np.log(q), np.ones(len(q))]); n, d = x.shape; k = q.shape[1]; tot = cnt.sum()
    def f(wf):
        W = wf.reshape(d, k); z = x @ W; z -= z.max(1, keepdims=True)
        lp = z - np.log(np.exp(z).sum(1, keepdims=True)); p = np.exp(lp)
        ll = -(cnt * lp).sum() / tot; g = x.T @ (p * cnt.sum(1, keepdims=True) - cnt) / tot
        pen = W.copy(); pen[-1] = 0; pen[:k, :] -= np.eye(k)
        return ll + 0.5 * ridge * (pen ** 2).sum(), (g + ridge * pen).ravel()
    w0 = np.zeros((d, k)); w0[:k, :] = np.eye(k)
    res = minimize(f, w0.ravel(), jac=True, method="L-BFGS-B", options={"maxiter": 500})
    return res, x
rng = np.random.default_rng(0)
for s in ["wiki_toxicity", "popquorn_offensiveness", "dices990", "mhs_hate"]:
    P, C = D[s]["P"], D[s]["C"]; H = C / C.sum(1, keepdims=True); N, nj, K = P.shape
    for n in (25, 100):
        msgs = collections.Counter(); gn = []; nits = []; wmax = []; fails = 0; tot = 0; minlogq = []; sep = 0
        for t in range(60):
            Li = rng.choice(N, n, replace=False); y = np.array([rng.choice(K, p=H[i]) for i in Li]); oh = np.eye(K)[y]
            for j in range(nj):
                res, x = fit_dbg(P[Li, j], oh)
                tot += 1; fails += int(not res.success); msgs[str(res.message)[:60]] += 1
                gn.append(float(np.abs(res.jac).max())); nits.append(res.nit); wmax.append(float(np.abs(res.x).max()))
                minlogq.append(float(x[:, :-1].min()))
                sep += int(len(set(y)) < K)
        print(s, n, "K", K, "fail", round(fails / tot, 3), "max|grad| med", f"{np.median(gn):.2e}", "nit med", int(np.median(nits)), "max|W| med", round(float(np.median(wmax)), 1),
              "min log q med", round(float(np.median(minlogq)), 1), "share fits w/ unseen class", round(sep / tot, 2), dict(msgs.most_common(3)))
