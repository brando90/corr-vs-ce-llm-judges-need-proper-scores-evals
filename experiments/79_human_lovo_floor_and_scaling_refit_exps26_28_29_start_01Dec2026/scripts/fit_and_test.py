#!/usr/bin/env python3
"""Experiment 79 (12-01-2026), stage 3: joint across-budget group-cluster bootstrap, M_free and M_human power-law fits,
pre-registered 'fits' / 'identified' rules, Holm-Bonferroni families F1 and F2, hypotheses H79-1..4 (PROTOCOL.md 5-6).

Bootstrap (B = 4,000 per panel, numpy default_rng(SeedSequence([20261201, 79, panel_id]))): the held-out test groups are
resampled ONCE per bootstrap draw and shared by every budget, judge, method, metric and by the human floors of the panel; for
LoRA panels the training-draw index is also resampled once per bootstrap draw (separately within each source on hs2_qwen_ext).
Order of generator calls per panel: group counts, then draw weights of each source block in block order.
Inputs: data/derived/*.npz from compute_floors.py, run_exp28_curves.py, run_lora_curves.py. Outputs: results/*.csv, *.json.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
import lib79  # noqa: E402

DER = HERE / "data" / "derived"
RES = HERE / "results"
BBOOT = 4000
METH = ("ce", "matched_proper", "pearson", "pearson_logit_cal")
FITSPECS = (("nrps", "free"), ("nrps", "bayes"), ("nrps", "lovo"), ("brier", "free"), ("brier", "bayes"), ("brier", "lovo"),
            ("ce", "free"), ("ce", "lovo"), ("tvd", "free"))
MI = {m: i for i, m in enumerate(lib79.METRICS)}
FLOOR_KEY = {("nrps", "bayes"): "nrps_bayes", ("nrps", "lovo"): "lovo_nrps", ("brier", "bayes"): "brier_bayes",
             ("brier", "lovo"): "lovo_brier", ("ce", "lovo"): "lovo_ce"}
FLOOR_COLS = ("nrps_bayes", "lovo_nrps", "lovo_ce", "ce_miller_madow", "split_half_tvd", "brier_bayes", "lovo_brier",
              "lovo_ind_acc", "lovo_top1")
EXP28_SETS = ("chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990")
PRIMARY = {"chaosnli_snli": "brier", "chaosnli_mnli": "brier", "chaosnli_alphanli": "brier", "dices350": "nrps", "dices990": "nrps",
           "chaos3": "brier", "alpha2": "brier", "dices3": "nrps", "hs2": "nrps", "unt": "nrps"}
LORA = {"chaos3_qwen": (11, "chaos3"), "chaos3_llama": (12, "chaos3"), "hs2_qwen": (13, "hs2"), "hs2_qwen_ext": (14, "hs2"),
        "hs2_llama": (15, "hs2"), "alpha2_qwen": (16, "alpha2"), "dices3_qwen": (17, "dices3"), "dices3_llama": (18, "dices3")}
LORA_MAIN = ("chaos3_qwen", "chaos3_llama", "hs2_qwen", "hs2_qwen_ext", "hs2_llama")


def g(x):
    return f"{x:.10g}" if isinstance(x, (float, np.floating)) else str(x)


def load_floors(name):
    z = np.load(DER / f"floors_{name}.npz")
    return {k: z[k] for k in z.files}


def group_matrix(groups):
    ug, inv = np.unique(np.asarray(groups).astype(str), return_inverse=True)
    G = np.zeros((len(ug), len(inv)))
    G[inv, np.arange(len(inv))] = 1.0
    return G


def floors_boot(fl, G, gc):
    X = np.stack([fl[k] for k in FLOOR_COLS], 1)              # [N, F]
    Sg = G @ X
    ng = G.sum(1)
    point = X.mean(0)
    boot = (gc @ Sg) / (gc @ ng)[:, None]
    return {k: (point[i], boot[:, i]) for i, k in enumerate(FLOOR_COLS)}


def floor_row(name, label, fl, fb, n_groups):
    m = fl["counts"].sum(1)
    row = {"dataset": name, "panel_bootstrap": label, "n_items": len(m), "n_groups": n_groups, "votes_min": int(m.min()),
           "votes_median": float(np.median(m)), "votes_max": int(m.max()), "votes_total": int(m.sum()), "K": int(fl["K"])}
    for k in FLOOR_COLS:
        p, b = fb[k]
        lo, hi = lib79.pct(b)
        row[k], row[k + "_lo"], row[k + "_hi"] = float(p), lo, hi
    return row


def analyze_curves(panel_id, panel, judge, N, Y, YB, avail, fb, curves_out, fits_out, extra_cols):
    """Y [nB, nM, 6], YB [B, nB, nM, 6] for one judge/model. Appends rows; returns dict of curve analyses keyed (method, metric, model)."""
    res = {}
    for mi, meth in enumerate(METH):
        ok = avail[:, mi]
        if ok.sum() < 3:
            continue
        Nm = np.asarray(N)[ok]
        for metric, model in FITSPECS:
            y = Y[ok, mi, MI[metric]]
            yb = YB[:, ok, mi, MI[metric]]
            if model == "free":
                ca = lib79.curve_analysis(Nm, y, yb)
            else:
                fp, fbb = fb[FLOOR_KEY[(metric, model)]]
                ca = lib79.curve_analysis(Nm, y, yb, float(fp), fbb)
            res[(meth, metric, model)] = ca
            fits_out.append({"panel_id": panel_id, "panel": panel, "judge": judge, "method": meth, "metric": metric,
                             "model": {"free": "M_free", "bayes": "M_human_bayes", "lovo": "M_human_lovo"}[model],
                             "M": ca["M"], "N_min": int(Nm[0]), "N_max": int(Nm[-1]), "L_floor": ca.get("L_floor", ""),
                             "intercept": ca["intercept"], "intercept_lo": ca["intercept_ci"][0], "intercept_hi": ca["intercept_ci"][1],
                             "L_inf": ca["L_inf"], "L_inf_lo": ca["L_inf_ci"][0], "L_inf_hi": ca["L_inf_ci"][1],
                             "a": ca["a"], "b": ca["b"], "b_lo": ca["b_ci"][0], "b_hi": ca["b_ci"][1], "b_nan_frac": ca["b_nan_frac"],
                             "rel_rmse": ca["rel_rmse"], "decline": ca["decline"], "decline_lo": ca["decline_ci"][0],
                             "decline_hi": ca["decline_ci"][1], "up_steps_sig": ca["up_steps_sig"], "fits": int(ca["fits"]),
                             "identified": int(ca["identified"]), "verdict": ca["verdict"]})
        for bi in np.flatnonzero(ok):
            row = {"panel_id": panel_id, "panel": panel, "judge": judge, "method": meth, "N": int(N[bi])}
            row.update(extra_cols(bi, mi))
            for metric in lib79.METRICS:
                v = YB[:, bi, mi, MI[metric]]
                lo, hi = lib79.pct(v)
                row[metric], row[metric + "_se"], row[metric + "_lo"], row[metric + "_hi"] = float(Y[bi, mi, MI[metric]]), float(v.std(ddof=1)), lo, hi
            curves_out.append(row)
    # uniform reference (method index 4) at each budget, for H79-3
    return res


def main():
    RES.mkdir(exist_ok=True)
    floors_rows, curves, fits, tests_f1, tests_f2, closures, consistency = [], [], [], [], [], [], []
    store = {}   # (panel, judge) -> dict(res=curve analyses, N, Y, YB, fb)

    # ---------------- UNT (panel 10): floors only, bootstrap over the 10 homework assignments
    fl = load_floors("unt")
    G = group_matrix(fl["groups"])
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 79, 10]))
    gc = rng.multinomial(G.shape[0], np.full(G.shape[0], 1.0 / G.shape[0]), size=BBOOT).astype(float)
    floors_rows.append(floor_row("unt", "panel 10 (UNT, 10 assignments)", fl, floors_boot(fl, G, gc), G.shape[0]))

    # ---------------- Exp 28 panels 0-9
    for d in (1, 5):
        for k, ds in enumerate(EXP28_SETS):
            pid = k + (0 if d == 1 else 5)
            z = np.load(DER / f"exp28_items_{ds}_d{d}.npz")
            fl = load_floors(ds)
            assert list(z["ids"]) == list(fl["ids"]), "item order differs between curves and floors"
            G = group_matrix(z["groups"])
            rng = np.random.default_rng(np.random.SeedSequence([20261201, 79, pid]))
            gc = rng.multinomial(G.shape[0], np.full(G.shape[0], 1.0 / G.shape[0]), size=BBOOT).astype(float)
            fb = floors_boot(fl, G, gc)
            if d == 1:
                floors_rows.append(floor_row(ds, f"panel {pid}", fl, fb, G.shape[0]))
            items = z["items"]                                   # [J, N, nB, nM5, 6]
            ng = G.sum(1)
            denom = gc @ ng
            N = z["budgets"]
            for ji, judge in enumerate(z["judges"]):
                X = items[ji]
                Y = X.mean(0)                                    # [nB, nM5, 6]
                Sg = np.tensordot(G, X, axes=(1, 0))
                YB = np.tensordot(gc, Sg, axes=(1, 0)) / denom[:, None, None, None]
                avail = np.ones((len(N), len(METH) + 1), bool)
                cors = z["cors"][ji].mean(0)                     # [nB, nM5, 2] mean over folds (each a mean over 200 draws)
                ex = lambda bi, mi: {"d": d, "n_draws": "200 per fold x 5 folds", "pearson": float(cors[bi, mi, 0]),
                                     "spearman": float(cors[bi, mi, 1]), "dataset": ds,
                                     "draws_with_defined_corr": "mean of 5 fold-level values"}
                res = analyze_curves(pid, f"{ds}_d{d}", str(judge), N, Y, YB, avail, fb, curves, fits, ex)
                store[(pid, str(judge))] = dict(res=res, N=N, Y=Y, YB=YB, fb=fb, ds=ds, d=d)

    # ---------------- LoRA panels 11-18
    for panel, (pid, suite) in LORA.items():
        z = np.load(DER / f"lora_items_{panel}.npz", allow_pickle=False)
        fl = load_floors(suite)
        G = group_matrix(z["groups"])
        assert np.array_equal(z["counts"], fl["counts"])
        rng = np.random.default_rng(np.random.SeedSequence([20261201, 79, pid]))
        gc = rng.multinomial(G.shape[0], np.full(G.shape[0], 1.0 / G.shape[0]), size=BBOOT).astype(float)
        blocks = [str(b) for b in z["blocks"]]
        dw = {}
        for b in blocks:
            nd = int(z[f"{b}__n_draws"])
            dw[b] = rng.multinomial(nd, np.full(nd, 1.0 / nd), size=BBOOT) / nd
        fb = floors_boot(fl, G, gc)
        if panel in ("chaos3_qwen", "hs2_qwen", "alpha2_qwen", "dices3_qwen"):
            floors_rows.append(floor_row(suite, f"panel {pid}", fl, fb, G.shape[0]))
        ng = G.sum(1)
        denom = gc @ ng
        per_block = {}
        for b in blocks:
            it = z[f"{b}__items"]                                 # [nb, nd, nM5, n, 6]
            av = z[f"{b}__avail"]
            itz = np.nan_to_num(it, nan=0.0)
            Y = itz.mean((1, 3))                                  # [nb, nM5, 6]
            Sg = np.einsum("gn,kdmnx->gkdmx", G, itz)
            T = np.tensordot(gc, Sg, axes=(1, 0)) / denom[:, None, None, None, None]   # [B, nb, nd, nM5, 6]
            YB = np.einsum("bd,bkdmx->bkmx", dw[b], T)
            Y = np.where(av[:, :, None], Y, np.nan)
            YB = np.where(av[None, :, :, None], YB, np.nan)
            cr = z[f"{b}__cors"]
            per_block[b] = dict(N=z[f"{b}__budgets"], Y=Y, YB=YB, av=av, nd=int(z[f"{b}__n_draws"]),
                                cors=np.array([[[np.nan if not np.isfinite(cr[k, :, m, j]).any() else np.nanmean(cr[k, :, m, j])
                                                 for j in range(2)] for m in range(cr.shape[2])] for k in range(cr.shape[0])]),
                                ncor=np.isfinite(cr[..., 0]).sum(1))
        if panel == "hs2_qwen_ext":
            parts = [("e24", per_block["e24"]), ("e25", per_block["e25"])]
        elif panel == "chaos3_qwen":
            parts = [("d1", per_block["d1"])]
        else:
            parts = [(blocks[0], per_block[blocks[0]])]
        N = np.concatenate([p["N"] for _, p in parts])
        Y = np.concatenate([p["Y"] for _, p in parts], 0)
        YB = np.concatenate([p["YB"] for _, p in parts], 1)
        av = np.concatenate([p["av"] for _, p in parts], 0)
        src = sum(([(nm, p["nd"], j) for j in range(len(p["N"]))] for nm, p in parts), [])
        cors = np.concatenate([p["cors"] for _, p in parts], 0)
        ncor = np.concatenate([p["ncor"] for _, p in parts], 0)
        ex = lambda bi, mi: {"d": 1, "n_draws": f"{src[bi][1]} ({'Exp 25' if src[bi][0] == 'e25' else 'Exp 24/29' if src[bi][0] == 'e24' else 'Exp 29'})",
                             "pearson": float(cors[bi, mi, 0]), "spearman": float(cors[bi, mi, 1]), "dataset": suite,
                             "draws_with_defined_corr": int(ncor[bi, mi])}
        YBz = np.nan_to_num(YB)
        res = analyze_curves(pid, panel, "", N, np.nan_to_num(Y), YBz, av[:, :4], fb, curves, fits, ex)
        store[(pid, "")] = dict(res=res, N=N, Y=Y, YB=YB, fb=fb, ds=suite, d=1, av=av)
        if panel == "chaos3_qwen":   # 3-budget d = 5 block: points only
            p = per_block["d5"]
            ex5 = lambda bi, mi: {"d": 5, "n_draws": "10 (Exp 29)", "pearson": float(p["cors"][bi, mi, 0]),
                                  "spearman": float(p["cors"][bi, mi, 1]), "dataset": suite, "draws_with_defined_corr": int(p["ncor"][bi, mi])}
            analyze_curves(pid, "chaos3_qwen_d5", "", p["N"], p["Y"], p["YB"], p["av"][:, :4], fb, curves, [], ex5)
        if panel == "hs2_qwen_ext":   # cross-source consistency at 512, 1,024, 2,048 (never mixed into the fit)
            a, c = per_block["e24"], per_block["e25_consistency"]
            for j, B in enumerate(c["N"]):
                i = list(a["N"]).index(B)
                for mi, meth in enumerate(("ce", "pearson", "pearson_logit_cal")):
                    mj = list(METH).index(meth)
                    da = c["YB"][:, j, mj, MI["nrps"]] - a["YB"][:, i, mj, MI["nrps"]]
                    lo, hi = lib79.pct(da)
                    consistency.append({"b_total": int(B), "method": meth, "nrps_exp24_29": float(a["Y"][i, mj, MI["nrps"]]),
                                        "draws_exp24_29": a["nd"], "nrps_exp25": float(c["Y"][j, mj, MI["nrps"]]), "draws_exp25": c["nd"],
                                        "exp25_minus_exp24_29": float(c["Y"][j, mj, MI["nrps"]] - a["Y"][i, mj, MI["nrps"]]),
                                        "lo95": lo, "hi95": hi, "p_two_sided": lib79.boot_p_two_sided(da)})

    # ---------------- Holm families (primary metric, primary = Bayes U-statistic floor)
    def test_rows(keys, family):
        rows = []
        for pid, judge in keys:
            s = store[(pid, judge)]
            prim = PRIMARY[s["ds"]]
            k = MI[prim]
            res = s["res"]
            for comp in ("pearson", "pearson_logit_cal"):
                ci, cc = METH.index("ce"), METH.index(comp)
                last = len(s["N"]) - 1
                d_pt = float(s["Y"][last, cc, k] - s["Y"][last, ci, k])
                d_b = s["YB"][:, last, cc, k] - s["YB"][:, last, ci, k]
                rce, rco = res[("ce", prim, "bayes")], res[(comp, prim, "bayes")]
                c_pt = rco["intercept"] - rce["intercept"]
                c_b = rco["_boot"]["c"] - rce["_boot"]["c"]
                fp = float(s["fb"][FLOOR_KEY[(prim, "bayes")]][0])
                for q, pt, bt, extra in (("excess_at_Nmax", d_pt, d_b, dict(ce_value=float(s["Y"][last, ci, k] - fp), comp_value=float(s["Y"][last, cc, k] - fp))),
                                         ("c_irr", c_pt, c_b, dict(ce_value=rce["intercept"], comp_value=rco["intercept"]))):
                    lo, hi = lib79.pct(bt)
                    rows.append({"family": family, "panel_id": pid, "panel": f"{s['ds']}_d{s['d']}" if pid < 10 else [p for p, v in LORA.items() if v[0] == pid][0],
                                 "judge": judge, "metric": prim, "quantity": q, "comparator": comp, "N_max": int(s["N"][last]),
                                 **extra, "comp_minus_ce": pt, "lo95": lo, "hi95": hi, "p_two_sided": lib79.boot_p_two_sided(bt)})
        adj = lib79.holm([r["p_two_sided"] for r in rows])
        for r, a in zip(rows, adj):
            r["p_holm"] = float(a)
            r["ce_beats"] = int(r["comp_minus_ce"] > 0 and a < 0.05 and r["lo95"] > 0)
            r["comparator_beats"] = int(r["comp_minus_ce"] < 0 and a < 0.05 and r["hi95"] < 0)
        return rows

    f1_keys = [(pid, j) for (pid, j) in store if pid < 5]
    tests_f1 = test_rows(sorted(f1_keys), "F1")
    tests_f2 = test_rows([(LORA[p][0], "") for p in LORA_MAIN], "F2")

    # LOVO sensitivity versions of the same tests (outside the Holm families: unadjusted p only)
    def lovo_sens(keys):
        rows = []
        for pid, judge in keys:
            s = store[(pid, judge)]
            prim = PRIMARY[s["ds"]]
            res = s["res"]
            for comp in ("pearson", "pearson_logit_cal"):
                rce, rco = res[("ce", prim, "lovo")], res[(comp, prim, "lovo")]
                bt = rco["_boot"]["c"] - rce["_boot"]["c"]
                lo, hi = lib79.pct(bt)
                rows.append({"panel_id": pid, "judge": judge, "metric": prim, "comparator": comp, "c_irr_ce_lovo": rce["intercept"],
                             "c_irr_comp_lovo": rco["intercept"], "comp_minus_ce": rco["intercept"] - rce["intercept"], "lo95": lo, "hi95": hi,
                             "p_two_sided_unadjusted": lib79.boot_p_two_sided(bt)})
        return rows
    sens = lovo_sens(sorted(f1_keys) + [(LORA[p][0], "") for p in LORA_MAIN])

    # ---------------- H79-3 closure: (L_uniform - L_method(N_max)) / (L_uniform - L_LOVO), primary metric
    best = {}
    for (pid, judge), s in store.items():
        if pid < 5:
            prim = PRIMARY[s["ds"]]
            v = s["Y"][-1, 0, MI[prim]]
            if s["ds"] not in best or v < best[s["ds"]][0]:
                best[s["ds"]] = (v, pid, judge)
    for key in [(b[1], b[2]) for b in best.values()] + [(LORA["hs2_qwen_ext"][0], "")]:
        s = store[key]
        prim = PRIMARY[s["ds"]]
        k = MI[prim]
        last = len(s["N"]) - 1
        lp, lb = s["fb"][FLOOR_KEY[(prim, "lovo")]]
        bp, bb = s["fb"][FLOOR_KEY[(prim, "bayes")]]
        for meth in ("ce", "pearson", "pearson_logit_cal"):
            mj = METH.index(meth)
            uni, unib = s["Y"][last, 4, k], s["YB"][:, last, 4, k]
            val, valb = s["Y"][last, mj, k], s["YB"][:, last, mj, k]
            cl, clb = (uni - val) / (uni - lp), (unib - valb) / (unib - lb)
            cb_, cbb = (uni - val) / (uni - bp), (unib - valb) / (unib - bb)
            closures.append({"panel_id": key[0], "dataset": s["ds"], "judge": key[1] or ("Qwen3-4B LoRA" if key[0] == 14 else ""),
                             "N_max": int(s["N"][last]), "metric": prim, "method": meth, "uniform": float(uni), "value": float(val),
                             "lovo_floor": float(lp), "bayes_floor": float(bp), "closure_vs_lovo": float(cl),
                             "closure_vs_lovo_lo": lib79.pct(clb)[0], "closure_vs_lovo_hi": lib79.pct(clb)[1],
                             "closure_vs_bayes": float(cb_), "closure_vs_bayes_lo": lib79.pct(cbb)[0], "closure_vs_bayes_hi": lib79.pct(cbb)[1],
                             "ordinal_K_ge_3": int(s["ds"] in ("dices350", "dices990", "dices3", "hs2"))})

    # ---------------- hypotheses
    fit_idx = {(r["panel_id"], r["judge"], r["method"], r["metric"], r["model"]): r for r in fits}

    def count(pids, judge_list, meth, model, cond):
        n = t = 0
        for pid in pids:
            for j in judge_list(pid):
                s = store[(pid, j)]
                r = fit_idx.get((pid, j, meth, PRIMARY[s["ds"]], model))
                if r is None:
                    continue
                t += 1
                n += cond(r)
        return n, t
    j28 = lambda pid: sorted(j for (p, j) in store if p == pid)
    jl = lambda pid: [""]
    lora_main_ids = [LORA[p][0] for p in LORA_MAIN]
    H = {}
    fi = lambda r: r["fits"] and r["identified"]
    n1, t1 = count(range(5), j28, "ce", "M_human_bayes", fi)
    nid, _ = count(range(5), j28, "ce", "M_human_bayes", lambda r: r["identified"])
    nfit, _ = count(range(5), j28, "ce", "M_human_bayes", lambda r: r["fits"])
    bs = [fit_idx[(pid, j, "ce", PRIMARY[store[(pid, j)]["ds"]], "M_human_bayes")]["b"] for pid in range(5) for j in j28(pid)]
    bs_id = [fit_idx[(pid, j, "ce", PRIMARY[store[(pid, j)]["ds"]], "M_human_bayes")]["b"] for pid in range(5) for j in j28(pid)
             if fi(fit_idx[(pid, j, "ce", PRIMARY[store[(pid, j)]["ds"]], "M_human_bayes")])]
    med_b = float(np.nanmedian(bs))
    nfree, _ = count(range(5), j28, "ce", "M_free", fi)
    H["H79-1"] = dict(ce_fits_and_identified=n1, of=t1, ce_identified=nid, ce_fits=nfit, median_b_all=med_b,
                      median_b_fits_and_identified=float(np.median(bs_id)) if bs_id else None, ce_fits_and_identified_M_free=nfree,
                      holds=bool(n1 >= 15 and 0.40 <= med_b <= 1.10))
    p_fi, p_t = count(range(5), j28, "pearson", "M_human_bayes", fi)
    pl_fi, pl_t = count(lora_main_ids, jl, "pearson", "M_human_bayes", fi)
    beat28 = sum(r["ce_beats"] for r in tests_f1 if r["quantity"] == "excess_at_Nmax" and r["comparator"] == "pearson")
    beatl = sum(r["ce_beats"] for r in tests_f2 if r["quantity"] == "excess_at_Nmax" and r["comparator"] == "pearson")
    H["H79-2"] = dict(pearson_fits_and_identified_exp28=p_fi, of_exp28=p_t, pearson_fits_and_identified_lora=pl_fi, of_lora=pl_t,
                      ce_beats_pearson_excess_exp28=beat28, of_exp28_tests=25, ce_beats_pearson_excess_lora=beatl, of_lora_tests=5,
                      holds=bool(p_fi < 5 and pl_fi == 0 and beat28 >= 20 and beatl == 5))
    ce_cl = [c for c in closures if c["method"] == "ce"]
    pe_cl = [c for c in closures if c["method"] == "pearson" and c["ordinal_K_ge_3"]]
    H["H79-3"] = dict(ce_closure_ge_75=sum(c["closure_vs_lovo"] >= 0.75 for c in ce_cl), of_ce=len(ce_cl),
                      pearson_closure_lt_55_ordinal=sum(c["closure_vs_lovo"] < 0.55 for c in pe_cl), of_pearson_ordinal=len(pe_cl),
                      holds=bool(all(c["closure_vs_lovo"] >= 0.75 for c in ce_cl) and all(c["closure_vs_lovo"] < 0.55 for c in pe_cl)))
    b20, tb = count(list(range(5)) + lora_main_ids, lambda pid: j28(pid) if pid < 5 else [""], "pearson_logit_cal", "M_human_bayes",
                    lambda r: np.isfinite(r["b"]) and r["b"] > 0.20)
    plc_fi, _ = count(list(range(5)) + lora_main_ids, lambda pid: j28(pid) if pid < 5 else [""], "pearson_logit_cal", "M_human_bayes", fi)
    allt = tests_f1 + tests_f2
    H["H79-4"] = dict(pearson_logit_cal_b_gt_020=b20, of=tb, pearson_logit_cal_fits_and_identified=plc_fi,
                      ce_beats_plc_excess=sum(r["ce_beats"] for r in allt if r["comparator"] == "pearson_logit_cal" and r["quantity"] == "excess_at_Nmax"),
                      plc_beats_ce_excess=sum(r["comparator_beats"] for r in allt if r["comparator"] == "pearson_logit_cal" and r["quantity"] == "excess_at_Nmax"),
                      ce_beats_plc_c_irr=sum(r["ce_beats"] for r in allt if r["comparator"] == "pearson_logit_cal" and r["quantity"] == "c_irr"),
                      plc_beats_ce_c_irr=sum(r["comparator_beats"] for r in allt if r["comparator"] == "pearson_logit_cal" and r["quantity"] == "c_irr"),
                      of_tests_each=30, note="no numeric pass threshold in PROTOCOL.md; descriptive")
    rm_ok, rm_t = count(lora_main_ids, jl, "ce", "M_human_bayes", lambda r: r["rel_rmse"] <= 0.10)
    rm_free, _ = count(lora_main_ids, jl, "ce", "M_free", lambda r: r["rel_rmse"] <= 0.10)
    H["success_rule"] = dict(lora_ce_rel_rmse_le_010=rm_ok, of=rm_t, lora_ce_rel_rmse_le_010_M_free=rm_free,
                             success=bool(H["H79-1"]["holds"] and H["H79-2"]["holds"] and rm_ok >= 3),
                             downgrade_to_learning_curves=bool(nid < 15 or rm_ok < 3))

    # ---------------- write
    def wcsv(name, rows):
        with open(RES / name, "w", newline="") as fh:
            fields = list(dict.fromkeys(k for r in rows for k in r))
            w = csv.DictWriter(fh, fieldnames=fields, restval="", lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: g(v) for k, v in r.items()})
    wcsv("human_floors.csv", floors_rows)
    wcsv("curve_points.csv", curves)
    wcsv("fits.csv", fits)
    wcsv("holm_tests.csv", tests_f1 + tests_f2)
    wcsv("lovo_sensitivity_c_irr.csv", sens)
    wcsv("h79_3_closure.csv", closures)
    wcsv("hs2_cross_source_consistency.csv", consistency)
    (RES / "hypotheses.json").write_text(json.dumps(H, indent=1, sort_keys=True, default=float) + "\n")
    print(json.dumps(H, indent=1, sort_keys=True, default=float))


if __name__ == "__main__":
    main()
