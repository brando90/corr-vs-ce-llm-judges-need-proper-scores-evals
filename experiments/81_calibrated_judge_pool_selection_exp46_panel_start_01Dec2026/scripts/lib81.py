"""Experiment 81 library: data loader, one selection draw (Regimes R1/R2 two-way split, R3 three-way split), held-out metric panel,
paired bootstrap summaries, Holm families and hypothesis decisions. Protocol: ../PROTOCOL.md (commit e092800); open details fixed in
../ANALYSIS_DECISIONS.md before the first real-data run. CPU only, no model calls.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"  # identical floating-point results for any worker count

import csv
import glob
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
BUILD = EXP / "_build"
E46 = next((REPO / "experiments").glob("46_*"))
E28 = next((REPO / "experiments").glob("28_*"))
sys.path.insert(0, str(REPO / "src" / "judge_scores"))
from judge_scores import (apply_calibrator, base_rate_forecast, boot_p, boot_weights, fit_calibrator, floor_probs,  # noqa: E402
                          mode_weights, pct_ci, scores_vs_distribution)

SEED, EXPNO = 20261201, 81
SETS = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990", "summeval_consistency", "summeval_relevance"]
SET_IDX = {s: i for i, s in enumerate(SETS)}
NLI_DICES = SETS[:5]
SUMMEVAL = SETS[5:]
LABELS = {"chaosnli_snli": "ChaosNLI SNLI", "chaosnli_mnli": "ChaosNLI MNLI-m", "chaosnli_alphanli": "ChaosNLI alphaNLI",
          "dices350": "DICES-350", "dices990": "DICES-990", "summeval_consistency": "SummEval consistency",
          "summeval_relevance": "SummEval relevance"}
PRIMARY = {"chaosnli_snli": "brier", "chaosnli_mnli": "brier", "chaosnli_alphanli": "brier", "dices350": "nrps", "dices990": "nrps",
           "summeval_consistency": "nrps", "summeval_relevance": "nrps"}
FRONTIER = ["gpt-6-astra", "claude-opus-5-5", "kimi-k3", "glm-5.3", "deepseek-v4.1-flash"]
GEVAL = "g-eval-gpt-4|sampled20"
GRID = [10, 20, 40, 60]
R3_GRID = [10, 20, 40]
N_IDX = {10: 0, 20: 1, 40: 2, 60: 3}
# regime name -> (seed regime_idx, split kind, pool name). R2n and R3full are descriptive and reuse R2 / R3 seeds (ANALYSIS_DECISIONS D1).
REGIMES = {"R1": (0, "2way", "R1"), "R2": (1, "2way", "R2"), "R2n": (1, "2way", "R2n"), "R3": (2, "3way", "R2"),
           "R3full": (2, "3way", "R1")}
R_DRAWS, B_BOOT, B_OUTER, MIN_OUTER = 200, 4000, 4000, 1000
MIN_GROUPS_R3 = 5
PATHS_2WAY = ["path_A", "path_B", "path_C", "path_C_uncal", "path_D", "path_E", "random_pick"]
SEL = ["path_A", "path_B", "path_C", "path_D", "path_E", "random_pick"]
PATHS_3WAY = [f"{p}|{v}" for v in ("nocal", "pooled") for p in SEL]
METRICS = ["nrps", "ce", "tvd", "brier", "spearman", "pearson", "ind_accuracy", "top1_agreement"]


# ----------------------------------------------------------------------------------------------------------------- loading
def _read_forecasts():
    fc = {}
    for r in csv.DictReader(open(E28 / "forecasts" / "forecasts_11-23-2026.csv")):
        k = 2 if r["id"].startswith("chaosnli_alphanli") else 3
        fc.setdefault(r["judge"], {})[r["id"]] = (np.array([float(r[f"p{j}"]) for j in range(k)]), r["status"])
    for f in sorted(glob.glob(str(E46 / "localjudges" / "*.jsonl"))):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                fc.setdefault(r["judge"], {})[r["id"]] = (np.array(r["p"], float), r["status"])
    return fc


def r2_excluded():
    """Local entries whose overall invalid rate in experiments/46_*/qa/forecast_qa.json is >= 25 percent (PROTOCOL.md 4.1)."""
    qa = json.loads((E46 / "qa" / "forecast_qa.json").read_text())
    out = {}
    for v in qa["files"].values():
        if v["invalid_rate"] >= 0.25:
            for j in v["judges"]:
                out[j] = float(v["invalid_rate"])
    return out


def load(build: Path = BUILD):
    """-> {set: dict(K, ids, gid [N] ints over sorted group names, counts [N,K] int, Q [N,J,K] floored, invalid [N,J], judges, pools)}."""
    lab = json.loads((build / "e28prep" / "labels.json").read_text())
    sub = json.loads((E46 / "subset_ids.json").read_text())
    fc = _read_forecasts()
    excl = r2_excluded()
    assert sorted(excl) == ["llama3.2-1b|verbalized", "qwen2.5-0.5b|verbalized"], excl
    local = sorted(j for j in fc if "|" in j)
    assert len(local) == 12, local
    out = {}
    for s in SETS:
        if s in SUMMEVAL:
            z = np.load(build / "e23inputs" / f"{s}.npz", allow_pickle=False)
            pos = {str(i): k for k, i in enumerate(z["id"])}
            ids = [f"{s}::{i}" for i in sub[s]]
            rows = [pos[i] for i in sub[s]]
            counts = z["counts"][rows].astype(int)
            groups = [str(z["group"][r]) for r in rows]
            fc[GEVAL] = {**fc.get(GEVAL, {}), **{f"{s}::{i}": (z["native"][r].astype(float), "valid") for i, r in zip(sub[s], rows)}}
            judges = [GEVAL] + sorted(j for j in local if j.endswith("|native"))
        else:
            ids = list(sub[s])
            counts = np.array([lab[i]["counts"] for i in ids], dtype=int)
            groups = [str(lab[i]["group"]) for i in ids]
            judges = FRONTIER + local
        K = counts.shape[1]
        for j in judges:
            missing = [i for i in ids if i not in fc[j]]
            assert not missing, (s, j, len(missing))
        Q = np.stack([np.stack([fc[j][i][0] for j in judges]) for i in ids])
        assert Q.shape == (len(ids), len(judges), K) and np.allclose(Q.sum(-1), 1.0, atol=1e-6) and (Q >= 0).all()
        Q = floor_probs(Q / Q.sum(-1, keepdims=True))
        invalid = np.array([[fc[j][i][1] != "valid" for j in judges] for i in ids])
        ug = sorted(set(groups))
        gmap = {g: k for k, g in enumerate(ug)}
        pools = {"R1": list(range(len(judges))), "R2": [k for k, j in enumerate(judges) if j not in excl]}
        if s in NLI_DICES:
            pools["R2n"] = [k for k, j in enumerate(judges) if j in FRONTIER or j.endswith("|native")]
            assert len(pools["R1"]) == 17 and len(pools["R2"]) == 15 and len(pools["R2n"]) == 11
        else:
            assert len(pools["R1"]) == 7 and pools["R2"] == pools["R1"]
        out[s] = dict(K=K, ids=ids, gid=np.array([gmap[g] for g in groups]), group_names=ug, counts=counts, Q=Q, invalid=invalid,
                      judges=judges, pools=pools, rule=PRIMARY[s], index=SET_IDX[s])
    return out


# ----------------------------------------------------------------------------------------------------------------- helpers
def seed_draw(ridx, sidx, nidx, draw):
    return np.random.SeedSequence([SEED, EXPNO, 1, ridx, sidx, nidx, draw])


def seed_boot(ridx, sidx, nidx):
    return np.random.SeedSequence([SEED, EXPNO, 0, ridx, sidx, nidx])


def seed_outer(ridx, sidx, nidx, outer):
    return np.random.SeedSequence([SEED, EXPNO, 2, ridx, sidx, nidx, outer])


def pearson_or_neg_inf(x, y):
    """Selection statistic: undefined correlation (a constant vector) is minus infinity (Experiment 59 Amendment A1 (i))."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.std() < 1e-12 or y.std() < 1e-12:
        return -np.inf
    return float(np.corrcoef(x, y)[0, 1])


