"""Pre-registered Experiment 75 analysis (PROTOCOL.md @ 139b90b).

Compares six objectives over the same 5-judge softmax-mixture + temperature family on five public
multi-annotator rating sets:
  pearson_fit, cov_fit, scalar_mse_fit, indep_sample_mse_fit, proper_fit (brier/nrps), ce_fit, plus base_rate.

Outputs (deterministic):
  results/real_judges_main.json
  results/real_judges_sensitivity.json
  results/real_judges_report.md
  results/tab_exp75_real_judges.tex
"""
from __future__ import annotations

import json
import sys
import platform
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import minimize
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
EXP_DIR = HERE.parent
REPO = EXP_DIR.parents[1]
OUT = EXP_DIR / "results"
sys.path.insert(0, str(next((REPO / "experiments").glob("57_*/scripts"))))
import frozen as FZ  # noqa: E402

L = FZ.L
B = 2000
FLOOR = 1e-6
INVARIANT_TOL = 1e-12
PROTOCOL_COMMIT = "139b90b"
FITTED_METHODS = ["pearson_fit", "cov_fit", "scalar_mse_fit", "indep_sample_mse_fit", "proper_fit", "ce_fit"]
ALL_METHODS = [*FITTED_METHODS, "base_rate"]


def forecast(theta: np.ndarray, P: np.ndarray) -> np.ndarray:
    w = np.exp(theta[:5] - theta[:5].max())
    w = w / w.sum()
    q = np.einsum("j,njk->nk", w, P)
    return L.temper(q, float(np.exp(np.clip(theta[5], -4.0, 4.0))))


def make_starts(rng: np.random.Generator) -> list[np.ndarray]:
    st = [np.zeros(6)]
    for j in range(5):
        x = np.zeros(6)
        x[j] = 3.0
        st.append(x)
    for _ in range(2):
        st.append(np.concatenate([rng.normal(0.0, 1.0, 5), rng.normal(0.0, 0.5, 1)]))
    return st


def fit_nm(objective, starts: list[np.ndarray]):
    best = None
    stop_statuses = []
    for s in starts:
        r = minimize(objective, s, method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-6, fatol=1e-10))
        stop_statuses.append(int(r.status))
        if not np.isfinite(r.fun):
            continue
        if best is None or r.fun < best.fun:
            best = r
    assert best is not None
    return best, stop_statuses


