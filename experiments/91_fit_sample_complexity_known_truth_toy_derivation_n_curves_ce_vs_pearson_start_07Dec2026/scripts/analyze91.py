"""Experiment 91 analysis: curves, power-law fits with seed-bootstrap intervals, hypotheses H1-H7, figures, tables.
Usage: python3 analyze91.py RAW_CSV OUT_DIR [--boot 500]
Fit: L(N) = c + a N^-b, c in [0, 0.999 min L], a >= 0, b in [0,3], least squares on relative residuals, multi-start.
'Floor material' (AMENDMENT_01): the 2.5th percentile of c exceeds 5% of the fitted L at the largest N; 'floor includes 0' otherwise.
"""
import argparse, json, os
import numpy as np, pandas as pd
from scipy.optimize import least_squares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METRICS = {"ce_excess": "excess CE (nats)", "nrps_excess": "excess nRPS", "tvd": "TVD to truth"}
METHODS = ["ce_fit", "pearson_cal_logit", "pearson_cal_4bin", "pearson_raw", "histogram", "pearson_raw_alt_start"]
LABEL = {"ce_fit": "CE-fit", "pearson_cal_logit": "Pearson-then-calibrate (cubic logit)", "pearson_cal_4bin": "Pearson-then-calibrate (4 bins, Exp 28/87)", "pearson_raw": "Pearson-fit (raw)",
         "histogram": "training histogram", "pearson_raw_alt_start": "Pearson-fit (raw, alt. start)"}
COL = {"ce_fit": "#1f77b4", "pearson_cal_logit": "#ff7f0e", "pearson_cal_4bin": "#d62728", "pearson_raw": "#2ca02c", "histogram": "#7f7f7f", "pearson_raw_alt_start": "#9467bd"}
THEORY = {"ce_excess": 8.0, "nrps_excess": 0.5390489, "tvd": 1.377756}
BETA = {"ce_excess": 96.3249, "nrps_excess": 1.5797, "tvd": 0.0}   # ridge-bias / N^2 terms (theory91.py, c = 0.1)
HARNESS = "Claude Code (claude-sonnet-5-5) wrote and ran numpy/scipy code on CPU; no model is judged; all quantities exact against the known truth"


def fit_curve(N, L):
    N = np.asarray(N, float); L = np.asarray(L, float)
    best = None
    lo = [0.0, 0.0, 0.0]; hi = [0.999 * L.min(), np.inf, 3.0]
    for b0 in (0.25, 0.5, 1.0, 2.0):
        for c0 in (0.0, 0.5 * L.min()):
            a0 = max((L[0] - c0) * N[0] ** b0, 1e-12)
            try:
                r = least_squares(lambda p: (L - (p[0] + p[1] * N ** (-p[2]))) / L, [c0, a0, b0], bounds=(lo, hi))
            except Exception:
                continue
            if best is None or r.cost < best.cost:
                best = r
    c, a, b = best.x
    rel = np.sqrt(np.mean(((L - (c + a * N ** (-b))) / L) ** 2))
    return c, a, b, rel


def fit_c0(N, L):
    """c = 0, N >= 512 (AMENDMENT_02): L = a N^-b, relative residuals."""
    N = np.asarray(N, float); L = np.asarray(L, float)
    best = None
    for b0 in (0.3, 0.5, 1.0, 1.5):
        r = least_squares(lambda p: (L - p[0] * N ** (-p[1])) / L, [L[0] * N[0] ** b0, b0], bounds=([0, 0], [np.inf, 3.0]))
        if best is None or r.cost < best.cost: best = r
    return best.x