def spearman_or_neg_inf(x, y):
    return pearson_or_neg_inf(rankdata(x), rankdata(y))


def corr_or_nan(x, y):
    v = pearson_or_neg_inf(x, y)
    return v if np.isfinite(v) else np.nan


def single_ratings(rng, counts_rows):
    """One rating per row, uniform over the row's human ratings (counts [m, K] of integers)."""
    tot = counts_rows.sum(1)
    u = rng.integers(0, tot)
    return (np.cumsum(counts_rows, 1) <= u[:, None]).sum(1)


def split_sizes_3way(G):
    """precal = round_half_up(0.30 G), selection = floor(0.35 G), test = rest (exact integer arithmetic)."""
    npre = (6 * G + 10) // 20
    nsel = (7 * G) // 20
    return npre, nsel, G - npre - nsel


def group_folds(gid_L, rng, n_folds=3):
    """Folds over the unique groups of L: groups permuted, position mod n_folds (all items of a group in one fold)."""
    ug = np.unique(gid_L)
    perm = rng.permutation(len(ug))
    nf = min(n_folds, len(ug))
    fold_of = np.empty(len(ug), dtype=int)
    fold_of[perm] = np.arange(len(ug)) % nf
    return fold_of[np.searchsorted(ug, gid_L)], nf


