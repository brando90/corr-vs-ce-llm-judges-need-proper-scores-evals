#!/usr/bin/env python3
"""Experiment 78 (12-01-2026) main analysis: matched-rule, equal-label-budget re-score of Experiments 26, 28 and 29/24/25.

Usage (from the repository root, after scripts/fetch_and_verify_inputs.py and scripts/check_exp29_bundle_equivalence.py):
    OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES="" python experiments/78_*/scripts/run_exp78.py [--out results]

Everything follows PROTOCOL.md (frozen before this script was written). Outputs (CSV/JSON only, no timestamps, byte-identical on
reruns): scores_s1.csv, scores_s2.csv, scores_s3.csv, tests.csv, e2_interpolation.csv, hypotheses.json, run_summary.json,
parity_prior_experiments.csv, draw_counts.csv.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib78 as L  # noqa: E402

EXP = Path(__file__).resolve().parents[1]
ROOT = EXP.parents[1]
BUILD = EXP / "_build"
EXPS = ROOT / "experiments"
E21 = next(EXPS.glob("21_fresh_task_families_*"))
E24 = next(EXPS.glob("24_trained_open_weight_judge_helpsteer2_*"))
E25 = next(EXPS.glob("25_helpsteer2_lora_scale_*"))
E26 = next(EXPS.glob("26_five_new_frontier_judges_*"))
E28 = next(EXPS.glob("28_public_rating_sets_*"))
E29 = next(EXPS.glob("29_four_objectives_*"))


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sys.path.insert(0, str(E28 / "analysis"))
lib28 = _load(E28 / "analysis" / "lib28.py", "lib28")       # Exp 28 transforms, folds, training draws (identical seeds)
rc26 = _load(E26 / "analysis" / "recheck.py", "recheck26")  # Exp 26 schedule (identical seeds)

S1_JUDGES = ("gpt-6-astra", "claude-opus-5-5", "kimi-k3", "glm-5.3", "deepseek-v4.1-flash")
S1_PARITY_JUDGES = ("qwen", "claude")                       # Exp 21 judges (secondary parity check, outside every family)
S2_JUDGES = ("claude-opus-5-5", "deepseek-v4.1-flash", "glm-5.3", "gpt-6-astra", "kimi-k3")
S2_DATASETS = ("chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990")
S1_BUDGETS = {1: (4, 8, 16, 32, 64, 128), 2: (4, 8, 16, 32, 64, 128, 256)}
S2_BUDGETS = {1: (4, 8, 16, 32, 64, 128, 256), 5: (10, 20, 40, 80, 160, 320)}
FR_METHODS = ("raw_judge", "uniform", "train_hist", "ce_fit", "matched_proper_fit", "pearson_fit", "pearson_4bin_cal",
              "pearson_logit_cal_sameB", "pearson_logit_cal_splitB")
DRAWS = 200

# S3 panels in sorted (panel name, depth) order -> panel_id (PROTOCOL.md Section 6)
S3_PANELS = (
    ("alpha2_qwen", 1), ("chaos3_llama", 1), ("chaos3_qwen", 1), ("chaos3_qwen", 5), ("dices3_llama", 1),
    ("dices3_qwen", 1), ("hs2_llama", 1), ("hs2_qwen", 1), ("hs2_qwen", 2),
)
S3_SPEC = {
    "alpha2_qwen": dict(suite="alpha2", npz=E29 / "results" / "alpha2_qwen_predictions.npz", objs=("ce", "rps", "pearson"),
                        model="Qwen3-4B-Instruct-2507 LoRA (Exp 29)"),
    "chaos3_llama": dict(suite="chaos3", npz=E29 / "results" / "chaos3_llama_predictions.npz", objs=("ce", "rps", "pearson"),
                         model="Llama-3.1-8B-Instruct LoRA (Exp 29)"),
    "chaos3_qwen": dict(suite="chaos3", npz=E29 / "results" / "chaos3_qwen_predictions.npz", objs=("ce", "rps", "pearson"),
                        model="Qwen3-4B-Instruct-2507 LoRA (Exp 29)"),
    "dices3_llama": dict(suite="dices3", npz=E29 / "results" / "dices3_llama_predictions.npz", objs=("ce", "rps", "pearson"),
                         model="Llama-3.1-8B-Instruct LoRA (Exp 29)"),
    "dices3_qwen": dict(suite="dices3", npz=E29 / "results" / "dices3_qwen_predictions.npz", objs=("ce", "rps", "pearson"),
                        model="Qwen3-4B-Instruct-2507 LoRA (Exp 29)"),
    # PROTOCOL.md 3.3: hs2_qwen CE and Pearson from the Exp 24 archive, rps from the Exp 29 hs2_qwen_extra archive
    "hs2_qwen": dict(suite="hs2", npz=E24 / "results" / "predictions.npz", extra=E29 / "results" / "hs2_qwen_extra_predictions.npz",
                     objs=("ce", "rps", "pearson"), model="Qwen3-4B-Instruct-2507 LoRA (Exp 24; rps objective from Exp 29)"),
    "hs2_llama": dict(suite="hs2_llama", npz=E25 / "results" / "llama31_8b_predictions.npz", objs=("ce", "pearson"),
                      model="Llama-3.1-8B-Instruct LoRA (Exp 25 Study B)"),
}
F3_PANELS = (("chaos3_qwen", 1), ("chaos3_qwen", 5), ("alpha2_qwen", 1), ("dices3_qwen", 1), ("hs2_qwen", 1),
             ("chaos3_llama", 1), ("dices3_llama", 1), ("hs2_llama", 1))
E2_LABELS = (24, 48, 96, 192, 384, 768, 1536)


# ================================================================================================ S1 / S2 frontier engine
def _fit_select(Q, S, it, cc, d, scores, rule):
    """Selections on the training ratings (draw-vectorized). Q [N,27,K], it [R,n], cc [R,n,K] rating counts (d per item)."""
    n = it.shape[1]
    qq = Q[it]                                                     # [R,n,27,K]
    ce_loss = -(cc[:, :, None, :] * np.log(qq)).sum(-1).sum(1) / (n * d)
    if rule == "brier":
        ml = (d * (qq * qq).sum(-1) - 2.0 * (qq * cc[:, :, None, :]).sum(-1) + d).sum(1) / (n * d)
    else:
        f = qq.cumsum(-1)[..., :-1]
        g = (cc / d).cumsum(-1)[:, :, None, :-1]
        ml = (f * f + g * (1 - 2 * f)).mean(-1).mean(1)
    ce = lib28.first_min(ce_loss)
    mp = lib28.first_min(ml)
    pe, fb = _pearson_select(S[it], (cc * scores).sum(-1) / d)
    return ce, mp, pe, fb


def _pearson_select(m, y):
    """m [R,n,27] expected score of each transform, y [R,n] item mean training rating. Exp 26/28 rule: earliest transform
    within 1e-12 of the max Pearson r; all-undefined -> identity transform 0 (fallback flag returned)."""
    mc = m - m.mean(1, keepdims=True)
    yc = y - y.mean(1, keepdims=True)
    norm = np.linalg.norm(mc, axis=1) * np.linalg.norm(yc, axis=1)[:, None]
    valid = (np.ptp(m, axis=1) > L.TOL) & (np.ptp(y, axis=1)[:, None] > L.TOL) & (norm > 0)
    rho = np.divide((mc * yc[:, :, None]).sum(1), norm, out=np.full(norm.shape, -np.inf), where=valid)
    sel = (rho >= rho.max(-1, keepdims=True) - L.TOL).argmax(-1)
    fb = ~valid.any(-1)
    sel[fb] = 0
    return sel, fb


def _pcal(S, test, sel, it, cc, K):
    """Exp 28 pcal: 4 quantile bins of the Pearson-selected expected score, add-0.5 histogram per bin (lib28 lines 114-125)."""
    R, n, _ = cc.shape
    tot = cc.sum(1)
    h = (tot + 0.5) / (tot.sum(-1, keepdims=True) + 0.5 * K)
    mtr = S[it][np.arange(R)[:, None], np.arange(n)[None, :], sel[:, None]]
    mte = S[test][:, sel].T
    edges = np.quantile(mtr, [0.25, 0.5, 0.75], axis=1).T
    btr = (mtr[:, :, None] > edges[:, None, :]).sum(-1)
    bte = (mte[:, :, None] > edges[:, None, :]).sum(-1)
    onehot = (btr[:, :, None] == np.arange(4)).astype(float)
    cnt = np.einsum("rnb,rnk->rbk", onehot, cc)
    tot_b = cnt.sum(-1, keepdims=True)
    pb = np.where(tot_b > 0, (cnt + 0.5) / (tot_b + 0.5 * K), h[:, None, :])
    return pb[np.arange(R)[:, None], bte], h


def _logit_cal(S, test, sel, it_cal, cc_cal, d, K):
    """Continuous Pearson-then-calibrate: per draw, fit the 1D scalar_cal map (lambda 0.2) of the selected transform's expected
    score on the calibration items, apply to the test items. Returns q [R,E,K] and the count of fits with grad-norm >= 1e-6."""
    R = it_cal.shape[0]
    out = np.empty((R, len(test), K))
    bad = 0
    for r in range(R):
        m_cal = S[it_cal[r], sel[r]]
        th, mu, sd, g = L.fit_scalar_fixed(m_cal, cc_cal[r] / d)
        bad += g >= L.GNORM_OK
        out[r] = L.apply_scalar_m(th, S[test, sel[r]], mu, sd, K)
    return out, bad


PARITY_METHODS = ("ce_fit", "pearson_fit", "raw_judge", "uniform", "train_hist", "pearson_4bin_cal")


def _score_block(q, h, scores, parity):
    """q [R,E,K] forecasts (floored here). Returns draw-averaged per-item stats and the per-draw expected scores.
    For the methods Exps 26/28 also report, the unfloored rps/ce/tvd (their convention) is kept for a parity check."""
    qf = L.floor_probs(q)
    oh = np.stack([L.onehot_scores(qf, r).mean(0) for r in L.RULES])        # [3,E,K]
    un = np.stack([lib28.score(q, h[None])[..., j].mean(0) for j in range(3)]) if parity else np.zeros((3, q.shape[1]))
    return dict(oh=oh, tvd=L.tvd(qf, h[None]).mean(0), w=L.mode_weights(qf).mean(0), mu_draw=qf @ scores, unfl=un)


def frontier_job(args):
    """One (suite, dataset, judge, d) job of Suites S1/S2 over all folds and budgets."""
    suite, dataset, judge, d = args
    if suite == "S1":
        P, Y, fam = _s1_data(judge)
        N, K = P.shape
        counts = np.stack([np.bincount(y, minlength=K) for y in Y]).astype(float)
        folds = fam
        fold_ids = sorted(set(fam))
        budgets = S1_BUDGETS[d]
        rule = "nrps"
    else:
        P, counts, groups, k = _s2_data(dataset, judge)
        N, K = P.shape
        folds = lib28.folds_of(groups, k)
        fold_ids = list(range(lib28.FOLDS))
        budgets = S2_BUDGETS[d]
        rule = L.matched_rule(dataset)
    scores = np.arange(K, dtype=float)
    h = counts / counts.sum(1, keepdims=True)
    Q = lib28.transforms(P)
    S = Q @ scores
    nB, nM = len(budgets), len(FR_METHODS)
    oh = np.zeros((nB, nM, 3, N, K))
    tv = np.zeros((nB, nM, N))
    w = np.zeros((nB, nM, N, K))
    mu_draw = np.zeros((nB, nM, DRAWS, N))
    unfl = np.zeros((nB, nM, 3, N))
    flags = {k_: np.zeros(nB, dtype=int) for k_ in ("pearson_fallback", "splitB_select_fallback", "splitB_n_lt_4",
                                                     "sameB_cal_nonconverged", "splitB_cal_nonconverged", "fits")}
    for fi, f in enumerate(fold_ids):
        test = np.flatnonzero(folds == f)
        if suite == "S1":
            sched = [rc26.schedule(fam, f, r) for r in range(DRAWS)]
            order = np.stack([s[0] for s in sched])
            coin = np.stack([s[1] for s in sched])
        else:
            pool = np.flatnonzero(folds != f)
            order, c = lib28.draw_training(counts, pool, d, k, f, DRAWS)
        for bi, B in enumerate(budgets):
            n = B // d
            it = order[:, :n]
            if suite == "S1":
                if d == 2:
                    rat = Y[it]                                                     # [R,n,2]
                else:
                    rat = Y[it, coin[:, :n]][..., None]                             # [R,n,1]
                cc = (rat[..., None] == np.arange(K)).sum(2).astype(float)          # [R,n,K]
            else:
                cc = c[:, :n]
            ce, mp, pe, fb = _fit_select(Q, S, it, cc, d, scores, rule)
            flags["pearson_fallback"][bi] += int(fb.sum())
            flags["fits"][bi] += DRAWS
            qs = {"raw_judge": np.broadcast_to(Q[test][:, 0, :], (DRAWS, len(test), K)),
                  "uniform": np.full((DRAWS, len(test), K), 1.0 / K)}
            tot = cc.sum(1)
            qs["train_hist"] = np.broadcast_to(((tot + 0.5) / (tot.sum(-1, keepdims=True) + 0.5 * K))[:, None, :],
                                               (DRAWS, len(test), K))
            for name, ix in (("ce_fit", ce), ("matched_proper_fit", mp), ("pearson_fit", pe)):
                qs[name] = Q[test][:, ix, :].transpose(1, 0, 2)
            qs["pearson_4bin_cal"], _ = _pcal(S, test, pe, it, cc, K)
            qs["pearson_logit_cal_sameB"], bad = _logit_cal(S, test, pe, it, cc, d, K)
            flags["sameB_cal_nonconverged"][bi] += bad
            if n >= 4:
                h1 = n // 2
                pe1, fb1 = _pearson_select(S[it[:, :h1]], (cc[:, :h1] * scores).sum(-1) / d)
                flags["splitB_select_fallback"][bi] += int(fb1.sum())
                qs["pearson_logit_cal_splitB"], bad = _logit_cal(S, test, pe1, it[:, h1:], cc[:, h1:], d, K)
                flags["splitB_cal_nonconverged"][bi] += bad
            else:                                                                    # n < 4: falls back to sameB (flagged)
                flags["splitB_n_lt_4"][bi] += DRAWS
                qs["pearson_logit_cal_splitB"] = qs["pearson_logit_cal_sameB"]
            for mi, name in enumerate(FR_METHODS):
                sb = _score_block(np.asarray(qs[name]), h[test], scores, name in PARITY_METHODS)
                oh[bi, mi][:, test] = sb["oh"]
                tv[bi, mi, test] = sb["tvd"]
                w[bi, mi, test] = sb["w"]
                mu_draw[bi, mi][:, test] = sb["mu_draw"]
                unfl[bi, mi][:, test] = sb["unfl"]
    # correlations across all held-out tasks, per draw index (each task's forecast from its own fold's draw r)
    hm = h @ scores
    corr = np.zeros((nB, nM, 4))
    for bi in range(nB):
        for mi in range(nM):
            pr = np.array([L.safe_pearson(mu_draw[bi, mi, r], hm) for r in range(DRAWS)])
            sp = np.array([L.safe_spearman(mu_draw[bi, mi, r], hm) for r in range(DRAWS)])
            corr[bi, mi] = (np.nanmean(pr) if np.isfinite(pr).any() else np.nan, int(np.isnan(pr).sum()),
                            np.nanmean(sp) if np.isfinite(sp).any() else np.nan, int(np.isnan(sp).sum()))
    return dict(key=args, budgets=budgets, oh=oh, tvd=tv, w=w, mu=mu_draw.mean(2), corr=corr, flags=flags, unfl=unfl,
                h=h, counts=counts, n_folds=len(fold_ids))


_S1 = {}


def _s1_data(judge):
    if not _S1:
        man = [json.loads(x) for x in (E26 / "forecasts" / "manifest.jsonl").read_text().splitlines()]
        lab = {r["id"]: r["ratings"] for r in map(json.loads, (BUILD / "unt" / "labels.jsonl").read_text().splitlines())}
        ids = [m["id"] for m in man]
        _S1["ids"] = ids
        _S1["fam"] = np.array([m["assignment"] for m in man])
        _S1["Y"] = np.array([lab[i] for i in ids])
        rows = list(csv.DictReader(open(E26 / "forecasts" / "forecasts.csv"))) + \
            list(csv.DictReader(open(E21 / "short_answers" / "forecasts.csv")))
        _S1["rows"] = rows
    by = {r["id"]: [float(r[f"p{k}"]) for k in range(6)] for r in _S1["rows"] if r["judge"] == judge}
    return np.array([by[i] for i in _S1["ids"]]), _S1["Y"], _S1["fam"]


_S2 = {}


def _s2_data(dataset, judge):
    if not _S2:
        _S2["labels"] = json.loads((BUILD / "exp28_out" / "labels.json").read_text())
        fc = {}
        for r in csv.DictReader(open(E28 / "forecasts" / "forecasts_11-23-2026.csv")):
            fc.setdefault((r["id"].split("/")[0], r["judge"]), {})[r["id"]] = (
                r["status"], [float(r[f"p{j}"]) for j in range(3) if r[f"p{j}"] != ""])
        _S2["fc"] = fc
    labels = _S2["labels"]
    ids = [i for i in labels if i.startswith(dataset + "/")]
    counts = np.array([labels[i]["counts"] for i in ids], float)
    groups = [labels[i]["group"] for i in ids]
    f = _S2["fc"][(dataset, judge)]
    P = np.array([f[i][1] for i in ids])
    return P, counts, groups, lib28.DATASETS[dataset]


def s2_status():
    _s2_data(S2_DATASETS[0], S2_JUDGES[0])
    out = {}
    for (ds, j), f in sorted(_S2["fc"].items()):
        st = [v[0] for v in f.values()]
        out[f"{ds}|{j}"] = {"items": len(st), "valid": st.count("valid"), "invalid_uniform": len(st) - st.count("valid")}
    return out


# ============================================================================================================= S3 engine
_S3 = {}


def _s3_init():
    if _S3:
        return
    b29 = json.loads((BUILD / "exp29_bundle.json").read_text())
    _S3["suites"] = dict(b29["suites"])
    b25 = json.loads((BUILD / "exp25_bundle.json").read_text())
    st = b25["studies"]["llama31_8b"]
    items = b25["items"]
    for it in items:
        it["counts"] = [int(c) for c in np.bincount(it["votes"], minlength=5)]
        it["group_key"] = it["prompt_sha256"]
    _S3["suites"]["hs2_llama"] = {"name": "hs2_llama", "K": 5, "budgets_d1": st["budgets"], "splits": st["splits"],
                                  "items": items, "draws": st["draws"]}
    _S3["npz"] = {}


def _npz(path):
    if path not in _S3["npz"]:
        _S3["npz"][path] = np.load(path)
    return _S3["npz"][path]


def _emp_targets(suite_name, draw, ids, depth, K):
    out = np.zeros((len(ids), K))
    if suite_name.startswith("hs2"):
        for k, iid in enumerate(ids):
            v = draw["sampled_vote_pairs"][str(iid)][:depth]          # depth 1: first vote (Exp 24/29); depth 2: both votes
            for x in v:
                out[k, int(x)] += 1.0 / depth
        return out
    for k, iid in enumerate(ids):
        for x in draw["sampled_votes_5"][str(iid)][:depth]:
            out[k, int(x)] += 1.0 / depth
    return out


def s3_objs(pname, depth):
    """Objectives stored for this panel and depth (the Exp 24 d = 2 HelpSteer2 runs hold CE and Pearson only)."""
    return ("ce", "pearson") if (pname, depth) == ("hs2_qwen", 2) else S3_SPEC[pname]["objs"]


def s3_methods(objs):
    m = ["uniform", "training_histogram", "all_dev_histogram", "base_raw", "base_scalar_cal", "base_logit_cal"]
    for o in objs:
        m += [f"{o}_raw", f"{o}_scalar_cal", f"{o}_logit_cal"]
    return m


def s3_job(args):
    """One (panel, depth, b_total, draw) of Suite S3: rebuild Exp 29's method forecasts, floor, score."""
    pname, depth, b_tot, draw_id = args
    _s3_init()
    sp = S3_SPEC[pname]
    suite = _S3["suites"][sp["suite"]]
    K = int(suite["K"])
    test_ids = list(suite["splits"]["test_ids"])
    counts = np.stack([np.asarray(suite["items"][i]["counts"], float) for i in test_ids])
    h = counts / counts.sum(1, keepdims=True)
    draw = suite["draws"][draw_id]
    n_tr, n_va, n_ca = (b_tot // 2) // depth, (b_tot // 4) // depth, (b_tot // 4) // depth
    tr, va, ca = draw["train_order"][:n_tr], draw["val_order"][:n_va], draw["cal_order"][:n_ca]
    p_tr = _emp_targets(sp["suite"], draw, tr, depth, K)
    p_va = _emp_targets(sp["suite"], draw, va, depth, K)
    p_ca = _emp_targets(sp["suite"], draw, ca, depth, K)
    tr_hist = (p_tr.sum(0) + 0.5) / (p_tr.sum() + 0.5 * K)
    dev = p_tr.sum(0) + p_va.sum(0) + p_ca.sum(0)
    dev_hist = (dev + 0.5) / (dev.sum() + 0.5 * K)
    npz = _npz(sp["npz"])
    base_all = L.renorm(npz["base_probs"])
    E = len(test_ids)
    labels = {"uniform": 0, "training_histogram": depth * n_tr, "all_dev_histogram": depth * (n_tr + n_va + n_ca),
              "base_raw": 0, "base_scalar_cal": depth * n_ca, "base_logit_cal": depth * n_ca}
    q = {"uniform": np.full((E, K), 1.0 / K), "training_histogram": np.broadcast_to(tr_hist, (E, K)).copy(),
         "all_dev_histogram": np.broadcast_to(dev_hist, (E, K)).copy(), "base_raw": base_all[test_ids]}
    meta = []
    for use_log, reg in ((False, "scalar_cal"), (True, "logit_cal")):
        q[f"base_{reg}"], mt = L.fit_and_apply_cv(base_all[ca], p_ca, base_all[test_ids], use_log)
        meta.append((f"base_{reg}", mt))
    for o in s3_objs(pname, depth):
        kp = f"draw{draw_id}_d{depth}_B{b_tot}_{o}"
        src = npz if f"{kp}_cal" in npz.files else _npz(sp["extra"])
        q_cal, q_test = L.renorm(src[f"{kp}_cal"]), L.renorm(src[f"{kp}_test"])
        assert q_cal.shape == (n_ca, K) and q_test.shape == (E, K), (kp, q_cal.shape, q_test.shape)
        q[f"{o}_raw"] = q_test
        labels[f"{o}_raw"] = depth * (n_tr + n_va)
        for use_log, reg in ((False, "scalar_cal"), (True, "logit_cal")):
            q[f"{o}_{reg}"], mt = L.fit_and_apply_cv(q_cal, p_ca, q_test, use_log)
            labels[f"{o}_{reg}"] = depth * (n_tr + n_va + n_ca)
            meta.append((f"{o}_{reg}", mt))
    methods = s3_methods(s3_objs(pname, depth))
    scores = np.arange(K, dtype=float)
    oh = np.zeros((len(methods), 3, E, K))
    tv = np.zeros((len(methods), E))
    w = np.zeros((len(methods), E, K))
    mu = np.zeros((len(methods), E))
    for mi, mname in enumerate(methods):
        qf = L.floor_probs(q[mname])
        for ri, rule in enumerate(L.RULES):
            oh[mi, ri] = L.onehot_scores(qf, rule)
        tv[mi] = L.tvd(qf, h)
        w[mi] = L.mode_weights(qf)
        mu[mi] = qf @ scores
    return dict(key=args, oh=oh, tvd=tv, w=w, mu=mu, labels=[labels[m] for m in methods],
                cal_nonconverged=sum(int(not mt["final_converged"]) for _, mt in meta),
                cal_fits=len(meta), lambdas={nm: mt["selected_lambda"] for nm, mt in meta})


def s3_ground_truth(pname):
    _s3_init()
    sp = S3_SPEC[pname]
    suite = _S3["suites"][sp["suite"]]
    test_ids = list(suite["splits"]["test_ids"])
    counts = np.stack([np.asarray(suite["items"][i]["counts"], float) for i in test_ids])
    groups = [suite["items"][i]["group_key"] for i in test_ids]
    subset = [suite["items"][i].get("subset", "") for i in test_ids]
    budgets = {1: suite["budgets_d1"], 2: [64, 256, 1024], 5: suite.get("budgets_d5", [])}
    return counts, groups, np.array(subset), budgets, len(suite["draws"])


# ================================================================================================================ driver
B_SENS = 40000   # NOT pre-registered: sensitivity bootstrap size with p-value resolution 2/40001 (see results.md)


def _sens_extra(point, boots4k, boots40k):
    """Non-pre-registered sensitivity: (a) the same percentile/p rule with 40,000 draws (own seed stream, key 40);
    (b) a normal-approximation two-sided p from the 4,000-draw bootstrap standard error."""
    from scipy.stats import norm
    _, lo, hi, p = L.paired_summary(point, boots40k)
    se = float(np.std(boots4k, ddof=1))
    pn = float(2 * norm.sf(abs(point) / se)) if se > 0 else (1.0 if point == 0 else 0.0)
    return dict(sens40k_ci95_lo=lo, sens40k_ci95_hi=hi, sens40k_p_raw=p, sensnorm_p_raw=pn)

def _write(path: Path, rows: list[dict]):
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: L.fmt(v) for k, v in r.items()})