def boot_c0(Ns, mat, rng, B):
    keep = [i for i, n in enumerate(Ns) if n >= 512]
    N2 = [Ns[i] for i in keep]
    pt = fit_c0(N2, [mat[i].mean() for i in keep])
    bs = np.array([fit_c0(N2, [rng.choice(mat[i], len(mat[i]), replace=True).mean() for i in keep])[1] for _ in range(B)])
    return pt, np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def boot_fit(Ns, mat, rng, B):
    """mat: list over N of arrays of per-seed values. Returns point fit and bootstrap arrays."""
    pt = fit_curve(Ns, [m.mean() for m in mat])
    cs, as_, bs = [], [], []
    for _ in range(B):
        L = [rng.choice(m, len(m), replace=True).mean() for m in mat]
        c, a, b, _ = fit_curve(Ns, L)
        cs.append(c); as_.append(a); bs.append(b)
    return pt, np.array(cs), np.array(as_), np.array(bs)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("--boot", type=int, default=500)
    A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
    d = pd.read_csv(A.raw)
    Ns = sorted(d.N.unique()); rng = np.random.default_rng(20261207)
    fits = []; curves = []
    for sc in sorted(d.scenario.unique()):
        for me in METHODS:
            for mt in METRICS:
                sub = d[(d.scenario == sc) & (d.method == me)]
                mat = [sub[sub.N == n][mt].dropna().values for n in Ns]
                if any(len(m) < 20 for m in mat):
                    continue
                for n, m in zip(Ns, mat):
                    se = m.std(ddof=1) / np.sqrt(len(m))
                    rs = rng.choice(m, (500, len(m)), replace=True).mean(axis=1)
                    curves.append(dict(scenario=sc, method=me, metric=mt, N=n, mean=m.mean(), se=se, lo=np.percentile(rs, 2.5), hi=np.percentile(rs, 97.5), n_seeds=len(m)))
                (c, a, b, rel), cs, as_, bs = boot_fit(Ns, mat, rng, A.boot)
                Lmax = c + a * Ns[-1] ** (-b)
                fits.append(dict(scenario=sc, method=me, metric=mt, c=c, c_lo=np.percentile(cs, 2.5), c_hi=np.percentile(cs, 97.5),
                                 a=a, a_lo=np.percentile(as_, 2.5), a_hi=np.percentile(as_, 97.5),
                                 b=b, b_lo=np.percentile(bs, 2.5), b_hi=np.percentile(bs, 97.5), rel_rmse=rel,
                                 floor_material=bool(np.percentile(cs, 2.5) > 0.05 * Lmax),
                                 power_law=bool(rel <= 0.10 and np.percentile(bs, 2.5) > 0.0 and np.percentile(bs, 97.5) < 3.0)))
    C = pd.DataFrame(curves); F = pd.DataFrame(fits)
    C.to_csv(f"{A.out}/curves_exp91.csv", index=False); F.to_csv(f"{A.out}/fits_exp91.csv", index=False)

    def cur(sc, me, mt, n): return C[(C.scenario == sc) & (C.method == me) & (C.metric == mt) & (C.N == n)]["mean"].iloc[0]
    def fit(sc, me, mt): return F[(F.scenario == sc) & (F.method == me) & (F.metric == mt)].iloc[0]
    H = {}
    # c=0, N>=128 fits for S1 CE-fit (H1, H2)
    c0 = {}
    for mt in METRICS:
        sub = d[(d.scenario == "S1") & (d.method == "ce_fit")]
        mat = [sub[sub.N == n][mt].values for n in Ns]
        (a0, b0), blo, bhi = boot_c0(Ns, mat, rng, A.boot)
        c0[mt] = dict(a=a0, b=b0, b_lo=blo, b_hi=bhi)
    json.dump(c0, open(f"{A.out}/fits_c0_S1_cefit_N512plus.json", "w"), indent=1, default=float)
    ok = True; det = {}
    for mt in ("ce_excess", "nrps_excess"):
        r = [cur("S1", "ce_fit", mt, n) / (THEORY[mt] / n) for n in (1024, 2048, 4096)]
        rb = [cur("S1", "ce_fit", mt, n) / (THEORY[mt] / n + BETA[mt] / n ** 2) for n in (1024, 2048, 4096)]   # exploratory (first-order ridge bias only)
        part = 0.8 <= c0[mt]["b_lo"] and c0[mt]["b_hi"] <= 1.2 and all(0.8 <= v <= 1.25 for v in r[1:])
        det[mt] = dict(c0[mt], ratio_to_a_over_N_at_1024_2048_4096=r, exploratory_ratio_with_beta_term=rb, met=bool(part)); ok &= part
    H["H1"] = dict(met=bool(ok), detail=det)
    r = cur("S1", "ce_fit", "tvd", 4096) * 64 / THEORY["tvd"]
    t = c0["tvd"]
    # AMENDMENT_02 item 3 (frozen before the run): b interval inside [0.4, 0.6] and sqrt(N) x TVD at 4096 within [0.8, 1.25] of a_TVD. ("Contains 0.5" was the older rule; reported, not used.)
    H["H2"] = dict(met=bool(0.4 <= t["b_lo"] and t["b_hi"] <= 0.6 and 0.8 <= r <= 1.25), detail=dict(t, ratio_sqrtN_tvd_to_theory_N4096=r, interval_contains_0_5=bool(t["b_lo"] <= 0.5 <= t["b_hi"])), detail_clauses=dict(b_lo_ge_0_4=bool(0.4 <= t["b_lo"]), b_hi_le_0_6=bool(t["b_hi"] <= 0.6), ratio_in_0_8_1_25=bool(0.8 <= r <= 1.25)))
    det = {}; ok = True
    for sc in ("S1", "S2", "S3"):
        for mt in ("ce_excess", "nrps_excess"):
            slope = np.log(cur(sc, "pearson_raw", mt, 4096) / cur(sc, "pearson_raw", mt, 1024)) / np.log(4)
            det[f"{sc}_{mt}_slope_1024_4096"] = slope; ok &= slope > -0.25
    ratio = cur("S1", "pearson_raw", "ce_excess", 4096) / cur("S1", "ce_fit", "ce_excess", 4096)
    det["S1_raw_over_ce_excess_CE_N4096"] = ratio; ok &= ratio >= 10
    H["H3"] = dict(met=bool(ok), detail=det)
    det = {}; ok = True
    def evaluable(f): return bool(f.rel_rmse <= 0.10)
    f1 = fit("S1", "ce_fit", "nrps_excess"); det["S1_ce_floor_material"] = bool(f1.floor_material); det["S1_ce_evaluable"] = evaluable(f1); ok &= (not f1.floor_material) and evaluable(f1)
    for sc in ("S1", "S2", "S3"):
        fp = fit(sc, "pearson_cal_4bin", "nrps_excess"); det[f"{sc}_4bin_floor_material"] = bool(fp.floor_material); det[f"{sc}_4bin_evaluable"] = evaluable(fp); ok &= bool(fp.floor_material) and evaluable(fp)
    fcl = fit("S2", "pearson_cal_logit", "nrps_excess"); det["S2_logit_floor_material"] = bool(fcl.floor_material); det["S2_logit_evaluable"] = evaluable(fcl); ok &= bool(fcl.floor_material) and evaluable(fcl)
    r2 = fit("S2", "pearson_cal_4bin", "nrps_excess").c / max(fit("S2", "ce_fit", "nrps_excess").c, 1e-12); det["S2_4bin_over_ce_floor"] = r2; ok &= (r2 >= 3) and evaluable(fit("S2", "ce_fit", "nrps_excess")) and evaluable(fit("S2", "pearson_cal_4bin", "nrps_excess"))
    for sc in ("S1", "S2", "S3"):
        det[f"{sc}_c_ce_c_logit_c_4bin"] = [fit(sc, "ce_fit", "nrps_excess").c, fit(sc, "pearson_cal_logit", "nrps_excess").c, fit(sc, "pearson_cal_4bin", "nrps_excess").c]
    H["H4"] = dict(met=bool(ok), detail=det)
    det = {}; ok = True
    for cmp_ in ("pearson_cal_logit", "pearson_cal_4bin"):
        for sc, lim in (("S1", 128), ("S2", 128), ("S3", 1024)):
            if cmp_ == "pearson_cal_logit" and sc == "S3": lim = None
            better = [cur(sc, "ce_fit", "nrps_excess", n) < cur(sc, cmp_, "nrps_excess", n) for n in Ns]
            nstar = None
            for k in range(len(Ns)):
                if all(better[k:]): nstar = Ns[k]; break
            sub = d[d.scenario == sc]
            a_ = sub[(sub.method == "ce_fit")].set_index(["N", "seed"]).nrps_excess
            b_ = sub[(sub.method == cmp_)].set_index(["N", "seed"]).nrps_excess
            share = {int(n): float((a_.loc[n] < b_.loc[n]).mean()) for n in Ns}
            met = None if lim is None else bool(nstar is not None and nstar <= lim)
            det[f"{cmp_}_{sc}"] = dict(N_star=nstar, share_seeds_ce_better=share, predicted_limit=lim, met=met)
            if met is not None: ok &= met
    H["H5"] = dict(met=bool(ok), detail=det)
    det = {}; ok = True
    for sc in ("S1", "S2"):
        dp = abs(d[(d.scenario == sc) & (d.method == "ce_fit") & (d.N == 4096)].pearson.mean() - d[(d.scenario == sc) & (d.method == "pearson_cal_4bin") & (d.N == 4096)].pearson.mean())
        rr = cur(sc, "pearson_cal_4bin", "nrps_excess", 4096) / cur(sc, "ce_fit", "nrps_excess", 4096)
        sub = d[(d.scenario == sc) & (d.N == 4096)]
        pa = sub[sub.method == "ce_fit"].set_index("seed").pearson; pb = sub[sub.method == "pearson_cal_4bin"].set_index("seed").pearson
        det[sc] = dict(abs_diff_of_mean_pearson=dp, mean_paired_abs_pearson_diff_exploratory=float((pa - pb).abs().mean()), n_nan=int(pa.isna().sum() + pb.isna().sum()), nrps_ratio=rr, met=bool(dp < 0.05 and rr >= 10)); ok &= det[sc]["met"]
    H["H6"] = dict(met=bool(ok), detail=det)
    det = {}
    for n in (1024, 2048, 4096):
        sub = d[(d.scenario == "S3") & (d.N == n)]
        x1 = sub[sub.method == "pearson_cal_logit"].set_index("seed").nrps_excess; x2 = sub[sub.method == "ce_fit"].set_index("seed").nrps_excess
        det[str(n)] = dict(mean_logit=float(x1.mean()), mean_ce_fit=float(x2.mean()), median_logit=float(x1.median()), median_ce_fit=float(x2.median()), share_seeds_logit_better=float((x1 < x2).mean()))
    H["H8_exploratory"] = dict(met=bool(all(v["mean_logit"] < v["mean_ce_fit"] for v in det.values())), detail=det)
    med = d[d.method.isin(METHODS)].groupby(["scenario", "method", "N"])[["ce_excess", "nrps_excess", "tvd"]].median().reset_index()
    med.to_csv(f"{A.out}/medians_exp91.csv", index=False)
    json.dump(H, open(f"{A.out}/hypotheses_exp91.json", "w"), indent=1, default=float)

    # figures (grid on, title names harness)
    for sc in sorted(d.scenario.unique()):
        fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
        for ax, mt in zip(axs, METRICS):
            for me in METHODS[:5]:
                s = C[(C.scenario == sc) & (C.method == me) & (C.metric == mt)]
                if s.empty: continue
                ax.errorbar(s.N, s["mean"], yerr=[s["mean"] - s.lo, s.hi - s["mean"]], marker="o", ms=3, lw=1.3, capsize=2, color=COL[me], label=LABEL[me])
                ff = F[(F.scenario == sc) & (F.method == me) & (F.metric == mt)]
                if len(ff) and me in ("ce_fit", "pearson_cal_logit", "pearson_cal_4bin"):
                    f0 = ff.iloc[0]; xs = np.logspace(np.log10(Ns[0]), np.log10(Ns[-1]), 100)
                    ax.plot(xs, f0.c + f0.a * xs ** (-f0.b), ls="--", lw=1, color=COL[me], alpha=.8)
            if sc == "S1" and mt in THEORY:
                xs = np.array(Ns, float); ax.plot(xs, THEORY[mt] * xs ** (-0.5 if mt == "tvd" else -1.0), "k:", lw=1.2, label="closed-form theory (CE-fit)")
            ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("N (ratings = items)"); ax.set_ylabel(METRICS[mt]); ax.grid(True, which="both", alpha=.3)
        axs[0].legend(fontsize=7)
        fig.suptitle(f"Exp 91 toy, scenario {sc}: held-out error vs N (95% bootstrap over 200 seeds; dashed = floor + a N^-b fit). {HARNESS}", fontsize=7.5)
        fig.tight_layout(); fig.savefig(f"{A.out}/../figures/fig_{sc}_error_vs_N.png", dpi=140); plt.close(fig)
    print(json.dumps({k: v["met"] for k, v in H.items()}))


if __name__ == "__main__":
    main()