def panel(q, h, K):
    """Held-out metric panel of forecasts q [m,K] against empirical rating distributions h [m,K] (items weighted equally)."""
    v = np.arange(K, dtype=float)
    mw = mode_weights(q)
    return dict(nrps=float(scores_vs_distribution(q, h, "nrps").mean()), ce=float(scores_vs_distribution(q, h, "ce").mean()),
                tvd=float(0.5 * np.abs(q - h).sum(1).mean()), brier=float(scores_vs_distribution(q, h, "brier").mean()),
                spearman=float(corr_or_nan(rankdata(q @ v), rankdata(h @ v))), pearson=float(corr_or_nan(q @ v, h @ v)),
                ind_accuracy=float((mw * h).sum(1).mean()), top1_agreement=float((mw * mode_weights(h)).sum(1).mean()))


# ----------------------------------------------------------------------------------------------------------------- one draw
def run_draw(d, pool, kind, n, rng, full=True, rows=None):
    """One random group-disjoint split, one labeled subsample and every selection path.

    d: one set from load(); pool: judge indices; kind: '2way' (R1/R2) or '3way' (R3); rows: optional expanded row index (outer
    group bootstrap; copies of a group stay together). Returns a dict, or dict(skipped=True) under the R3 small-part rule."""
    K, rule = d["K"], d["rule"]
    rows = np.arange(len(d["ids"])) if rows is None else rows
    gid, cnt, Q = d["gid"][rows], d["counts"][rows], d["Q"][rows]
    H = cnt / cnt.sum(1, keepdims=True)
    ug = np.unique(gid)
    perm = rng.permutation(len(ug))  # (1)
    G = len(ug)
    if kind == "2way":
        nP = G // 2
        partP = np.isin(gid, ug[perm[:nP]])
        idxP, idxT, idxPre = np.where(partP)[0], np.where(~partP)[0], None
        group_counts = (nP, G - nP)
    else:
        npre, nsel, ntest = split_sizes_3way(G)
        group_counts = (npre, nsel, ntest)
        if min(group_counts) < MIN_GROUPS_R3:
            return dict(skipped=True, groups_per_part=group_counts)
        part = np.empty(G, dtype=int)
        part[perm] = np.repeat([0, 1, 2], group_counts)
        prt = part[np.searchsorted(ug, gid)]
        idxPre, idxP, idxT = (np.where(prt == k)[0] for k in range(3))
        y_pre = single_ratings(rng, cnt[idxPre])  # (2)
    n_used = min(n, len(idxP))
    L = rng.choice(idxP, size=n_used, replace=False)  # (3)
    y = single_ratings(rng, cnt[L])  # (4)
    folds, nf = group_folds(gid[L], rng)  # (5)
    rpick = int(rng.integers(len(pool)))  # (6)
    onehot = np.eye(K)[y]
    labels = np.arange(K, dtype=float)
    HT = H[idxT]
    base = base_rate_forecast(cnt[idxP])
    base_T = float(scores_vs_distribution(np.tile(base, (len(idxT), 1)), HT, rule).mean())
    J = len(pool)
    st = {k: np.zeros(J) for k in ("corr", "spear", "raw", "acc", "cv")}
    fT = {}  # variant -> list of test forecasts per judge
    if kind == "2way":
        fT["cal"], fT["raw"] = [], []
    else:
        fT["nocal"], fT["pooled"] = [], []
        oh_pool = np.eye(K)[np.concatenate([y_pre, y])]
    for a, j in enumerate(pool):
        if kind == "2way":
            qL = Q[L, j]
            W = fit_calibrator(qL, onehot)
            fT["cal"].append(apply_calibrator(W, Q[idxT, j]))
            fT["raw"].append(Q[idxT, j])
        else:
            Wpre = fit_calibrator(Q[idxPre, j], np.eye(K)[y_pre])
            qL = apply_calibrator(Wpre, Q[L, j])
            fT["nocal"].append(apply_calibrator(Wpre, Q[idxT, j]))
            Wpool = fit_calibrator(Q[np.concatenate([idxPre, L]), j], oh_pool)
            fT["pooled"].append(apply_calibrator(Wpool, Q[idxT, j]))
        mu = qL @ labels
        st["corr"][a] = pearson_or_neg_inf(mu, y)
        st["spear"][a] = spearman_or_neg_inf(mu, y)
        st["raw"][a] = scores_vs_distribution(qL, onehot, rule).mean()
        st["acc"][a] = (mode_weights(qL) * onehot).sum(1).mean()
        if nf >= 2:
            s = np.zeros(n_used)
            for f in range(nf):
                te = folds == f
                s[te] = scores_vs_distribution(apply_calibrator(fit_calibrator(qL[~te], onehot[~te]), qL[te]), onehot[te], rule)
            st["cv"][a] = s.mean()
        else:
            st["cv"][a] = st["raw"][a]
    pick = {"path_A": int(np.argmax(st["corr"])), "path_B": int(np.argmin(st["cv"])), "path_C": int(np.argmin(st["raw"])),
            "path_D": int(np.argmax(st["acc"])), "path_E": int(np.argmax(st["spear"])), "random_pick": rpick}
    rec = dict(skipped=False, n_used=int(n_used), n_pool_items=int(len(idxP)), n_test_items=int(len(idxT)),
               n_precal_items=int(0 if idxPre is None else len(idxPre)), groups_per_part="/".join(map(str, group_counts)),
               path_B_fallback=int(nf < 2), base_risk_T=base_T)
    ST = {v: np.array([scores_vs_distribution(f, HT, rule).mean() for f in fs]) for v, fs in fT.items()}
    if kind == "2way":
        oracle = {"cal": int(np.argmin(ST["cal"]))}
        rec["oracle"] = d["judges"][pool[oracle["cal"]]]
        items = [(p, "cal") for p in SEL] + [("path_C_uncal", "raw")]
    else:
        oracle = {v: int(np.argmin(ST[v])) for v in ("nocal", "pooled")}
        rec["oracle|nocal"], rec["oracle|pooled"] = (d["judges"][pool[oracle[v]]] for v in ("nocal", "pooled"))
        items = [(f"{p}|{v}", v) for v in ("nocal", "pooled") for p in SEL]
    cache = {}
    for name, v in items:
        base_name = name.split("|")[0]
        a = pick["path_C" if base_name == "path_C_uncal" else base_name]
        ov = "cal" if v == "raw" else v
        S = float(ST[v][a])
        rec[f"{name}:pick"] = d["judges"][pool[a]]
        rec[f"{name}:S"] = S
        rec[f"{name}:regret"] = (S - float(ST[ov][oracle[ov]])) / base_T
        rec[f"{name}:is_oracle"] = int(a == oracle[ov])
        if full:
            if (a, v) not in cache:
                cache[(a, v)] = panel(fT[v][a], HT, K)
            for m, val in cache[(a, v)].items():
                rec[f"{name}:{m}"] = val
    return rec