def _panel_stats(oh, tvd_, w, mu, h, counts, scores):
    """Per-item metric arrays for one (budget, method): oh [3,N,K] draw-averaged one-hot scores."""
    out = {r: L.item_score(oh[ri], h) for ri, r in enumerate(L.RULES)}
    out["tvd"] = tvd_
    out["ind_accuracy"] = (w * h).sum(-1)
    out["top1_agreement"] = (w * L.mode_weights(h)).sum(-1)
    out["bias"] = mu - h @ scores
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=EXP / "results")
    ap.add_argument("--workers", type=int, default=int(os.environ.get("EXP78_WORKERS", "48")))
    a = ap.parse_args()
    out = a.out
    out.mkdir(parents=True, exist_ok=True)

    # ---- input gate (PROTOCOL.md Section 3): every pinned file must verify; the Exp 29 bundle byte pin may be waived only by
    # the functional-equivalence gate (documented deviation; see scripts/check_exp29_bundle_equivalence.py)
    rec = json.loads((EXP / "results" / "input_sha256.json").read_text())
    failed = [r["file"] for r in rec["rows"] if not r["ok"]]
    waivable = {r for r in failed if r.startswith("_build/exp29_bundle.json") or r.startswith("data_manifest.json")}
    if set(failed) - waivable:
        sys.exit(f"input SHA-256 failures: {sorted(set(failed) - waivable)}")
    s3_deviation = bool(waivable)
    run_s3 = True
    if s3_deviation:
        eq = json.loads((EXP / "results" / "exp29_bundle_equivalence.json").read_text())
        run_s3 = bool(eq["pass"])
        print("WARNING: Exp 29 bundle SHA-256 pin not reproduced on this host; S3 gated by functional equivalence:",
              "PASS" if run_s3 else "FAIL", flush=True)
        if not run_s3:
            sys.exit("Exp 29 bundle equivalence gate failed; S3 cannot run")

    # ---- S1 / S2 jobs
    jobs = [("S1", "unt", j, d) for d in (1, 2) for j in S1_JUDGES + S1_PARITY_JUDGES]
    jobs += [("S2", ds, j, d) for ds in S2_DATASETS for j in S2_JUDGES for d in (1, 5)]
    s3_jobs = []
    if run_s3:
        _s3_init()
        for pname, depth in S3_PANELS:
            _, _, _, budgets, nd = s3_ground_truth(pname)
            for b in budgets[depth]:
                for dr in range(nd):
                    s3_jobs.append((pname, depth, int(b), dr))
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        fr = list(ex.map(frontier_job, jobs, chunksize=1))
        s3 = list(ex.map(s3_job, s3_jobs, chunksize=2)) if run_s3 else []
    print("compute done", len(fr), "frontier jobs,", len(s3), "S3 jobs", flush=True)

    tests, score_rows = [], {"S1": [], "S2": []}
    parity_rows = []
    # ------------------------------------------------------------------------------------------------- S1 / S2 assembly
    s1_meta = _s1_data(S1_JUDGES[0])
    s1_fam = s1_meta[2]
    s2_groups = {}
    for ds in S2_DATASETS:
        _, _, g, _ = _s2_data(ds, S2_JUDGES[0])
        s2_groups[ds] = g
    panel_ids = {"S1": {("unt", 1): 0, ("unt", 2): 1},
                 "S2": {k: i for i, k in enumerate(sorted((ds, d) for ds in S2_DATASETS for d in (1, 5)))}}
    boots = {}
    for suite in ("S1", "S2"):
        for (ds, d), pid in panel_ids[suite].items():
            groups = s1_fam if suite == "S1" else s2_groups[ds]
            inv, sizes = L.group_index(groups)
            rng = L.boot_rng(0 if suite == "S1" else 1, pid)
            gc = rng.multinomial(len(sizes), np.full(len(sizes), 1.0 / len(sizes)), size=L.B_BOOT).astype(float)
            boots[(suite, ds, d)] = (inv, sizes, gc, pid)
    item_stats = {}
    for res in fr:
        suite, ds, judge, d = res["key"]
        K = res["h"].shape[1]
        scores = np.arange(K, dtype=float)
        rule = "nrps" if suite == "S1" else L.matched_rule(ds)
        inv, sizes, gc, pid = boots[(suite, ds, d)]
        for bi, B in enumerate(res["budgets"]):
            for mi, m in enumerate(FR_METHODS):
                st = _panel_stats(res["oh"][bi, mi], res["tvd"][bi, mi], res["w"][bi, mi], res["mu"][bi, mi], res["h"],
                                  res["counts"], scores)
                item_stats[(suite, ds, judge, d, B, m)] = st
                c = res["corr"][bi, mi]
                fl = res["flags"]
                score_rows[suite].append(dict(
                    suite=suite, dataset=ds, judge=judge, d=d, B=B, method=m, primary_rule=rule,
                    labels_used=0 if m in ("raw_judge", "uniform") else B, n_items=len(res["h"]), n_groups=len(sizes),
                    n_folds=res["n_folds"], n_training_draws=DRAWS,
                    nrps=st["nrps"].mean(), ce=st["ce"].mean(), tvd=st["tvd"].mean(), brier=st["brier"].mean(),
                    spearman=c[2], pearson=c[0], ind_accuracy=st["ind_accuracy"].mean(),
                    top1_agreement=st["top1_agreement"].mean(), mean_bias=st["bias"].mean(),
                    spearman_undefined_draws=int(c[3]), pearson_undefined_draws=int(c[1]),
                    pearson_select_fallback_draws=int(fl["pearson_fallback"][bi]) if m in (
                        "pearson_fit", "pearson_4bin_cal", "pearson_logit_cal_sameB") else 0,
                    splitB_select_fallback_draws=int(fl["splitB_select_fallback"][bi]) if m == "pearson_logit_cal_splitB" else 0,
                    splitB_n_lt_4_draws=int(fl["splitB_n_lt_4"][bi]) if m == "pearson_logit_cal_splitB" else 0,
                    cal_nonconverged_fits=int(fl["sameB_cal_nonconverged"][bi]) if m == "pearson_logit_cal_sameB" else (
                        int(fl["splitB_cal_nonconverged"][bi]) if m == "pearson_logit_cal_splitB" else 0),
                    total_fold_draws=int(fl["fits"][bi])))
                if m in PARITY_METHODS:
                    parity_rows.append(dict(suite=suite, dataset=ds, judge=judge, d=d, B=B, method=m,
                                            rps_unfloored=res["unfl"][bi, mi, 0].mean(), ce_unfloored=res["unfl"][bi, mi, 1].mean(),
                                            tvd_unfloored=res["unfl"][bi, mi, 2].mean()))

    big = {}

    def fr_test(suite, ds, judge, d, B, target, comp, metric, family, hyps):
        inv, sizes, gc, pid = boots[(suite, ds, d)]
        x = item_stats[(suite, ds, judge, d, B, target)][metric]
        y = item_stats[(suite, ds, judge, d, B, comp)][metric]
        diff = y - x
        gsum = L.group_sums(diff, inv, len(sizes))
        bt = L.cluster_ratio_boot(gsum, gc, sizes)
        pt, lo, hi, p = L.paired_summary(diff.mean(), bt)
        sens = {}
        if family != "secondary":
            if (suite, ds, d) not in big:
                rng40 = L.boot_rng(0 if suite == "S1" else 1, pid, extra=40)
                big[(suite, ds, d)] = rng40.multinomial(len(sizes), np.full(len(sizes), 1.0 / len(sizes)), size=B_SENS).astype(float)
            sens = _sens_extra(pt, bt, L.cluster_ratio_boot(gsum, big[(suite, ds, d)], sizes))
        row = dict(family=family, hypotheses=hyps, suite=suite, panel=f"{ds}|d{d}", dataset=ds, model=judge, d=d, B=B,
                   target=target, comparator=comp, metric=metric, delta_comparator_minus_target=pt, ci95_lo=lo, ci95_hi=hi,
                   p_raw=p, n_items=len(diff), n_clusters=len(sizes), n_boot=L.B_BOOT, resampling="cluster: " + (
                       "homework assignment" if suite == "S1" else "prompt/image group"))
        row.update(sens)
        if suite == "S1":   # Exp 21/26 overlap-adjusted paired t_9 interval over the 10 assignment folds (secondary)
            fm = np.array([diff[s1_fam == f].mean() for f in sorted(set(s1_fam))])
            mu_, lo_, hi_, _ = rc26.interval(fm)
            row.update(t9_lo=lo_, t9_hi=hi_)
        else:
            row.update(t9_lo=float("nan"), t9_hi=float("nan"))
        return row

    # ---- families F1, F2, F4 and the S1/S2 secondary tests
    for ds in S2_DATASETS:
        rule = L.matched_rule(ds)
        for j in S2_JUDGES:
            for d in (1, 5):
                for B in S2_BUDGETS[d]:
                    for comp in ("pearson_fit", "pearson_logit_cal_sameB", "pearson_logit_cal_splitB", "pearson_4bin_cal",
                                 "matched_proper_fit", "train_hist", "raw_judge", "uniform"):
                        for metric in (rule, "ce") if rule == "brier" else (rule,):
                            fam = "secondary"
                            hyps = ""
                            if d == 1 and metric == rule:
                                if comp in ("pearson_fit", "pearson_logit_cal_sameB"):
                                    fam = "F1"
                                elif comp == "pearson_logit_cal_splitB":
                                    fam = "F4"
                            if fam != "secondary":
                                hs = []
                                if comp == "pearson_fit" and B >= 16:
                                    hs.append("H78-1")
                                if comp in ("pearson_logit_cal_sameB", "pearson_logit_cal_splitB") and B in (8, 16, 32):
                                    hs.append("H78-2")
                                if comp == "pearson_logit_cal_sameB" and B >= 64:
                                    hs.append("H78-3" if ds != "chaosnli_alphanli" else "H78-3-alphaNLI-control")
                                if comp == "pearson_fit" and B >= 64:
                                    hs.append("H78-4")
                                hyps = ";".join(hs)
                            tests.append(fr_test("S2", ds, j, d, B, "ce_fit", comp, metric, fam, hyps))
    for j in S1_JUDGES + S1_PARITY_JUDGES:
        for d in (1, 2):
            for B in S1_BUDGETS[d]:
                for comp in ("pearson_fit", "pearson_logit_cal_sameB", "pearson_logit_cal_splitB", "pearson_4bin_cal",
                             "matched_proper_fit", "train_hist", "raw_judge", "uniform"):
                    fam, hyps = "secondary", ""
                    if j in S1_JUDGES and d == 2:
                        if comp in ("pearson_fit", "pearson_logit_cal_sameB"):
                            fam = "F2"
                            if comp == "pearson_logit_cal_sameB" and B >= 64:
                                hyps = "H78-3"
                        elif comp == "pearson_logit_cal_splitB" and B >= 8:
                            fam = "F4"
                    tests.append(fr_test("S1", "unt", j, d, B, "ce_fit", comp, "nrps", fam, hyps))

    # ---- S2 secondary two-stage cluster + rater-resampling bootstrap on the F1/F4 comparisons (primary rule, d = 1)
    rater_rows = []
    for ds in S2_DATASETS:
        rule = L.matched_rule(ds)
        pid = panel_ids["S2"][(ds, 1)]
        inv, sizes, _, _ = boots[("S2", ds, 1)]
        rng = L.boot_rng(1, pid, extra=9)
        gc2 = rng.multinomial(len(sizes), np.full(len(sizes), 1.0 / len(sizes)), size=L.B_BOOT).astype(float)
        res0 = next(r for r in fr if r["key"] == ("S2", ds, S2_JUDGES[0], 1))
        counts = res0["counts"].astype(int)
        ph = np.zeros((L.B_BOOT, len(counts), counts.shape[1]))
        for i, c in enumerate(counts):
            ph[:, i] = rng.multinomial(int(c.sum()), c / c.sum(), size=L.B_BOOT) / c.sum()
        ri = L.RULES.index(rule)
        w_items = gc2[:, inv]                                       # [B, N] cluster multiplicity of each item
        den = gc2 @ sizes
        for res in fr:
            if res["key"][0] != "S2" or res["key"][1] != ds or res["key"][3] != 1:
                continue
            j = res["key"][2]
            for bi, B in enumerate(res["budgets"]):
                x_oh = res["oh"][bi, FR_METHODS.index("ce_fit"), ri]
                for comp in ("pearson_fit", "pearson_logit_cal_sameB", "pearson_logit_cal_splitB"):
                    y_oh = res["oh"][bi, FR_METHODS.index(comp), ri]
                    dif_b = ((y_oh - x_oh)[None] * ph).sum(-1)              # [B, N] per-item diff under resampled raters
                    bt = (w_items * dif_b).sum(1) / den
                    pt = L.item_score(y_oh - x_oh, res["h"]).mean()
                    pt_, lo, hi, p = L.paired_summary(pt, bt)
                    rater_rows.append(dict(dataset=ds, model=j, d=1, B=B, target="ce_fit", comparator=comp, metric=rule,
                                           delta_comparator_minus_target=pt_, ci95_lo_two_stage=lo, ci95_hi_two_stage=hi,
                                           p_raw_two_stage=p, n_boot=L.B_BOOT))

    # ---------------------------------------------------------------------------------------------------------- S3 assembly
    s3_rows, e2_rows, draw_rows = [], [], []
    s3_item = {}
    if run_s3:
        by_key = {r["key"]: r for r in s3}
        for pid, (pname, depth) in enumerate(S3_PANELS):
            counts, groups, subset, budgets, nd = s3_ground_truth(pname)
            K = counts.shape[1]
            scores = np.arange(K, dtype=float)
            h = counts / counts.sum(1, keepdims=True)
            hm = h @ scores
            inv, sizes = L.group_index(groups)
            rng = L.boot_rng(2, pid)
            gc = rng.multinomial(len(sizes), np.full(len(sizes), 1.0 / len(sizes)), size=L.B_BOOT).astype(float)
            dw = rng.multinomial(nd, np.full(nd, 1.0 / nd), size=L.B_BOOT) / nd
            methods = s3_methods(s3_objs(pname, depth))
            views = [(pname, np.ones(len(h), bool))]
            if pname.startswith("chaos3"):
                views += [(pname.replace("chaos3", "chaos3_snli"), subset == "snli"),
                          (pname.replace("chaos3", "chaos3_mnli"), subset == "mnli")]
            npz_keys = np.load(S3_SPEC[pname]["npz"]).files
            for B in budgets[depth]:
                rs = [by_key[(pname, depth, int(B), dr)] for dr in range(nd)]
                for o in s3_objs(pname, depth):
                    src = S3_SPEC[pname]["npz"] if f"draw0_d{depth}_B{B}_{o}_test" in npz_keys else S3_SPEC[pname]["extra"]
                    nd_o = sum(1 for dr in range(nd) if f"draw{dr}_d{depth}_B{B}_{o}_test" in np.load(src).files)
                    draw_rows.append(dict(panel=f"{pname}|d{depth}", archive=str(Path(src).relative_to(ROOT)), objective=o,
                                          b_total=B, draws_in_archive=nd_o, draws_scored=nd))
                for vname, mask in views:
                    rule = L.matched_rule(vname)
                    vinv, vsizes = L.group_index([g for g, mk in zip(groups, mask) if mk])
                    # columns of gc for the groups present in this view (groups are disjoint across SNLI/MNLI)
                    gnames = sorted(set(str(g) for g in groups))
                    vnames = sorted(set(str(g) for g, mk in zip(groups, mask) if mk))
                    cols = np.array([gnames.index(g) for g in vnames])
                    vgc = gc[:, cols]
                    for mi, m in enumerate(methods):
                        per_draw = {}
                        for ri, r in enumerate(L.RULES):
                            per_draw[r] = np.stack([L.item_score(x["oh"][mi, ri][mask], h[mask]) for x in rs])   # [D, Nv]
                        per_draw["tvd"] = np.stack([x["tvd"][mi][mask] for x in rs])
                        per_draw["ind_accuracy"] = np.stack([(x["w"][mi][mask] * h[mask]).sum(-1) for x in rs])
                        per_draw["top1_agreement"] = np.stack([(x["w"][mi][mask] * L.mode_weights(h[mask])).sum(-1) for x in rs])
                        per_draw["bias"] = np.stack([x["mu"][mi][mask] - hm[mask] for x in rs])
                        s3_item[(vname, depth, B, m)] = (per_draw, vinv, vsizes, vgc, dw)
                        pr = np.array([L.safe_pearson(x["mu"][mi][mask], hm[mask]) for x in rs])
                        sp = np.array([L.safe_spearman(x["mu"][mi][mask], hm[mask]) for x in rs])
                        s3_rows.append(dict(
                            suite="S3", panel=f"{pname}|d{depth}", view=vname, model=S3_SPEC[pname]["model"], d=depth,
                            b_total=B, method=m, primary_rule=rule, labels_used=rs[0]["labels"][mi], n_items=int(mask.sum()),
                            n_groups=len(vsizes), n_training_draws=nd,
                            nrps=per_draw["nrps"].mean(), ce=per_draw["ce"].mean(), tvd=per_draw["tvd"].mean(),
                            brier=per_draw["brier"].mean(),
                            spearman=np.nanmean(sp) if np.isfinite(sp).any() else np.nan,
                            pearson=np.nanmean(pr) if np.isfinite(pr).any() else np.nan,
                            ind_accuracy=per_draw["ind_accuracy"].mean(), top1_agreement=per_draw["top1_agreement"].mean(),
                            mean_bias=per_draw["bias"].mean(), spearman_undefined_draws=int(np.isnan(sp).sum()),
                            pearson_undefined_draws=int(np.isnan(pr).sum()),
                            cal_nonconverged_fits_panel_budget=sum(x["cal_nonconverged"] for x in rs),
                            cal_fits_panel_budget=sum(x["cal_fits"] for x in rs)))

        def s3_test(view, depth, B, target, comp, metric, family, hyps, B_comp=None):
            px, vinv, vsizes, vgc, dw = s3_item[(view, depth, B, target)]
            py = s3_item[(view, depth, B_comp or B, comp)][0]
            diff = py[metric] - px[metric]                                  # [D, Nv]
            gs = L.group_sums(diff, vinv, len(vsizes))
            bt = L.crossed_ratio_boot(gs, dw, vgc, vsizes)
            pt, lo, hi, p = L.paired_summary(diff.mean(), bt)
            sens = {}
            if family != "secondary":
                pkey = (view, depth)
                if pkey not in big:
                    pid_ = S3_PANELS.index((view, depth))
                    rng40 = L.boot_rng(2, pid_, extra=40)
                    big[pkey] = (rng40.multinomial(len(vsizes), np.full(len(vsizes), 1.0 / len(vsizes)), size=B_SENS).astype(float),
                                 rng40.multinomial(diff.shape[0], np.full(diff.shape[0], 1.0 / diff.shape[0]), size=B_SENS) / diff.shape[0])
                g40, d40 = big[pkey]
                sens = _sens_extra(pt, bt, L.crossed_ratio_boot(gs, d40, g40, vsizes))
            return dict(**sens, family=family, hypotheses=hyps, suite="S3", panel=f"{view}|d{depth}", dataset=view,
                        model=S3_SPEC[[k for k in S3_SPEC if view.replace("_snli", "").replace("_mnli", "") == k][0]]["model"],
                        d=depth, B=B, target=target, comparator=comp, metric=metric, delta_comparator_minus_target=pt,
                        ci95_lo=lo, ci95_hi=hi, p_raw=p, n_items=diff.shape[1], n_clusters=len(vsizes), n_boot=L.B_BOOT,
                        resampling=f"crossed: {diff.shape[0]} training draws x test groups", t9_lo=float("nan"),
                        t9_hi=float("nan"))

        for pid, (pname, depth) in enumerate(S3_PANELS):
            _, _, _, budgets, _ = s3_ground_truth(pname)
            in_f = (pname, depth) in F3_PANELS
            views = [pname] + ([pname.replace("chaos3", "chaos3_snli"), pname.replace("chaos3", "chaos3_mnli")]
                               if pname.startswith("chaos3") else [])
            for view in views:
                rule = L.matched_rule(view)
                for B in budgets[depth]:
                    for metric in (rule, "ce") if rule == "brier" else (rule,):
                        prim = in_f and view == pname and metric == rule
                        hb = B >= 64
                        k3 = not pname.startswith("alpha2")
                        h3 = ("H78-3" if k3 else "H78-3-alphaNLI-control") if hb else ""
                        tests.append(s3_test(view, depth, B, "ce_logit_cal", "pearson_logit_cal", metric,
                                             "F3" if prim else "secondary", h3 if prim else ""))
                        tests.append(s3_test(view, depth, B, "ce_raw", "pearson_logit_cal", metric,
                                             "F3" if prim else "secondary", ""))
                        tests.append(s3_test(view, depth, B, "ce_raw", "pearson_raw", metric, "F5" if prim else "secondary",
                                             ("H78-1;H78-4" if hb else "") if prim else ""))
                        for tgt, cmp_ in (("ce_logit_cal", "pearson_scalar_cal"), ("ce_scalar_cal", "pearson_scalar_cal"),
                                          ("ce_raw", "pearson_scalar_cal"), ("ce_raw", "base_raw"),
                                          ("ce_logit_cal", "base_logit_cal")):
                            tests.append(s3_test(view, depth, B, tgt, cmp_, metric, "secondary", ""))
                        if "rps" in s3_objs(pname, depth):
                            tests.append(s3_test(view, depth, B, "rps_logit_cal", "pearson_logit_cal", metric, "secondary", ""))
                            tests.append(s3_test(view, depth, B, "rps_raw", "pearson_raw", metric, "secondary", ""))
                # E2 equal-actual-labels: ce_raw at b_ce (0.75 b_ce labels = L) vs pearson_logit_cal log-linearly interpolated
                # between the two stored budgets bracketing L labels (secondary, outside every Holm family)
                if view != pname:
                    continue
                bl = sorted(int(b) for b in budgets[depth])
                for Lab in E2_LABELS:
                    b_ce = Lab * 4 // 3
                    if depth != 1 or b_ce not in bl or Lab < bl[0] or Lab > bl[-1]:
                        continue
                    lo_b = max(b for b in bl if b <= Lab)
                    hi_b = min(b for b in bl if b >= Lab)
                    wgt = 0.0 if lo_b == hi_b else (np.log(Lab) - np.log(lo_b)) / (np.log(hi_b) - np.log(lo_b))
                    px, vinv, vsizes, vgc, dw = s3_item[(view, depth, b_ce, "ce_raw")]
                    for metric in (rule, "ce") if rule == "brier" else (rule,):
                        y = (1 - wgt) * s3_item[(view, depth, lo_b, "pearson_logit_cal")][0][metric] + \
                            wgt * s3_item[(view, depth, hi_b, "pearson_logit_cal")][0][metric]
                        diff = y - px[metric]
                        bt = L.crossed_ratio_boot(L.group_sums(diff, vinv, len(vsizes)), dw, vgc, vsizes)
                        pt, lo, hi, p = L.paired_summary(diff.mean(), bt)
                        e2_rows.append(dict(panel=f"{view}|d{depth}", actual_labels=Lab, ce_raw_b_total=b_ce,
                                            pearson_logit_cal_b_lo=lo_b, pearson_logit_cal_b_hi=hi_b, interp_weight_hi=wgt,
                                            metric=metric, delta_pearson_logit_cal_minus_ce_raw=pt, ci95_lo=lo, ci95_hi=hi,
                                            p_raw=p, n_boot=L.B_BOOT))

    # ------------------------------------------------------------------------------------------------- Holm within family
    fam_sizes = {}
    for fam in ("F1", "F2", "F3", "F4", "F5"):
        idx = [i for i, t in enumerate(tests) if t["family"] == fam]
        fam_sizes[fam] = len(idx)
        adj = L.holm([tests[i]["p_raw"] for i in idx]) if idx else []
        for i, pa in zip(idx, adj):
            tests[i]["p_holm"] = float(pa)
    # secondary tests: Holm within the secondary set, labelled as such, never decision-bearing
    idx = [i for i, t in enumerate(tests) if t["family"] == "secondary"]
    adj = L.holm([tests[i]["p_raw"] for i in idx])
    for i, pa in zip(idx, adj):
        tests[i]["p_holm"] = float(pa)
    for t in tests:
        tb, cb = L.beats(t["delta_comparator_minus_target"], t["ci95_lo"], t["ci95_hi"], t["p_holm"])
        t["target_beats"] = tb
        t["comparator_beats"] = cb
        t["point_favors_target"] = t["delta_comparator_minus_target"] > 0

    hyp = evaluate_hypotheses(tests, item_stats, s3_rows, score_rows)
    # ---- NOT pre-registered: the same Holm families and decision rules with p-values of adequate resolution
    sens_hyp = {}
    for tag, pcol, lo_col, hi_col in (("sens40k", "sens40k_p_raw", "sens40k_ci95_lo", "sens40k_ci95_hi"),
                                      ("sensnorm", "sensnorm_p_raw", "ci95_lo", "ci95_hi")):
        for fam in ("F1", "F2", "F3", "F4", "F5"):
            idx = [i for i, t in enumerate(tests) if t["family"] == fam]
            for i, pa in zip(idx, L.holm([tests[i][pcol] for i in idx])):
                tests[i][f"{tag}_p_holm"] = float(pa)
                tb, cb = L.beats(tests[i]["delta_comparator_minus_target"], tests[i][lo_col], tests[i][hi_col], float(pa))
                tests[i][f"{tag}_target_beats"], tests[i][f"{tag}_comparator_beats"] = tb, cb
        shadow = [dict(t, target_beats=t[f"{tag}_target_beats"], comparator_beats=t[f"{tag}_comparator_beats"])
                  if t["family"] != "secondary" else t for t in tests]
        sens_hyp[tag] = evaluate_hypotheses(shadow, item_stats, s3_rows, score_rows)
    sens_hyp["note"] = ("NOT pre-registered. sens40k: identical tests, percentile interval and p rule, 40,000 cluster-bootstrap "
                        "draws (seed SeedSequence([20261201, 78, 40, suite_id, panel_id])), minimum p 2/40001. sensnorm: "
                        "normal-approximation two-sided p from the pre-registered 4,000-draw bootstrap standard error, with the "
                        "pre-registered 4,000-draw percentile interval. Holm within the same five families.")
    _write(out / "scores_s1.csv", score_rows["S1"])
    _write(out / "scores_s2.csv", score_rows["S2"])
    if s3_rows:
        _write(out / "scores_s3.csv", s3_rows)
        _write(out / "e2_interpolation.csv", e2_rows)
        _write(out / "draw_counts.csv", draw_rows)
    cols = ["family", "hypotheses", "suite", "panel", "dataset", "model", "d", "B", "target", "comparator", "metric",
            "delta_comparator_minus_target", "ci95_lo", "ci95_hi", "p_raw", "p_holm", "target_beats", "comparator_beats",
            "point_favors_target", "n_items", "n_clusters", "n_boot", "resampling", "t9_lo", "t9_hi",
            "sens40k_ci95_lo", "sens40k_ci95_hi", "sens40k_p_raw", "sens40k_p_holm", "sens40k_target_beats",
            "sens40k_comparator_beats", "sensnorm_p_raw", "sensnorm_p_holm", "sensnorm_target_beats", "sensnorm_comparator_beats"]
    _write(out / "tests.csv", [{c: t.get(c, "") for c in cols} for t in tests])
    (out / "hypotheses_sensitivity_not_preregistered.json").write_text(json.dumps(sens_hyp, indent=1, sort_keys=True) + "\n")
    _write(out / "tests_s2_rater_resampling.csv", rater_rows)
    _write(out / "parity_prior_experiments.csv", parity_rows)
    s3_lams = {}
    for x in s3:
        for k_, v in x["lambdas"].items():
            s3_lams.setdefault(k_, {}).setdefault(str(v), 0)
            s3_lams[k_][str(v)] += 1
    summary = {
        "protocol": "PROTOCOL.md (frozen 12-01-2026, commit e092800)", "bootstrap_draws": L.B_BOOT,
        "family_sizes": fam_sizes, "family_sizes_expected": {"F1": 350, "F2": 70, "F3": 94, "F4": 205, "F5": 47},
        "n_tests_total_families": sum(fam_sizes.values()),
        "smallest_attainable_holm_p_per_family": {f: min(1.0, m * 2.0 / (L.B_BOOT + 1)) for f, m in fam_sizes.items()},
        "smallest_attainable_raw_p": 2.0 / (L.B_BOOT + 1),
        "n_tests_secondary": sum(1 for t in tests if t["family"] == "secondary"),
        "s3_ran": run_s3, "s3_exp29_bundle_byte_pin_deviation": s3_deviation,
        "s2_forecast_status": s2_status(),
        "s3_selected_lambda_counts": s3_lams,
        "s3_calibrator_fits_nonconverged": sum(x["cal_nonconverged"] for x in s3),
        "s3_calibrator_fits_total": sum(x["cal_fits"] for x in s3),
        "frontier_calibrator_fits_nonconverged": {
            "sameB": int(sum(r["cal_nonconverged_fits"] for s in ("S1", "S2") for r in score_rows[s] if r["method"] == "pearson_logit_cal_sameB")),
            "splitB": int(sum(r["cal_nonconverged_fits"] for s in ("S1", "S2") for r in score_rows[s] if r["method"] == "pearson_logit_cal_splitB")),
            "fits_each": int(sum(r["total_fold_draws"] for s in ("S1", "S2") for r in score_rows[s] if r["method"] == "pearson_logit_cal_sameB"))},
    }
    (out / "run_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    (out / "hypotheses.json").write_text(json.dumps(hyp, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary["family_sizes"]), json.dumps({k: v.get("outcome") for k, v in hyp.items() if isinstance(v, dict)}))


def evaluate_hypotheses(tests, item_stats, s3_rows, score_rows):
    """PROTOCOL.md Section 7, applied mechanically to tests.csv."""
    def sel(fam, comp=None, target=None, pred=lambda t: True):
        return [t for t in tests if t["family"] == fam and (comp is None or t["comparator"] == comp)
                and (target is None or t["target"] == target) and pred(t)]

    out = {}
    # H78-1: S2 d=1 B in {16..256} (F1 vs pearson_fit) + S3 B_total >= 64 (F5)
    h1 = sel("F1", "pearson_fit", pred=lambda t: t["B"] >= 16) + sel("F5", pred=lambda t: t["B"] >= 64)
    n1 = len(h1)
    pt1 = sum(t["point_favors_target"] for t in h1)
    bt1 = sum(t["target_beats"] for t in h1)
    out["H78-1"] = dict(settings=n1, settings_expected=161, point_lower_ce=pt1, ce_beats=bt1,
                        pearson_beats=sum(t["comparator_beats"] for t in h1),
                        frac_point=pt1 / n1, frac_beats=bt1 / n1,
                        outcome="pass" if (pt1 / n1 >= 0.9 and bt1 / n1 >= 0.6) else "fail",
                        by_suite={s: dict(settings=len([t for t in h1 if t["suite"] == s]),
                                          ce_beats=sum(t["target_beats"] for t in h1 if t["suite"] == s),
                                          pearson_beats=sum(t["comparator_beats"] for t in h1 if t["suite"] == s),
                                          point_lower_ce=sum(t["point_favors_target"] for t in h1 if t["suite"] == s))
                                  for s in ("S2", "S3")})

    def label(frac_target, n, t_beats, c_beats, thr):
        if frac_target >= thr:
            return "pass"
        if c_beats > t_beats:
            return "fail, reversed"
        return "fail, inconclusive"

    # H78-2: S2 d=1, B in {8,16,32}, 75 settings each clause
    clauses = {}
    for name, fam, comp, thr in (("splitB", "F4", "pearson_logit_cal_splitB", 0.5), ("sameB", "F1", "pearson_logit_cal_sameB", 0.3)):
        ts = sel(fam, comp, pred=lambda t: t["suite"] == "S2" and t["B"] in (8, 16, 32))
        tb = sum(t["target_beats"] for t in ts)
        cb = sum(t["comparator_beats"] for t in ts)
        clauses[name] = dict(settings=len(ts), settings_expected=75, ce_beats=tb, pearson_then_cal_beats=cb,
                             neither=len(ts) - tb - cb, point_lower_ce=sum(t["point_favors_target"] for t in ts),
                             threshold=thr, frac_ce_beats=tb / len(ts), outcome=label(tb / len(ts), len(ts), tb, cb, thr))
    out["H78-2"] = dict(clauses=clauses, outcome=("pass" if all(c["outcome"] == "pass" for c in clauses.values()) else
                                                  "; ".join(f"{k}: {v['outcome']}" for k, v in clauses.items())))
    # H78-3: K >= 3 panels, B >= 64: S2 F1 sameB (d=1), S1 F2 sameB (d=2), S3 F3 E1
    ts = [t for t in tests if "H78-3" in t["hypotheses"].split(";")]
    tb = sum(t["target_beats"] for t in ts)
    cb = sum(t["comparator_beats"] for t in ts)
    alpha = [t for t in tests if "H78-3-alphaNLI-control" in t["hypotheses"].split(";")]
    ab_t = sum(t["target_beats"] for t in alpha)
    ab_c = sum(t["comparator_beats"] for t in alpha)
    ctrl_ok = (ab_t / len(alpha) < 0.2) and (ab_c / len(alpha) < 0.2) if alpha else None
    main_lab = label(tb / len(ts), len(ts), tb, cb, 0.5)
    out["H78-3"] = dict(settings=len(ts), ce_beats=tb, pearson_then_cal_beats=cb, neither=len(ts) - tb - cb,
                        point_lower_ce=sum(t["point_favors_target"] for t in ts), frac_ce_beats=tb / len(ts),
                        by_suite={s: dict(settings=len([t for t in ts if t["suite"] == s]),
                                          ce_beats=sum(t["target_beats"] for t in ts if t["suite"] == s),
                                          pearson_then_cal_beats=sum(t["comparator_beats"] for t in ts if t["suite"] == s))
                                  for s in ("S1", "S2", "S3")},
                        alphanli_control=dict(settings=len(alpha), ce_beats=ab_t, pearson_then_cal_beats=ab_c,
                                              near_zero_condition_met=ctrl_ok),
                        outcome_main_clause=main_lab,
                        outcome=("pass" if (main_lab == "pass" and ctrl_ok) else
                                 main_lab if main_lab != "pass" else "fail (alphaNLI control clause not met)"))
    # H78-4: settings at B >= 64 where CE beats raw Pearson (S2 F1 and S3 F5): |delta Spearman| and |delta top1| medians
    s3_by = {(r["view"], r["d"], r["b_total"], r["method"]): r for r in s3_rows}
    s2_by = {(r["dataset"], r["judge"], r["d"], r["B"], r["method"]): r for r in score_rows["S2"]}
    dsp, dtop = [], []
    for t in tests:
        if "H78-4" not in t["hypotheses"].split(";") or not t["target_beats"]:
            continue
        if t["suite"] == "S2":
            a_ = s2_by[(t["dataset"], t["model"], t["d"], t["B"], "ce_fit")]
            b_ = s2_by[(t["dataset"], t["model"], t["d"], t["B"], "pearson_fit")]
        else:
            a_ = s3_by[(t["dataset"], t["d"], t["B"], "ce_raw")]
            b_ = s3_by[(t["dataset"], t["d"], t["B"], "pearson_raw")]
        dsp.append(abs(a_["spearman"] - b_["spearman"]))
        dtop.append(abs(a_["top1_agreement"] - b_["top1_agreement"]))
    n_h4 = len([t for t in tests if "H78-4" in t["hypotheses"].split(";")])
    msp = float(np.nanmedian(dsp)) if dsp else float("nan")
    mtp = float(np.nanmedian(dtop)) if dtop else float("nan")
    out["H78-4"] = dict(candidate_settings=n_h4, settings_where_ce_beats=len(dsp), nan_spearman_diffs=int(np.isnan(dsp).sum()) if dsp else 0,
                        median_abs_delta_spearman=msp, median_abs_delta_top1=mtp,
                        outcome="pass" if (dsp and msp < 0.03 and mtp < 0.03) else "fail")
    # overall decision rule (PROTOCOL.md Section 7)
    o1, o2, o3 = out["H78-1"]["outcome"], out["H78-2"]["outcome"], out["H78-3"]["outcome"]
    p2, p3 = o2 == "pass", o3 == "pass"
    if p2 and p3:
        overall = "supports the strong training claim"
    elif o1 == "pass" and p2 and not p3:
        overall = "supports only the small-budget / single-stage claim"
    elif not p2 and not p3:
        overall = "does not support the equal-budget advantage over Pearson-then-calibrate"
    else:
        overall = "mixed / inconclusive overall"
    c2 = out["H78-2"]["clauses"]
    any_rev = any(v["outcome"] == "fail, reversed" for v in c2.values()) or out["H78-3"]["outcome_main_clause"] == "fail, reversed"
    any_inc = any(v["outcome"] == "fail, inconclusive" for v in c2.values()) or out["H78-3"]["outcome_main_clause"] == "fail, inconclusive"
    out["overall"] = dict(decision=overall, any_clause_reversed=any_rev, any_clause_inconclusive=any_inc)
    return out


if __name__ == "__main__":
    main()
