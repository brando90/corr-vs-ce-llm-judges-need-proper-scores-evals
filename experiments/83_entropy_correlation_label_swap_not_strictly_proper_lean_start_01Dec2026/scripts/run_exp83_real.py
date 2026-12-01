"""Experiment 83, Part B: entropy correlation vs Brier / log loss on ChaosNLI-SNLI (PROTOCOL.md, pre-registered).

Usage: python run_exp83_real.py   (writes ../results/exp83_real_results.json and ../results/real_summary.md)
Reads the frozen Experiment 39 bundle via the Experiment 57 loader (gitignored data; see Experiment 57 README).
Deterministic. CPU only, no model calls, $0.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("frozen", next((REPO / "experiments").glob("57_*/scripts/frozen.py")))
FZ = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(FZ)

SEED, EXP, K, EPS, NBOOT = 20261201, 83, 3, 1e-6, 2000


def floor(q):
    return (1 - K * EPS) * q + EPS


def H(q):
    return -(q * np.log(q)).sum(-1)


def pearson(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def reverse(q):
    """Within each item, the largest probability goes to the label with the smallest (ties by label index)."""
    out = np.empty_like(q)
    for i in range(q.shape[0]):
        o = np.argsort(q[i], kind="stable")  # ascending
        out[i, o] = q[i, o[::-1]]
    return out


def cyclic(q):
    return np.roll(q, -1, axis=1)  # q'_k = q_{(k+1) mod 3}


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj


def main():
    data, sha = FZ.load()
    d = data["chaosnli_snli"]
    N = len(d["ids"])
    y, pA, pB, cB = [], [], [], []
    for i in range(N):
        r = np.random.default_rng(np.random.SeedSequence([SEED, EXP, i])).permutation(d["ratings"][i])
        y.append(int(r[0]))
        pA.append(np.bincount(r[1:50], minlength=K) / 49.0)
        c = np.bincount(r[50:], minlength=K)
        cB.append(c); pB.append(c / c.sum())
    y, pA, pB, cB = np.array(y), np.array(pA), np.array(pB), np.array(cB)
    HB = -(np.where(pB > 0, pB * np.log(np.where(pB > 0, pB, 1)), 0)).sum(1)
    bases = {"p_hat_A (49-rating oracle)": pA}
    for j, name in enumerate(FZ.JUDGES):
        bases[name] = d["P"][:, j, :]
    forecasters = {}
    for b, q in bases.items():
        forecasters[b] = floor(q)
        forecasters[b + " / reverse"] = floor(reverse(q))
        forecasters[b + " / cyclic"] = floor(cyclic(q))

    def panel_brier(q):
        # mean over the 50 B ratings of sum_k (q_k - e_y,k)^2 = sum_k q_k^2 - 2 q.pB + 1
        return (q ** 2).sum(1) - 2 * (q * pB).sum(1) + 1

    def panel_log(q):
        return -(pB * np.log(q)).sum(1)

    def single_brier(q):
        e = np.eye(K)[y]; return ((q - e) ** 2).sum(1)

    def single_log(q):
        return -np.log(q[np.arange(N), y])

    maj = pB.argmax(1)
    per = {}
    for f, q in forecasters.items():
        per[f] = dict(EC=pearson(HB, H(q)), panel_brier=panel_brier(q), panel_log=panel_log(q),
                      single_brier=single_brier(q), single_log=single_log(q),
                      top1=(q.argmax(1) == maj).astype(float))

    groups = np.asarray(d["groups"])
    _, gidx = np.unique(groups, return_inverse=True)
    G = gidx.max() + 1
    rng = np.random.default_rng(np.random.SeedSequence([SEED, EXP, 0]))
    W = np.stack([np.bincount(rng.integers(0, G, G), minlength=G) for _ in range(NBOOT)])[:, gidx].astype(float)

    def ci(v):
        bd = W @ v / W.sum(1)
        lo, hi = np.percentile(bd, [2.5, 97.5])
        p = max(2 * min((bd <= 0).mean(), (bd >= 0).mean()), 1.0 / NBOOT)
        return dict(mean=float(v.mean()), lo=float(lo), hi=float(hi), p=float(p))

    H1, H2 = [], []
    for b in bases:
        for t in ("reverse", "cyclic"):
            f = f"{b} / {t}"
            H1.append(dict(pair=f, ec_base=per[b]["EC"], ec_relabel=per[f]["EC"], absdiff=abs(per[f]["EC"] - per[b]["EC"])))
            for m in ("panel_brier", "panel_log"):
                H2.append(dict(pair=f, metric=m, **ci(per[f][m] - per[b][m]),
                               single=ci(per[f][m.replace("panel", "single")] - per[b][m.replace("panel", "single")])))
    adj = holm([h["p"] for h in H2])
    for h, a in zip(H2, adj):
        h["p_holm"] = float(a)
    h1_pass = all(h["absdiff"] < 1e-12 for h in H1)
    h2_pass = all(h["lo"] > 0 and h["p_holm"] < 0.05 for h in H2)

    names = list(forecasters)
    ec = np.array([per[f]["EC"] for f in names]); br = np.array([per[f]["panel_brier"].mean() for f in names])
    disc = tot = 0
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            if ec[a] == ec[b] or br[a] == br[b]:
                continue
            tot += 1
            disc += (ec[a] > ec[b]) != (br[a] < br[b])
    ties = sum(1 for a in range(len(names)) for b in range(a + 1, len(names)) if abs(ec[a] - ec[b]) < 1e-12)
    from scipy.stats import kendalltau
    tau = float(kendalltau(ec, -br).statistic)
    res = dict(bundle_sha256=sha, n_items=N, H1_pass=h1_pass, H2_pass=h2_pass, H1=H1, H2=H2,
               H3=dict(discordant_pairs=int(disc), untied_pairs=int(tot), ec_exact_ties=int(ties), kendall_tau_EC_vs_negBrier=tau),
               forecasters={f: dict(EC=per[f]["EC"], panel_brier=float(per[f]["panel_brier"].mean()),
                                    panel_log=float(per[f]["panel_log"].mean()), top1_vs_B_majority=float(per[f]["top1"].mean()))
                            for f in names})
    out = HERE.parent / "results"
    with open(out / "exp83_real_results.json", "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    L = ["# Experiment 83 Part B results (generated by scripts/run_exp83_real.py; do not edit)", "",
         f"Data: {N} ChaosNLI-SNLI items (held-out reference = 50 ratings per item; forecasters never see them). Bundle SHA-256 `{sha[:12]}…`.",
         "EC = Pearson across items between plug-in entropy of the 50 reference ratings and forecast entropy (higher is better).",
         "Panel Brier (0-2, lower better) and panel log loss (nats, floor 1e-6, lower better) = mean score over the 50 reference ratings, then over items.",
         "Top-1 = share of items where the forecast mode equals the reference majority.", "",
         f"**H1 (EC blind to relabeling): {'PASS' if h1_pass else 'FAIL'}.** max |EC(relabeled) - EC(base)| = {max(h['absdiff'] for h in H1):.2e}.",
         f"**H2 (proper scores see it): {'PASS' if h2_pass else 'FAIL'}.** Relabeled minus base; positive = base better; 95% item-group bootstrap interval ({NBOOT} draws, SNLI image groups), Holm over 24 tests.", "",
         "| forecaster | EC | panel Brier | panel log loss | top-1 |", "|---|---|---|---|---|"]
    for f in names:
        r = res["forecasters"][f]
        L.append(f"| {f} | {r['EC']:.4f} | {r['panel_brier']:.4f} | {r['panel_log']:.3f} | {r['top1_vs_B_majority']:.3f} |")
    L += ["", "| pair (relabeled minus base) | metric | mean | 95% CI | Holm p |", "|---|---|---|---|---|"]
    for h in H2:
        L.append(f"| {h['pair']} | {h['metric']} | {h['mean']:+.4f} | [{h['lo']:+.4f}, {h['hi']:+.4f}] | {h['p_holm']:.4f} |")
    L += ["", f"**H3 (exploratory).** Of {tot} forecaster pairs untied on both metrics, {disc} are ordered differently by EC and by panel Brier; "
          f"{ties} pairs tie exactly on EC; Kendall tau between EC and minus panel Brier across the {len(names)} forecasters = {tau:.3f}."]
    (out / "real_summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