def outer_rows(d, rng):
    """Two-stage outer bootstrap, stage 1: resample groups with replacement; each drawn group's rows repeated by its multiplicity."""
    G = len(d["group_names"])
    mult = np.bincount(rng.integers(0, G, G), minlength=G)
    by_g = [np.where(d["gid"] == g)[0] for g in range(G)]
    return np.concatenate([np.repeat(by_g[g], mult[g]) for g in range(G) if mult[g] > 0])


# ----------------------------------------------------------------------------------------------------------------- statistics
def holm(p):
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p, kind="stable")
    adj = np.empty(m)
    run = 0.0
    for r, j in enumerate(order):
        run = max(run, min(1.0, (m - r) * p[j]))
        adj[j] = run
    return adj


def boot_stats(v, W):
    """Mean, 95 percent percentile interval and the mean's bootstrap draws of per-draw values v under weights W (NaN-aware)."""
    v = np.asarray(v, float)
    ok = np.isfinite(v)
    if W is None or not ok.any():
        return np.nan, np.nan, np.nan, None
    num = W @ np.where(ok, v, 0.0)
    den = W @ ok.astype(float)
    draws = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    lo, hi = pct_ci(draws)
    return float(v[ok].mean()), lo, hi, draws


def secondary(diff_primary, diff_outer):
    """(S-a) percentile interval of single outer replications; (S-b) item-sampling interval for the mean (ANALYSIS_DECISIONS D4)."""
    dp, do = np.asarray(diff_primary, float), np.asarray(diff_outer, float)
    if len(do) < MIN_OUTER:
        return dict(n_outer=int(len(do)), sa_lo=np.nan, sa_hi=np.nan, sb_lo=np.nan, sb_hi=np.nan, outer_mean=np.nan)
    v_out, v_in = float(do.var(ddof=1)), float(dp.var(ddof=1))
    half = 1.959963984540054 * np.sqrt(max(0.0, v_out - v_in) + v_in / len(dp))
    return dict(n_outer=int(len(do)), sa_lo=float(np.percentile(do, 2.5)), sa_hi=float(np.percentile(do, 97.5)),
                sb_lo=float(dp.mean() - half), sb_hi=float(dp.mean() + half), outer_mean=float(do.mean()))