def human_moments(counts: np.ndarray, r: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    p = counts / counts.sum(1, keepdims=True)
    ybar = p @ r
    y2bar = p @ (r ** 2)
    vy = y2bar - ybar ** 2
    return ybar, y2bar, vy


def item_metrics(q: np.ndarray, counts: np.ndarray, ybar: np.ndarray, vy: np.ndarray, primary: str, r: np.ndarray) -> dict[str, np.ndarray]:
    mu = q @ r
    sq = q @ (r ** 2) - mu ** 2
    p_emp = counts / counts.sum(1, keepdims=True)
    scalar_mse = (mu - ybar) ** 2 + vy
    indep_mse = scalar_mse + sq
    return {
        "brier": L.risk_items(q, counts, "brier"),
        "nrps": L.risk_items(q, counts, "nrps"),
        "ce": L.risk_items(q, counts, "ce"),
        "tvd": 0.5 * np.abs(q - p_emp).sum(1),
        "scalar_mse": scalar_mse,
        "indep_sample_mse": indep_mse,
        "sq": sq,
        "mu": mu,
        "primary": L.risk_items(q, counts, primary),
    }


def r2_decomposition(f: np.ndarray, t: np.ndarray) -> dict[str, float | None]:
    df = f - f.mean()
    dt = t - t.mean()
    var_f = float(np.mean(df ** 2))
    var_t = float(np.mean(dt ** 2))
    cov = float(np.mean(df * dt))
    mse_mean = float(np.mean((f - t) ** 2))
    r2_mean = float(1.0 - mse_mean / var_t)
    offset_pen = float(((f.mean() - t.mean()) ** 2) / var_t)
    if var_f <= 1e-24:
        return dict(
            r=None,
            r_sq=None,
            r2_mean=r2_mean,
            offset_pen=offset_pen,
            scale_pen=None,
            decomp_err=None,
            var_f=var_f,
            var_t=var_t,
            cov=cov,
            mse_mean=mse_mean,
        )
    sf = float(np.sqrt(var_f))
    st = float(np.sqrt(var_t))
    r = float(cov / (sf * st))
    scale_pen = float((sf / st - r) ** 2)
    decomp_err = float(abs(r2_mean - (r ** 2 - offset_pen - scale_pen)))
    assert decomp_err < INVARIANT_TOL, f"R^2 decomposition residual too large: {decomp_err}"
    return dict(
        r=r,
        r_sq=float(r ** 2),
        r2_mean=r2_mean,
        offset_pen=offset_pen,
        scale_pen=scale_pen,
        decomp_err=decomp_err,
        var_f=var_f,
        var_t=var_t,
        cov=cov,
        mse_mean=mse_mean,
    )


def run_split(name: str, d: dict, split_seed: np.random.SeedSequence, do_boot: bool = True) -> dict:
    K = int(d["K"])
    P = d["P"]
    C = d["counts"]
    r = np.arange(K, dtype=float)
    groups = np.array(d["groups"])
    ug = np.unique(groups)
    rng = np.random.default_rng(split_seed)
    perm = rng.permutation(len(ug))
    train_g = set(ug[perm[: len(ug) // 2]])
    tr = np.array([g in train_g for g in groups])
    te = ~tr
    assert set(groups[tr]).isdisjoint(set(groups[te]))

    Ptr, Ctr = P[tr], C[tr]
    Pte, Cte = P[te], C[te]
    ybar_tr, _, vy_tr = human_moments(Ctr, r)
    ybar_te, y2bar_te, vy_te = human_moments(Cte, r)
    # Sum label counts before dividing, so equal empirical means receive tied ranks.
    human_mean_for_ranks = (Cte @ r) / Cte.sum(axis=1)
    primary = FZ.PRIMARY[name]
    starts = make_starts(np.random.default_rng(np.random.SeedSequence([20261130, 75, 99])))

    def neg_pearson(th):
        mu = forecast(th, Ptr) @ r
        if mu.std() < 1e-12:
            return 1.0
        return -float(np.corrcoef(mu, ybar_tr)[0, 1])

    def neg_cov(th):
        mu = forecast(th, Ptr) @ r
        return -float(np.mean((mu - mu.mean()) * (ybar_tr - ybar_tr.mean())))

    def obj_scalar_mse(th):
        mu = forecast(th, Ptr) @ r
        return float(np.mean((mu - ybar_tr) ** 2 + vy_tr))

    def obj_indep_mse(th):
        q = forecast(th, Ptr)
        mu = q @ r
        sq = q @ (r ** 2) - mu ** 2
        return float(np.mean((mu - ybar_tr) ** 2 + vy_tr + sq))

    objs = {
        "pearson_fit": neg_pearson,
        "cov_fit": neg_cov,
        "scalar_mse_fit": obj_scalar_mse,
        "indep_sample_mse_fit": obj_indep_mse,
        "proper_fit": lambda th: float(L.risk_items(forecast(th, Ptr), Ctr, primary).mean()),
        "ce_fit": lambda th: float(L.risk_items(forecast(th, Ptr), Ctr, "ce").mean()),
    }

    fits = {k: fit_nm(f, starts) for k, f in objs.items()}
    Q = {k: forecast(best.x, Pte) for k, (best, _) in fits.items()}
    base_vec = Ctr.sum(0) / Ctr.sum()
    Q["base_rate"] = np.tile((1.0 - K * FLOOR) * base_vec + FLOOR, (int(te.sum()), 1))

    items = {k: item_metrics(q, Cte, ybar_te, vy_te, primary, r) for k, q in Q.items()}
    var_ind_te = float(np.mean(y2bar_te) - (ybar_te.mean()) ** 2)
    mean_vy_te = float(vy_te.mean())
    oracle_r2_ind = float(1.0 - mean_vy_te / var_ind_te)
    # Empirical Brier / nRPS floor if item distribution p_emp were predicted exactly (descriptive empirical ceiling).
    p_emp_te = Cte / Cte.sum(1, keepdims=True)
    emp_brier_floor = float(np.mean(1.0 - (p_emp_te ** 2).sum(1)))
    emp_base_primary = float(items["base_rate"]["primary"].mean())

    res = dict(
        dataset=name,
        label=FZ.LABELS[name],
        K=K,
        primary=primary,
        n_train=int(tr.sum()),
        n_test=int(te.sum()),
        n_groups_test=int(len(np.unique(groups[te]))),
        mean_human_vy_test=mean_vy_te,
        var_human_mean_test=float(np.var(ybar_te)),
        var_human_ind_test=var_ind_te,
        oracle_r2_ind_ceiling=oracle_r2_ind,
        emp_brier_floor=emp_brier_floor,
        fitted={},
        methods={},
        diffs={},
    )
    for k, (best, statuses) in fits.items():
        th = best.x
        w = np.exp(th[:5] - th[:5].max())
        w = w / w.sum()
        res["fitted"][k] = dict(
            train_objective=float(best.fun),
            weights=w.tolist(),
            selected_status=int(best.status),
            start_statuses=statuses,
            tau=float(np.exp(np.clip(th[5], -4.0, 4.0))),
        )

    for k in ALL_METHODS:
        it = items[k]
        scalar_mse = float(it["scalar_mse"].mean())
        indep_mse = float(it["indep_sample_mse"].mean())
        mean_sq = float(it["sq"].mean())
        assert abs(indep_mse - (scalar_mse + mean_sq)) < INVARIANT_TOL
        if K == 2:
            assert abs(scalar_mse - 0.5 * float(it["brier"].mean())) < INVARIANT_TOL
        dec = r2_decomposition(it["mu"], ybar_te)
        prim_val = float(it["primary"].mean())
        res["methods"][k] = dict(
            primary=prim_val,
            skill_primary=float(1.0 - prim_val / emp_base_primary),
            brier=float(it["brier"].mean()),
            nrps=float(it["nrps"].mean()),
            ce=float(it["ce"].mean()),
            tvd=float(it["tvd"].mean()),
            scalar_mse=scalar_mse,
            rmse=float(np.sqrt(scalar_mse)),
            r2_ind=float(1.0 - scalar_mse / var_ind_te),
            indep_sample_mse=indep_mse,
            mean_sq=mean_sq,
            pearson=dec["r"],
            r_sq=dec["r_sq"],
            r2_mean=dec["r2_mean"],
            offset_pen=dec["offset_pen"],
            scale_pen=dec["scale_pen"],
            decomp_err=dec["decomp_err"],
            spearman=float(spearmanr(it["mu"], human_mean_for_ranks)[0]) if np.std(it["mu"]) > 1e-12 else None,
        )

    contrasts = {
        "H1_pearson_minus_scalar_mse_on_mse": items["pearson_fit"]["scalar_mse"] - items["scalar_mse_fit"]["scalar_mse"],
        "H2_cov_minus_scalar_mse_on_mse": items["cov_fit"]["scalar_mse"] - items["scalar_mse_fit"]["scalar_mse"],
        "H3_scalar_mse_minus_proper_on_primary": items["scalar_mse_fit"]["primary"] - items["proper_fit"]["primary"],
        "H4_indep_mse_minus_proper_on_primary": items["indep_sample_mse_fit"]["primary"] - items["proper_fit"]["primary"],
        "D1_truth_or_proper_indep_mse_minus_indep_fit": items["proper_fit"]["indep_sample_mse"] - items["indep_sample_mse_fit"]["indep_sample_mse"],
        "D2_scalar_mse_indep_mse_minus_indep_fit": items["scalar_mse_fit"]["indep_sample_mse"] - items["indep_sample_mse_fit"]["indep_sample_mse"],
    }

    W = None
    if do_boot:
        gte = groups[te]
        ug_te, inv = np.unique(gte, return_inverse=True)
        brng = np.random.default_rng(np.random.SeedSequence([20261130, 75, FZ.DATASETS.index(name), 7]))
        idx = brng.integers(0, len(ug_te), size=(B, len(ug_te)))
        Wg = np.stack([np.bincount(row, minlength=len(ug_te)) for row in idx]).astype(float)
        W = Wg[:, inv]

    for ck, v in contrasts.items():
        row = dict(estimate=float(v.mean()))
        if do_boot:
            assert W is not None
            bs = (W * v).sum(1) / W.sum(1)
            row.update(lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), p=L.boot_p(bs))
        res["diffs"][ck] = row
    return res


def fmt_ci(d: dict) -> str:
    # Preserve the sign and magnitude of the binary-control interval.
    fmt = "+.2e" if max(abs(d["lo"]), abs(d["hi"])) < 0.00005 else "+.4f"
    return f"{d['estimate']:{fmt}} [{d['lo']:{fmt}}, {d['hi']:{fmt}}]"


def write_outputs(main_res: dict, sens: list[dict]) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "real_judges_main.json").write_text(json.dumps(main_res, indent=1, allow_nan=False) + "\n")
    (OUT / "real_judges_sensitivity.json").write_text(json.dumps(sens, indent=1, allow_nan=False) + "\n")

    lines = [
        f"# Experiment 75 Real-Judge Results (pre-registered `{PROTOCOL_COMMIT}`, 11-30-2026)",
        "",
        f"Data SHA-256: `{main_res['bundle_sha256']}` · Bootstrap draws: `{B}` (group-clustered) · Holm–Bonferroni across 20 pre-registered primary tests (H1–H4 across 5 datasets).",
        "",
        "Test items receive equal weight after averaging losses over their individual ratings. All ratings of a given item stay in one split. The datasets and frozen forecasts were used in earlier work.",
        "",
        "## Primary pre-registered contrasts",
        "",
        "H1 and H2 subtract the scalar mean squared error (MSE) fit from the Pearson and covariance fits, respectively, on held-out individual-rating MSE. H3 and H4 subtract the proper fit from the scalar MSE and independent-sample MSE fits, respectively, on held-out primary risk (Brier score on ChaosNLI, normalized ranked probability score on DICES). Positive differences favor the subtracted fit. Brackets give pointwise 95% percentile intervals; pH denotes the two-sided Holm-adjusted bootstrap p-value. The protocol requires both an interval excluding zero and pH < 0.05 for a win.",
        "",
        "| Dataset | Metric | H1 `pearson - scalar_mse` (MSE) | H2 `cov - scalar_mse` (MSE) | H3 `scalar_mse - proper` (Primary) | H4 `indep_mse - proper` (Primary) |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for s in main_res["sets"]:
        d = s["diffs"]
        h1 = f"{fmt_ci(d['H1_pearson_minus_scalar_mse_on_mse'])} (pH={d['H1_pearson_minus_scalar_mse_on_mse']['p_holm']:.3g})"
        h2 = f"{fmt_ci(d['H2_cov_minus_scalar_mse_on_mse'])} (pH={d['H2_cov_minus_scalar_mse_on_mse']['p_holm']:.3g})"
        h3 = f"{fmt_ci(d['H3_scalar_mse_minus_proper_on_primary'])} (pH={d['H3_scalar_mse_minus_proper_on_primary']['p_holm']:.3g})"
        h4 = f"{fmt_ci(d['H4_indep_mse_minus_proper_on_primary'])} (pH={d['H4_indep_mse_minus_proper_on_primary']['p_holm']:.3g})"
        lines.append(f"| {s['label']} | {s['primary']} | {h1} | {h2} | {h3} | {h4} |")

    lines.extend([
        "",
        "## Per-dataset method metrics (held-out test items)",
        "",
        "| Dataset | Method | Primary | Skill | MSE | RMSE | Indep MSE | $E[S_q]$ | $r$ | $R^2_{\\text{mean}}$ | Offset pen | Scale pen | $\\tau$ |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for s in main_res["sets"]:
        for m in ALL_METHODS:
            v = s["methods"][m]
            tau_str = f"{s['fitted'][m]['tau']:.2f}" if m in s["fitted"] else "--"
            r_str = "--" if v["pearson"] is None else f"{v['pearson']:.4f}"
            sp_str = "--" if v["scale_pen"] is None else f"{v['scale_pen']:.4f}"
            lines.append(
                f"| {s['label']} | `{m}` | {v['primary']:.4f} | {v['skill_primary']:+.4f} | {v['scalar_mse']:.4f} | "
                f"{v['rmse']:.4f} | {v['indep_sample_mse']:.4f} | {v['mean_sq']:.4f} | {r_str} | {v['r2_mean']:+.4f} | "
                f"{v['offset_pen']:.4f} | {sp_str} | {tau_str} |"
            )

    lines.extend(["", "## 10-split sensitivity (counts with positive point-estimate difference)"])
    for ck in [
        "H1_pearson_minus_scalar_mse_on_mse",
        "H2_cov_minus_scalar_mse_on_mse",
        "H3_scalar_mse_minus_proper_on_primary",
        "H4_indep_mse_minus_proper_on_primary",
    ]:
        parts = []
        for s in main_res["sets"]:
            ds = s["dataset"]
            sub = [x for x in sens if x["dataset"] == ds]
            cnt = sum(1 for x in sub if x[ck] > 0)
            parts.append(f"{s['label']} {cnt}/{len(sub)}")
        lines.append(f"- `{ck}`: " + ", ".join(parts))

    binary_h3 = [abs(x["H3_scalar_mse_minus_proper_on_primary"]) for x in sens if x["dataset"] == "chaosnli_alphanli"]
    lines.extend(["", f"On binary alphaNLI, the largest absolute H3 difference across these splits was {max(binary_h3):.2e} Brier. Its sign reflects numerical differences between fits to proportional losses."])
    lines.extend(["", "## Optimizer terminations", ""])
    primary_statuses = [status for s in main_res["sets"] for v in s["fitted"].values() for status in v["start_statuses"]]
    sensitivity_statuses = [status for s in sens for statuses in s["optimizer_statuses"].values() for status in statuses]
    selected_statuses = [v["selected_status"] for s in main_res["sets"] for v in s["fitted"].values()]
    for label, statuses in (("Main split", primary_statuses), ("Ten sensitivity splits", sensitivity_statuses)):
        limits = statuses.count(2)
        lines.append(f"- {label}: {statuses.count(0)} of {len(statuses)} Nelder–Mead starts converged, {limits} reached the iteration limit, and {len(statuses) - statuses.count(0) - limits} ended with another status.")
    lines.append(f"- Main split: {selected_statuses.count(2)} of {len(selected_statuses)} selected fits reached the iteration limit. Selection used the best finite training objective across all eight starts under the fixed budget; global optimality is uncertified.")
    (OUT / "real_judges_report.md").write_text("\n".join(lines) + "\n")

    # Machine-generated LaTeX table for ICML memo Appendix G.
    tex = [
        "% Provenance: Generated by experiments/75_direct_mse_cov_indep_sample_vs_proper_real_judges_start_30Nov2026/scripts/run_real_judges_audit.py; do not edit by hand.",
        r"\begin{tabular}{@{}llrrrrrrrr@{}}",
        r"\toprule",
        r"Dataset & Method & Primary & Skill & MSE & RMSE & Indep.\ MSE & $r$ & $R^2_{\mathrm{mean}}$ & Pen.\ (off+sc) \\",
        r"\midrule",
    ]
    short_m = {
        "pearson_fit": "Pearson-fit",
        "cov_fit": "Cov-fit",
        "scalar_mse_fit": "Scalar MSE-fit",
        "indep_sample_mse_fit": "Indep-MSE-fit",
        "proper_fit": "Proper-fit",
        "ce_fit": "CE-fit",
        "base_rate": "Base rate",
    }
    for si, s in enumerate(main_res["sets"]):
        ds_lbl = s["label"].replace("ChaosNLI ", "").replace("MNLI-m", "MNLI-m (Brier)").replace("SNLI", "SNLI (Brier)").replace("alphaNLI", "alphaNLI (Brier)")
        if "DICES" in ds_lbl:
            ds_lbl = ds_lbl + " (nRPS)"
        for mi, m in enumerate(ALL_METHODS):
            v = s["methods"][m]
            first_col = ds_lbl if mi == 0 else ""
            r_s = "--" if v["pearson"] is None else f"{v['pearson']:.3f}"
            pen_s = "--" if v["scale_pen"] is None else f"{v['offset_pen'] + v['scale_pen']:.3f}"
            tex.append(
                f"{first_col} & {short_m[m]} & {v['primary']:.4f} & {v['skill_primary']:+.3f} & {v['scalar_mse']:.4f} & "
                f"{v['rmse']:.3f} & {v['indep_sample_mse']:.4f} & {r_s} & {v['r2_mean']:+.3f} & {pen_s} \\\\"
            )
        if si < len(main_res["sets"]) - 1:
            tex.append(r"\midrule")
    tex.extend([r"\bottomrule", r"\end{tabular}"])
    (OUT / "tab_exp75_real_judges.tex").write_text("\n".join(tex) + "\n")


def main() -> None:
    D, sha = FZ.load()
    main_res = dict(
        experiment=75,
        bundle_sha256=sha,
        runtime=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, architecture=platform.machine()),
        bootstrap_draws=B,
        protocol_commit=PROTOCOL_COMMIT,
        sets=[],
    )
    for si, name in enumerate(FZ.DATASETS):
        seed = np.random.SeedSequence([20261130, 75, si])
        main_res["sets"].append(run_split(name, D[name], seed, do_boot=True))

    primary_tests = [
        (s["dataset"], c)
        for s in main_res["sets"]
        for c in (
            "H1_pearson_minus_scalar_mse_on_mse",
            "H2_cov_minus_scalar_mse_on_mse",
            "H3_scalar_mse_minus_proper_on_primary",
            "H4_indep_mse_minus_proper_on_primary",
        )
    ]
    ps = [next(s for s in main_res["sets"] if s["dataset"] == ds)["diffs"][c]["p"] for ds, c in primary_tests]
    adj = L.holm(ps)
    for (ds, c), a in zip(primary_tests, adj):
        next(s for s in main_res["sets"] if s["dataset"] == ds)["diffs"][c]["p_holm"] = float(a)

    sens = []
    for si, name in enumerate(FZ.DATASETS):
        for s in range(1, 11):
            r = run_split(name, D[name], np.random.SeedSequence([20261130, 75, si, s]), do_boot=False)
            sens.append(dict(
                dataset=name,
                split=s,
                optimizer_statuses={k: v["start_statuses"] for k, v in r["fitted"].items()},
                H1_pearson_minus_scalar_mse_on_mse=r["diffs"]["H1_pearson_minus_scalar_mse_on_mse"]["estimate"],
                H2_cov_minus_scalar_mse_on_mse=r["diffs"]["H2_cov_minus_scalar_mse_on_mse"]["estimate"],
                H3_scalar_mse_minus_proper_on_primary=r["diffs"]["H3_scalar_mse_minus_proper_on_primary"]["estimate"],
                H4_indep_mse_minus_proper_on_primary=r["diffs"]["H4_indep_mse_minus_proper_on_primary"]["estimate"],
            ))

    write_outputs(main_res, sens)
    sys.stdout.write((OUT / "real_judges_report.md").read_text())


if __name__ == "__main__":
    main()