FAMILIES = {  # family -> (regime, X, Y, sets, budgets); every test is X versus Y on the per-draw regret difference X minus Y
    "F1": ("R2", "path_C", "path_A", SETS, GRID),
    "F2": ("R2", "path_B", "path_A", SETS, GRID),
    "F3": ("R3", "path_C|nocal", "path_A|nocal", SETS, R3_GRID),
    "F4": ("R2", "path_C", "path_B", SETS, GRID),
    "F5": ("R2", "path_C", "path_D", ["dices350", "dices990", "summeval_consistency", "summeval_relevance"], GRID),
    "F6": ("R2", "path_C", "random_pick", SETS, [20, 40, 60]),
}


def beats(row):
    """+1 if X beats Y, -1 if Y beats X, 0 otherwise (PROTOCOL.md Section 5; ANALYSIS_DECISIONS D4)."""
    sig = row["holm_p"] < 0.05
    if sig and row["mean_diff_regret"] < 0 and row["mean_diff_S"] < 0 and row["hi"] < 0:
        return 1
    if sig and row["mean_diff_regret"] > 0 and row["mean_diff_S"] > 0 and row["lo"] > 0:
        return -1
    return 0


def decide(pairs, cells):
    """pairs: list of family test rows (with holm_p and beats); cells: {(regime, set, n, path): mean regret}."""
    fam = {f: [r for r in pairs if r["family"] == f] for f in FAMILIES}
    cnt = lambda f, s: sum(1 for r in fam[f] if r["beats"] == s)  # noqa: E731
    pt_CB = sum(1 for s in SETS for n in GRID if cells[("R2", s, n, "path_C")] < cells[("R2", s, n, "path_B")])
    pt_CA = sum(1 for s in SETS for n in GRID if cells[("R2", s, n, "path_C")] < cells[("R2", s, n, "path_A")])
    pt_R3 = sum(1 for s in SETS for n in R3_GRID if cells[("R3", s, n, "path_C|nocal")] < cells[("R3", s, n, "path_A|nocal")])
    pt_CD = sum(1 for r in fam["F5"] if r["mean_diff_regret"] < 0)
    h1 = dict(point_C_lower_than_B=pt_CB, F4_C_beats_B=cnt("F4", 1), F4_B_beats_C=cnt("F4", -1), F6_random_beats_C=cnt("F6", -1),
              F6_C_beats_random=cnt("F6", 1), rule="point >= 18 of 28 AND F4 C beats B >= 10 AND F6 random_pick beats C = 0")
    h1["holds"] = pt_CB >= 18 and h1["F4_C_beats_B"] >= 10 and h1["F6_random_beats_C"] == 0
    h2 = dict(F1_C_beats_A=cnt("F1", 1), F1_A_beats_C=cnt("F1", -1), point_C_lower_than_A=pt_CA,
              rule="F1 settings where path_C beats path_A (formal 'beats') >= 14 of 28")
    h2["holds"] = h2["F1_C_beats_A"] >= 14
    h2["holds_if_point_reading"] = pt_CA >= 14
    h3 = dict(point_C_lower_than_A=pt_R3, F3_C_beats_A=cnt("F3", 1), F3_A_beats_C=cnt("F3", -1),
              rule="point >= 12 of 21 AND F3 C beats A >= 6 (Regime R3, no post-selection recalibration)")
    h3["holds"] = pt_R3 >= 12 and h3["F3_C_beats_A"] >= 6
    h4 = dict(point_C_lower_than_D=pt_CD, F5_C_beats_D=cnt("F5", 1), F5_D_beats_C=cnt("F5", -1), rule="point >= 12 of 16")
    h4["holds"] = pt_CD >= 12
    both_dirs = h2["F1_C_beats_A"] > 0 and h2["F1_A_beats_C"] > 0

    def verdict(h2_holds):
        if not h2_holds and not h3["holds"]:
            return "failure: Pearson-then-calibrate at least as good as proper-score selection for discrete judge selection"
        if h1["holds"] and (h2_holds or h3["holds"]) and not both_dirs:
            return "success for Mechanism M1"
        return "mixed / inconclusive"
    out = {"H81-1": h1, "H81-2": h2, "H81-3": h3, "H81-4": h4, "F1_has_significant_wins_both_directions": both_dirs,
           "verdict": verdict(h2["holds"]), "verdict_if_H81-2_read_by_point_count": verdict(h2["holds_if_point_reading"]),
           "verdict_precedence": "failure if H81-2 and H81-3 both fail; else success if H81-1 and (H81-2 or H81-3) and F1 has no "
                                 "Holm-significant wins in both directions; else mixed (ANALYSIS_DECISIONS D4)"}
    return out


def write_csv(path, rows, fields=None):
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: fmt(r.get(k, "")) for k in fields})


def fmt(v):
    if isinstance(v, (float, np.floating)):
        return f"{float(v):.10g}"
    if isinstance(v, (np.integer,)):
        return int(v)
    return v


__all__ = ["load", "run_draw", "outer_rows", "boot_weights", "boot_p", "holm", "decide", "secondary", "boot_stats"]
