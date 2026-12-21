#!/usr/bin/env python3
"""Exp 100 PRIMARY runner (confirmatory H4): forecasts for the analysis split and the selector analysis of PROTOCOL sections 4 and 6.

Metric order everywhere: RPS (ranked probability score), CE (cross-entropy), TVD (total variation distance), then Spearman, Pearson.

Subcommands
  status       go note, pins frozen, pilot result, registration commit
  selftest     CPU only: the whole primary pipeline on a synthetic stub with fake judges (no data, no model, no network). Safe anywhere.
  build-items  join the pinned raw releases to the frozen manifest for the ANALYSIS split (hash-checked), write judge inputs (no labels) and human counts apart.
  forecast     one judge over the analysis inputs (real model: go note + frozen pins + registration commit + a passed pilot record required).
  analyze      readiness gates, metric panel, selector bootstrap (RPS, Spearman, Pearson selectors; raw-RPS, CE, TVD regret), ONE confirmatory set, one Holm family of two, verdict.
               In a real mode it refuses any n, replicate count, split count, judge list, input file or registration commit that is not the registered one.
  analyze --secondary-unanimous --full-manifest <private full manifest> --out <own dir>   the registered descriptive secondary: the same analysis keeping only summaries on which all raters agree, written apart.

Design = PROTOCOL sections 4 and 6 (n = 100 distinct singly rated pool tasks, 1,000 source-group bootstrap replicates x 50 group-disjoint splits on the one set,
one randomly drawn human vote per labeled task (each summary has 2 or 3 rater votes, so the draw is real), random ties, probability floor 1e-6 applied once, +1 p-value floor, one Holm family of two).
This is a SELF-CONTAINED re-implementation of the S94 rep_task procedure (Exp 94 run_exp94.py) with real source-group ids, not the byte-identical
import-and-override wrapper of Exp 98 PROTOCOL 7 item 1; the differences are listed in PROTOCOL.md section 8. No calibrator (H3 is not computed here).
A real forecast needs the go note quoting Brando's go and the registration commit hash (run_exp100_pilot.require_go). This file never creates that note.
"""
from __future__ import annotations
import argparse, gzip, json, os, platform, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(HERE))
import exp100_lib as L
import exp100_pilot_lib as PL
import run_exp100_pilot as RP

PRIMARY_SEED = 20261411          # fixed in REGISTRATION.md before any output; the pilot gate seed is L.GATE_SEED = 20261410
N_LABELED = 100                  # PROTOCOL section 6: primary n; the run stops if a split cannot provide all 100
SPLITS_PER_REP = 50
REPS = 1000
CI_LEVEL = (2.5, 97.5)
SELECTORS = ("rps", "spearman", "pearson")
COMPARATORS = ("spearman", "pearson")     # correlation selectors compared with the RPS selector
TARGETS = ("rps", "ce", "tvd")            # raw-RPS regret is the primary; CE and TVD are the same selected judges scored on their own oracles
UNITS = {"rps": "RPS skill points (100 x regret / pool-half base-rate test RPS)", "ce": "nats", "tvd": "100 x TVD"}
SECONDARY_UNITS = {"recal_rps": "RPS skill points after per-judge logit-intercept recalibration (100 x regret / pool-half base-rate test RPS)",
                   "disc_auc": "100 x (best - selected) held-out AUC", "disc_spearman": "100 x (best - selected) held-out Spearman"}
GO_NOTE = RP.GO_NOTE
PINS = RP.PINS
G = {}


class ReadinessFailure(RuntimeError):
    pass


# ------------------------------------------------------------------------------------------------ one bootstrap replicate
def _pick(values, rng):
    """Maximizer with uniformly random ties (1e-12); undefined (all non-finite) = random pick. Returns (index, tied, undefined)."""
    v = np.asarray(values, float)
    m = np.max(v)
    if not np.isfinite(m):
        return int(rng.integers(len(v))), 0, 1
    c = np.where(v >= m - 1e-12)[0]
    return int(rng.choice(c)), int(len(c) > 1), 0


def prepare_set(P, C, groups):
    """P (N, J, K) FLOORED forecasts, C (N, K) vote counts, groups (N,). Precomputes per-item scores for the three targets."""
    P = np.asarray(P, float); C = np.asarray(C, float)
    L.check_forecasts(P, C, groups)
    N, J, K = P.shape
    H = C / C.sum(1, keepdims=True)
    Hb = np.broadcast_to(H[:, None, :], P.shape)
    grp = np.asarray(groups)
    ug = np.unique(grp)
    return dict(P=P, C=C, H=H, K=K, J=J, N=N, groups=grp, ug=ug, gi={g: np.where(grp == g)[0] for g in ug},
                xm=P @ np.arange(K, dtype=float), item=dict(rps=L.rps(P, Hb), ce=L.ce(P, Hb), tvd=L.tvd(P, Hb)))


# ------------------------------------------------------------------------------------------------ descriptive secondaries S2 (PROTOCOL section 6.6; cannot change the verdict)
LOGIT_BOUND = 10.0


def fit_logit_shift(p_fact, y, iters=60):
    """(a) Calibration control. Per judge, the one-parameter logit intercept shift d_j that maximizes the likelihood of the drawn votes on the labeled tasks:
    P'(factual) = sigmoid(logit(P(factual)) + d_j). p_fact (n, J) floored forecasts of 'factual', y (n,) in {0, 1} (1 = factual). Bisection on the monotone
    score equation sum(P' - y) = 0, clipped to [-10, 10] (a judge whose labeled votes are all one class gets the bound). Returns d (J,)."""
    z = np.log(p_fact) - np.log1p(-p_fact)
    lo = np.full(z.shape[1], -LOGIT_BOUND); hi = np.full(z.shape[1], LOGIT_BOUND)
    yv = np.asarray(y, float)[:, None]
    for _ in range(iters):
        mid = (lo + hi) / 2
        g = (1.0 / (1.0 + np.exp(-(z + mid))) - yv).sum(0)       # increasing in the shift
        hi = np.where(g > 0, mid, hi); lo = np.where(g > 0, lo, mid)
    return (lo + hi) / 2


def apply_logit_shift(P, delta):
    """P (..., J, 2) forecasts, delta (J,): shift the logit of P(factual) per judge and floor the result once. K = 2 only."""
    if P.shape[-1] != 2:
        raise ValueError("the intercept recalibration is defined for K = 2 only")
    p1 = P[..., 1]
    q1 = 1.0 / (1.0 + np.exp(-(np.log(p1) - np.log1p(-p1) + delta)))
    return L.floor_probs(np.stack([1.0 - q1, q1], -1))


def heldout_discrimination(xm_T, hT):
    """(b) Held-out discrimination of each judge on a test half. xm_T (nT, J) = P(factual), hT (nT, 2) vote shares [no, yes]. Returns (spearman (J,), auc (J,)) with NaN
    where undefined. Spearman: judge P(factual) against the test-half vote share of 'factual' (same definition as the metric panel). AUC: P(factual) of summaries with a
    majority of 'yes' votes against those with a majority of 'no' votes (ties 1-1 are left out of the AUC), average ranks for tied scores."""
    hy = hT[:, 1]
    rx = rankdata(xm_T, axis=0); rh = rankdata(hy)
    sx = rx.std(0); sh = rh.std()
    with np.errstate(invalid="ignore", divide="ignore"):
        sp = ((rx - rx.mean(0)) * (rh - rh.mean())[:, None]).mean(0) / (sx * sh)
    sp = np.where((sx < 1e-12) | (sh < 1e-12), np.nan, sp)
    pos, neg = hy > 0.5, hy < 0.5
    npos, nneg = int(pos.sum()), int(neg.sum())
    if npos == 0 or nneg == 0:
        return sp, np.full(xm_T.shape[1], np.nan)
    sub = pos | neg
    rs = rankdata(xm_T[sub], axis=0)
    auc = (rs[pos[sub]].sum(0) - npos * (npos + 1) / 2) / (npos * nneg)
    return sp, auc


def _mean_valid(xs):
    x = np.asarray(xs, float); x = x[np.isfinite(x)]
    return float(x.mean()) if len(x) else float("nan")


def rep_task(args):
    """One bootstrap replicate of one set: resample source groups, then SPLITS_PER_REP random group-disjoint pool/test splits.
    Returns the replicate MEANS over its splits of each selector's regret and of each paired difference (correlation minus RPS), plus diagnostics."""
    si, rep = args
    d = G["data"][G["sets"][si]]
    n_lab, n_splits = G["n"], G["splits"]
    P, C, H, K, J = d["P"], d["C"], d["H"], d["K"], d["J"]
    ug, gi, grp = d["ug"], d["gi"], d["groups"]
    rng = np.random.default_rng(np.random.SeedSequence([G["seed"], si, rep]))
    draw = ug[rng.integers(0, len(ug), len(ug))]
    mult = {}
    for g in draw:
        mult[g] = mult.get(g, 0) + 1
    uniq = np.array(sorted(mult))
    v = np.arange(K, dtype=float)
    reg = {t: {s: [] for s in SELECTORS} for t in TARGETS}
    ties = {s: 0 for s in SELECTORS}; undef = {s: 0 for s in SELECTORS}; n_used = []; picks = {s: [0] * J for s in SELECTORS}
    oracle_best = {t: [] for t in TARGETS}
    # descriptive secondaries (S2): own random stream, so the primary draws above and below are unchanged by them
    rng2 = np.random.default_rng(np.random.SeedSequence([G["seed"], si, rep, 2]))
    binary = (K == 2)
    rc = {s: [] for s in SELECTORS}; rc_picks = {s: [0] * J for s in SELECTORS}
    dis = {m: {s: [] for s in SELECTORS} for m in ("auc", "spearman")}
    for _ in range(n_splits):
        perm = uniq[rng.permutation(len(uniq))]
        poolg, testg = perm[: len(perm) // 2], perm[len(perm) // 2:]
        assert not (set(poolg.tolist()) & set(testg.tolist())), "pool and test halves share a source group"
        idxP = np.concatenate([np.repeat(gi[g], mult[g]) for g in poolg]); idxT = np.concatenate([np.repeat(gi[g], mult[g]) for g in testg])
        uP = np.unique(idxP)
        if len(uP) < n_lab:
            raise ReadinessFailure(f"set {G['sets'][si]} replicate {rep}: pool half has {len(uP)} distinct tasks, fewer than n={n_lab}")
        Li = rng.choice(uP, size=n_lab, replace=False)
        y = np.array([rng.choice(K, p=H[i]) for i in Li]); oh = np.eye(K)[y]
        assert not (set(grp[Li].tolist()) & set(grp[idxT].tolist())), "a labeled task shares a source group with the test half"
        qL = P[Li]
        rawL = L.rps(qL, oh[:, None, :]).mean(0)
        sp = np.array([L.rank_corr(qL[:, j] @ v, y.astype(float)) for j in range(J)])
        pe = np.array([L.rank_corr(qL[:, j] @ v, y.astype(float), True) for j in range(J)])
        pick = {}
        for name, vec in (("rps", -rawL), ("spearman", sp), ("pearson", pe)):
            pick[name], t, u = _pick(vec, rng)
            ties[name] += t; undef[name] += u; picks[name][pick[name]] += 1
        base = L.floor_probs(C[idxP].sum(0) / C[idxP].sum())
        bt = float(L.rps(np.broadcast_to(base, (len(idxT), K)), H[idxT]).mean())
        test = {t: d["item"][t][idxT].mean(0) for t in TARGETS}          # (J,) mean test risk per judge
        for t in TARGETS:
            best = float(test[t].min())
            oracle_best[t].append(best)
            norm = 100.0 / bt if t == "rps" else (1.0 if t == "ce" else 100.0)
            for s in SELECTORS:
                reg[t][s].append((float(test[t][pick[s]]) - best) * norm)
        if binary:
            # (a) calibration-controlled selection: per-judge logit intercept shift fitted on the 100 labeled (drawn) votes, applied to the labeled and the test forecasts,
            #     then the same three selectors and the RPS regret (same normalizer as the primary)
            delta = fit_logit_shift(qL[:, :, 1], y)
            qLr = apply_logit_shift(qL, delta)
            rawLr = L.rps(qLr, oh[:, None, :]).mean(0)
            spr = np.array([L.rank_corr(qLr[:, j] @ v, y.astype(float)) for j in range(J)])
            per = np.array([L.rank_corr(qLr[:, j] @ v, y.astype(float), True) for j in range(J)])
            testr = L.rps(apply_logit_shift(P[idxT], delta), H[idxT][:, None, :]).mean(0)
            for name, vec in (("rps", -rawLr), ("spearman", spr), ("pearson", per)):
                pr, _t, _u = _pick(vec, rng2); rc_picks[name][pr] += 1
                rc[name].append((float(testr[pr]) - float(testr.min())) * 100.0 / bt)
            # (b) held-out discrimination regret of the judges the PRIMARY selectors picked (points = 100 x (best - selected); higher AUC / Spearman is better)
            sp_t, auc_t = heldout_discrimination(d["xm"][idxT], H[idxT])
            for m, vals in (("spearman", sp_t), ("auc", auc_t)):
                ok = bool(np.isfinite(vals).all())
                for name in SELECTORS:
                    dis[m][name].append(100.0 * (float(vals.max()) - float(vals[pick[name]])) if ok else float("nan"))
        n_used.append(int(len(Li)))
    out = dict(set=G["sets"][si], rep=int(rep), n_used_min=int(min(n_used)), n_used_max=int(max(n_used)),
               ties={s: ties[s] / n_splits for s in SELECTORS}, undefined={s: undef[s] / n_splits for s in SELECTORS},
               pick_share={s: [c / n_splits for c in picks[s]] for s in SELECTORS})
    for t in TARGETS:
        out[f"regret_{t}"] = {s: float(np.mean(reg[t][s])) for s in SELECTORS}
        out[f"diff_{t}"] = {c: float(np.mean(np.array(reg[t][c]) - np.array(reg[t]["rps"]))) for c in COMPARATORS}   # positive favors RPS selection
    if binary:
        sec = {"recal_rps": dict(regret={s: _mean_valid(rc[s]) for s in SELECTORS},
                                 diff={c: _mean_valid(np.array(rc[c]) - np.array(rc["rps"])) for c in COMPARATORS},
                                 pick_share={s: [x / n_splits for x in rc_picks[s]] for s in SELECTORS})}
        for m in ("auc", "spearman"):
            sec[f"disc_{m}"] = dict(regret={s: _mean_valid(dis[m][s]) for s in SELECTORS},
                                    diff={c: _mean_valid(np.array(dis[m][c]) - np.array(dis[m]["rps"])) for c in COMPARATORS},
                                    n_valid_splits=int(np.isfinite(dis[m]["rps"]).sum()))
        out["secondary"] = sec
    return out


def _init(data, sets, seed, n, splits):
    G["data"], G["sets"], G["seed"], G["n"], G["splits"] = data, sets, seed, n, splits


def run_selector_bootstrap(data, sets=L.SETS, reps=REPS, splits=SPLITS_PER_REP, n=N_LABELED, seed=PRIMARY_SEED, workers=1, log=None):
    """data: {set: prepare_set(...)}. Returns {set: list of replicate dicts sorted by rep}. Same result for any worker count."""
    sets = tuple(sets)
    tasks = [(si, r) for si in range(len(sets)) for r in range(reps)]
    if workers <= 1:
        _init(data, sets, seed, n, splits)
        res = []
        for k, t in enumerate(tasks):
            res.append(rep_task(t))
            if log and (k + 1) % 100 == 0:
                log(f"replicates {k + 1}/{len(tasks)}")
    else:
        with Pool(workers, initializer=_init, initargs=(data, sets, seed, n, splits)) as pool:
            res = []
            for k, r in enumerate(pool.imap(rep_task, tasks, chunksize=4)):
                res.append(r)
                if log and (k + 1) % 100 == 0:
                    log(f"replicates {k + 1}/{len(tasks)}")
    out = {s: [] for s in sets}
    for r in res:
        out[r["set"]].append(r)
    for s in sets:
        out[s].sort(key=lambda r: r["rep"])
    return out


# ------------------------------------------------------------------------------------------------ summaries, Holm family, verdict
def pct(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return [float(np.percentile(x, CI_LEVEL[0])), float(np.percentile(x, CI_LEVEL[1]))] if len(x) else [None, None]


def summarize(boot):
    """Per set and comparator and target: mean difference over replicate means, percentile 95% interval, +1-floor two-sided p. Positive favors RPS selection."""
    out = {}
    for s, reps in boot.items():
        o = dict(n_replicates=len(reps), n_used_min=min(r["n_used_min"] for r in reps), n_used_max=max(r["n_used_max"] for r in reps),
                 tie_rate={k: float(np.mean([r["ties"][k] for r in reps])) for k in SELECTORS},
                 undefined_rate={k: float(np.mean([r["undefined"][k] for r in reps])) for k in SELECTORS},
                 mean_regret={t: {k: float(np.mean([r[f"regret_{t}"][k] for r in reps])) for k in SELECTORS} for t in TARGETS},
                 pick_share={k: np.mean([r["pick_share"][k] for r in reps], axis=0).tolist() for k in SELECTORS}, diff={})
        for t in TARGETS:
            for c in COMPARATORS:
                d = np.array([r[f"diff_{t}"][c] for r in reps])
                p_up, p_dn = L.bootstrap_p(d)
                lo, hi = pct(d)
                o["diff"][f"{t}|{c}"] = dict(mean=float(d.mean()), lo=lo, hi=hi, p_up=p_up, p_dn=p_dn, p_two_sided=float(L.two_sided_p(p_up, p_dn)), unit=UNITS[t])
        if all("secondary" in r for r in reps):      # S2 descriptive secondaries: same summary form, never in the Holm family, never in the verdict
            o["secondary"] = {}
            for name, unit in SECONDARY_UNITS.items():
                o["secondary"][name] = dict(unit=unit, mean_regret={k: _mean_valid([r["secondary"][name]["regret"][k] for r in reps]) for k in SELECTORS}, diff={})
                for c in COMPARATORS:
                    d = np.array([r["secondary"][name]["diff"][c] for r in reps]); dv = d[np.isfinite(d)]
                    if len(dv):
                        p_up, p_dn = L.bootstrap_p(dv); lo, hi = pct(dv)
                        o["secondary"][name]["diff"][c] = dict(mean=float(dv.mean()), lo=lo, hi=hi, p_two_sided=float(L.two_sided_p(p_up, p_dn)), n_replicates=int(len(dv)))
                if name == "recal_rps":
                    o["secondary"][name]["pick_share"] = {k: np.mean([r["secondary"][name]["pick_share"][k] for r in reps], axis=0).tolist() for k in SELECTORS}
        out[s] = o
    return out


def primary_cells(summ, target="rps", sets=(L.PRIMARY_SET,)):
    """The two primary tests: the one set x two comparators on raw-RPS regret (skill points). One Holm family of two."""
    return {(s, c): dict(mean=summ[s]["diff"][f"{target}|{c}"]["mean"], lo=summ[s]["diff"][f"{target}|{c}"]["lo"], hi=summ[s]["diff"][f"{target}|{c}"]["hi"],
                         p=summ[s]["diff"][f"{target}|{c}"]["p_two_sided"]) for s in sets for c in COMPARATORS}


def comparator_labels(cells, adj, margin=L.MARGIN_POINTS, alpha=0.05):
    """Per-comparator labels (PROTOCOL section 6.6); the headline never uses them."""
    labs = {}
    for c in COMPARATORS:
        ks = sorted(k for k in cells if k[1] == c)
        if any(adj[k] < alpha and cells[k]["mean"] < 0 for k in ks) or all(cells[k]["hi"] < margin for k in ks):
            labs[c] = "REFUTED"
        elif all(adj[k] < alpha and cells[k]["mean"] > 0 for k in ks):
            labs[c] = "CONFIRMED"
        else:
            labs[c] = "INCONCLUSIVE"
    return labs


def decide(summ, readiness_ok, pilot_ok, full_gate_status=None):
    """full_gate_status: status of the descriptive dominance gate on the full analysis split ('DOMINATED', 'NON-DOMINANT', ...). A REFUTED under DOMINATED becomes the
    headline INCONCLUSIVE with the descriptive label 'REFUTED-but-dominated' (exp100_lib.final_verdict, PROTOCOL section 6.4)."""
    cells = primary_cells(summ)
    keys = sorted(cells)
    adj = dict(zip(keys, [float(x) for x in L.holm([cells[k]["p"] for k in keys])]))
    raw_verdict = L.verdict(cells, readiness_ok=readiness_ok, pilot_ok=pilot_ok)
    verdict, dominated_label = L.final_verdict(raw_verdict, full_gate_status)
    secondary = {}
    for t in ("ce", "tvd"):   # same selected judges scored on CE and TVD: each target has its own Holm family of two; descriptive, never rescues the primary
        c2 = primary_cells(summ, target=t)
        k2 = sorted(c2)
        secondary[t] = dict(cells={f"{k[0]}|{k[1]}": c2[k] for k in k2}, holm_adjusted_p={f"{k[0]}|{k[1]}": float(a) for k, a in zip(k2, L.holm([c2[k]["p"] for k in k2]))})
    return dict(verdict=verdict, verdict_before_dominance_rule=raw_verdict, descriptive_label=dominated_label, full_analysis_gate_status=full_gate_status,
                holm_family="two tests: the one set (xsumfaith) x {Spearman, Pearson}, raw-RPS regret, alpha 0.05, two-sided with +1 floor",
                holm_adjusted_p={f"{k[0]}|{k[1]}": adj[k] for k in keys}, per_comparator=comparator_labels(cells, adj),
                cells={f"{k[0]}|{k[1]}": cells[k] for k in keys}, secondary_holm_families=secondary)


# ------------------------------------------------------------------------------------------------ readiness
def load_pilot_status(path):
    """(ok, note). ok only if the saved pilot result is a REAL pilot of the registered setup that passed: status PILOT_PASSED_non_dominant_pooled,
    all seven pinned judges in order, the registered pilot input and human-count files, the registered prompt template and code hashes."""
    if not path:
        return False, "no pilot result given"
    r = json.loads(Path(path).read_text())
    st = r.get("decision", {}).get("status")
    reg = RP.load_registration()
    pins = [j["model_id"] for j in RP.load_pins()["judges"]]
    checks = {"status": st == "PILOT_PASSED_non_dominant_pooled", "mode": r.get("mode") == "real-pilot", "judges": r.get("judges") == pins,
              "pilot_inputs": r.get("inputs_sha256") == reg["items"]["pilot_inputs_sha256"],
              "pilot_human_counts": r.get("human_counts_sha256") == reg["items"]["pilot_human_counts_sha256"],
              "prompt_template": r.get("prompt_template_sha256") == reg["prompt_template_sha256"],
              "code": all((r.get("code_sha256") or {}).get(k) == reg["code_sha256"][k] for k in ("exp100_lib.py", "exp100_pilot_lib.py", "run_exp100_pilot.py"))}
    return all(checks.values()), f"pilot decision {st} (mode {r.get('mode')}); failed binding checks: {[k for k, v in checks.items() if not v] or 'none'}"


def readiness(inputs_by_set, records_by_judge, judge_names, n_required=N_LABELED):
    """Elicitation gate (no labels read), per judge, per PROTOCOL section 3. Returns (ok, report)."""
    ok, egate = PL.elicitation_gate(records_by_judge, inputs_by_set)
    rep = dict(elicitation_gate=dict(passes=bool(ok), cells=egate))
    return bool(ok), rep


def assemble(inputs, human, records_by_judge, judge_names):
    """Floor once, stack (N, J, K). Returns ({'xsumfaith': prepare_set}, inputs_by_set). The one set is the confirmatory one."""
    inputs_by_set = {s: sorted([i for i in inputs if i["set"] == s], key=lambda i: i["id"]) for s in L.SETS}
    by = {j: {r["id"]: r for r in records_by_judge[j]} for j in judge_names}

    def build(items):
        P = L.floor_probs(np.stack([np.stack([np.asarray(by[j][i["id"]]["p_raw"], float) for j in judge_names]) for i in items]))
        C = np.array([human[i["id"]] for i in items], float)
        return prepare_set(P, C, np.array([i["group_id"] for i in items]))
    data = {L.PRIMARY_SET: build(sorted(inputs, key=lambda i: i["id"]))}
    return data, inputs_by_set


def position_and_base_rate_report(d, judge_names, rows, ref):
    """Descriptive, after the verdict: mean forecast per label and human share per label (not factual / factual), per judge; skill vs the in-sample base rate."""
    hs = (d["C"].sum(0) / d["C"].sum()).tolist()
    per = {j: dict(mean_forecast_not_factual_factual=d["P"][:, k, :].mean(0).tolist(), rps_skill_points_vs_in_sample_base_rate=rows[k]["rps_skill_points_vs_split_base_rate_in_sample"])
           for k, j in enumerate(judge_names)}
    return dict(human_share_not_factual_factual=hs, judges=per,
                all_judges_at_or_below_base_rate=bool(all(p["rps_skill_points_vs_in_sample_base_rate"] <= 0 for p in per.values())),
                note="if every judge is at or below the base rate, a RPS-selection 'win' only means picking the least-bad judge")


def analyze_primary(inputs, human, records_by_judge, judge_names, pilot_ok, pilot_note, reps=REPS, splits=SPLITS_PER_REP, n=N_LABELED, workers=1,
                    seed=PRIMARY_SEED, ci_draws=PL.CI_DRAWS, mode="real-primary", extra_meta=None, log=None):
    if any(i["split"] != "analysis" for i in inputs):
        raise ValueError("the primary analysis accepts analysis-split items only")
    res = dict(schema_version="exp100-primary-results-v2", mode=mode, judges=list(judge_names), metric_order=list(PL.METRIC_ORDER), prompt_version=PL.PROMPT_VERSION,
               prompt_template_sha256=PL.prompt_template_hash(), design=dict(n_labeled=n, replicates=reps, splits_per_replicate=splits, seed=seed,
               floor=L.EPS_FLOOR, margin_points=L.MARGIN_POINTS, one_vote_per_labeled_task=True, ties="uniform random within 1e-12", ci="percentile 95% over replicate means",
               p="two-sided, +1 floor tails", confirmatory_set=L.PRIMARY_SET, holm="one family of two (set x {spearman, pearson}), raw-RPS regret"), pilot=pilot_note)
    res.update(extra_meta or {})
    inputs_by_set = {s: sorted([i for i in inputs if i["set"] == s], key=lambda i: i["id"]) for s in L.SETS}
    ready, rep = readiness(inputs_by_set, records_by_judge, judge_names)
    res.update(rep)
    if not ready:
        res["decision"] = dict(verdict="INCONCLUSIVE", reason="readiness failure: elicitation gate failed; no labels were scored")
        return res
    data, _ = assemble(inputs, human, records_by_judge, judge_names)
    try:
        boot = run_selector_bootstrap(data, sets=(L.PRIMARY_SET,), reps=reps, splits=splits, n=n, seed=seed, workers=workers, log=log)
    except ReadinessFailure as e:
        res["decision"] = dict(verdict="INCONCLUSIVE", reason=f"readiness failure: {e}")
        return res
    summ = summarize(boot)
    res["selector_summary"] = summ
    # raw metric panel on the whole analysis split: RPS, CE, TVD first, then Spearman, Pearson
    res["sets"] = {}
    for s in (L.PRIMARY_SET,):
        d = data[s]
        rows, ref = PL.metric_panel(d["P"], d["C"], d["groups"], draws=ci_draws)
        gate = L.dominance_gate(d["P"], d["C"], d["groups"], draws=L.GATE_DRAWS)    # enters the headline only through the registered REFUTED-but-dominated rule (L.final_verdict)
        gate_out = dict(gate)
        if "top_judge_index" in gate:
            gate_out["top_judge"] = judge_names[gate["top_judge_index"]]
        res["sets"][s] = dict(n_tasks=d["N"], n_groups=int(len(d["ug"])), K=d["K"], n_votes=int(d["C"].sum()), judges={j: rows[k] for k, j in enumerate(judge_names)},
                              references=ref, full_analysis_dominance_gate_descriptive=gate_out, position_and_base_rate=position_and_base_rate_report(d, judge_names, rows, ref))
    res["decision"] = decide(summ, readiness_ok=True, pilot_ok=pilot_ok, full_gate_status=res["sets"][L.PRIMARY_SET]["full_analysis_dominance_gate_descriptive"].get("status"))
    res["decision"]["pilot_gate"] = pilot_note
    return res


# ------------------------------------------------------------------------------------------------ tables
def _f(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def results_table_md(r):
    lines = [f"# Exp 100 primary results ({r['mode']})", ""]
    if "selector_summary" not in r:
        return "\n".join(lines + [f"**Decision:** {r['decision']['verdict']}. {r['decision'].get('reason', '')}", ""])
    dsg = r["design"]
    lines += [f"Design: ONE confirmatory set (`{dsg['confirmatory_set']}`), n = {dsg['n_labeled']} labeled tasks (one human vote each), {dsg['replicates']} source-group bootstrap replicates x {dsg['splits_per_replicate']} group-disjoint splits, "
              f"seed {dsg['seed']}. Selector difference = correlation-selector regret minus RPS-selector regret, positive favors RPS selection. Intervals: percentile 95% over replicate means.", ""]
    lines += ["## Selector regret differences (RPS first, then CE, TVD)", "", "| Set | Target (unit) | Comparator | Mean | 95% interval | p (two-sided) |", "|---|---|---|---|---|---|"]
    for s, o in r["selector_summary"].items():
        for t in TARGETS:
            for c in COMPARATORS:
                d = o["diff"][f"{t}|{c}"]
                lines.append(f"| {s} | {t.upper()} ({d['unit']}) | {c} | {_f(d['mean'])} | [{_f(d['lo'])}, {_f(d['hi'])}] | {_f(d['p_two_sided'], 4)} |")
    o = r["selector_summary"][L.PRIMARY_SET]
    lines += ["", "Pick share of each judge by selector (mean over replicates; judges in pinned order):", ""]
    for k in SELECTORS:
        lines.append(f"- {k}: " + ", ".join(f"{j.split('/')[-1]} {x:.2f}" for j, x in zip(r["judges"], o["pick_share"][k])))
    lines += ["", "## Raw metrics on the whole analysis split (RPS, CE, TVD, Spearman, Pearson)", ""]
    for s, d in r["sets"].items():
        lines += [f"### {s}: {d['n_tasks']} tasks, {d['n_groups']} source groups", "", "| Judge | RPS | CE | TVD | Spearman | Pearson |", "|---|---|---|---|---|---|"]
        for j, row in d["judges"].items():
            lines.append(f"| {j} | {_f(row['rps'])} | {_f(row['ce'])} | {_f(row['tvd'])} | {_f(row['spearman'])} | {_f(row['pearson'])} |")
        for name, ref in d["references"].items():
            lines.append(f"| reference: {name} | {_f(ref['rps'])} | {_f(ref['ce'])} | {_f(ref['tvd'])} | n/a | n/a |")
        g = d["full_analysis_dominance_gate_descriptive"]
        if g.get("status") != "readiness_failure":
            lines += ["", f"Full-analysis dominance gate: {g['status']}, top judge {g.get('top_judge')}, joint share {g['top_joint_share']:.3f}. It changes the headline only through the registered "
                      f"rule 'REFUTED becomes INCONCLUSIVE with the label {L.DOMINATED_LABEL} when this gate says DOMINATED'.", ""]
    dec = r["decision"]
    lines += ["## Verdict (one Holm family of two)", "", "| Set | Comparator | Holm-adjusted p |", "|---|---|---|"]
    for k, p in dec["holm_adjusted_p"].items():
        s, c = k.split("|")
        lines.append(f"| {s} | {c} | {_f(p, 4)} |")
    for t, fam in dec.get("secondary_holm_families", {}).items():
        lines += ["", f"Secondary ({t.upper()} regret, its own Holm family of two; descriptive, cannot rescue the primary): " +
                  "; ".join(f"{k} mean {_f(fam['cells'][k]['mean'])}, Holm p {_f(fam['holm_adjusted_p'][k], 4)}" for k in fam["cells"])]
    sec = r["selector_summary"][L.PRIMARY_SET].get("secondary")
    if sec:
        lines += ["", "## Descriptive secondaries registered after the independent review (cannot rescue or overturn the verdict; no Holm family; p unadjusted)", "",
                  "Same selected-judge procedure and draws as the primary except where stated. Difference = correlation-selector regret minus RPS-selector regret; positive favors RPS selection.", "",
                  "| Secondary (unit) | Comparator | Mean | 95% interval | p (two-sided, unadjusted) |", "|---|---|---|---|---|"]
        for name, o2 in sec.items():
            for c in COMPARATORS:
                dd = o2["diff"].get(c)
                if dd:
                    lines.append(f"| {name} ({o2['unit']}) | {c} | {_f(dd['mean'])} | [{_f(dd['lo'])}, {_f(dd['hi'])}] | {_f(dd['p_two_sided'], 4)} |")
        lines += ["", "Pick share after recalibration (judges in pinned order): " + "; ".join(f"{k}: " + ", ".join(f"{j.split('/')[-1]} {x:.2f}" for j, x in zip(r["judges"], sec["recal_rps"]["pick_share"][k])) for k in SELECTORS)]
    pb = r["sets"][L.PRIMARY_SET]["position_and_base_rate"]
    lines += ["", f"Base-rate qualifier: all judges at or below the in-sample base rate: {pb['all_judges_at_or_below_base_rate']}. Human share not factual/factual: {[round(x, 3) for x in pb['human_share_not_factual_factual']]}."]
    if r["mode"] == "exploratory" or not r.get("registered_analysis", True):
        lines += ["", "**EXPLORATORY: not the registered analysis; this is not a registered result.**"]
    lab = f" Descriptive label: {dec['descriptive_label']} (the decision rule said {dec['verdict_before_dominance_rule']} but the full analysis split is DOMINATED, so every selector picks the same judge)." if dec.get("descriptive_label") else ""
    lines += ["", f"**Headline: {dec['verdict']}.**{lab} Per comparator (descriptive): {dec['per_comparator']}. Pilot gate: {dec['pilot_gate']}.", ""]
    return "\n".join(lines)


# ------------------------------------------------------------------------------------------------ synthetic self-test
def make_stub_analysis(tasks_per_set=(480,), group_size=4, seed=2027):
    inputs, human = PL.make_stub(tasks_per_set, seed=seed, group_size=group_size)
    for i in inputs:
        i["split"] = "analysis"
    return inputs, human


def selftest(out_dir, scenario="mixed", reps=20, splits=5, n=N_LABELED, workers=1, tasks_per_set=(480,)):
    """Whole primary pipeline on synthetic data: fake-judge forecasts, readiness, selector bootstrap, Holm, verdict, table. NOT data, NOT a result."""
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    inputs, human = make_stub_analysis(tasks_per_set)
    backends = PL.fake_backends(scenario)
    records = {}
    for b in backends:
        recs, st = PL.forecast_items(b, inputs, batch=32)
        assert st["stopped"] is None and st["n_done"] == len(inputs), st
        records[b.name] = recs
    names = [b.name for b in backends]
    res = analyze_primary(inputs, human, records, names, pilot_ok=True, pilot_note="SYNTHETIC: pilot pass assumed for the self-test", reps=reps, splits=splits, n=n,
                          workers=workers, ci_draws=200, mode="selftest-synthetic-stub",
                          extra_meta=dict(stub_note=PL.STUB_NOTE, scenario=scenario, tasks_per_set=list(tasks_per_set)))
    (out / "primary_results.json").write_text(json.dumps(res, indent=2) + "\n")
    (out / "PRIMARY_TABLE.md").write_text(results_table_md(res))
    return res


# ------------------------------------------------------------------------------------------------ subcommands
def cmd_status(a):
    print(json.dumps(dict(go_note=str(GO_NOTE), go_note_exists=GO_NOTE.exists(), pins_frozen=RP.load_pins().get("frozen"), seed=PRIMARY_SEED, n=N_LABELED,
                          reps=REPS, splits=SPLITS_PER_REP, prompt_version=PL.PROMPT_VERSION), indent=1))


def cmd_selftest(a):
    t0 = time.time()
    res = selftest(a.out, scenario=a.scenario, reps=a.reps, splits=a.splits, n=a.n, workers=a.workers)
    d = res["decision"]
    print(json.dumps(dict(mode=res["mode"], scenario=a.scenario, verdict=d["verdict"], per_comparator=d.get("per_comparator"),
                          n_used={s: (o["n_used_min"], o["n_used_max"]) for s, o in res["selector_summary"].items()}, seconds=round(time.time() - t0, 1), out=str(a.out)), indent=1))
    print("SELFTEST OK: synthetic only, no data, no model, no result")


def cmd_build_items(a):
    if RP.in_git_worktree(a.out):
        sys.exit(f"refusing to write raw text inside a git work tree: {a.out}")
    RP.require_registered_full_manifest(a.full_manifest)
    inputs, human, rep = PL.build_items(a.full_manifest, split="analysis")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    PL.write_jsonl_gz(out / "items_inputs_analysis.jsonl.gz", inputs)
    PL.write_jsonl_gz(out / "human_counts_analysis.jsonl.gz", [dict(id=k, counts=v) for k, v in sorted(human.items())])
    rep["inputs_sha256"] = PL.sha256_file(out / "items_inputs_analysis.jsonl.gz")
    rep["prompt_template_sha256"] = PL.prompt_template_hash()
    (out / "items_report_analysis.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep, indent=1))


def cmd_forecast(a):
    real = not a.judge.startswith("fake:")
    anchor = None
    if real:
        RP.require_go(registration_commit=a.registration_commit); anchor = RP.verify_freeze(a.registration_commit)
        RP.require_registered_input(a.inputs, "analysis_inputs_sha256")
        pins_all = RP.load_pins()
        if not pins_all.get("frozen"):
            sys.exit("model_pins.json is not frozen: register first")
        ok, note = load_pilot_status(a.pilot_results)
        if not ok:
            sys.exit(f"primary forecasts need a passed, registered pilot: {note}")
    inputs = PL.read_jsonl_gz(a.inputs)
    if any(i["split"] != "analysis" for i in inputs):
        sys.exit("the primary runner scores analysis-split inputs only")
    for i in inputs:
        PL.assert_judge_input_clean(i)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if not real:
        backend = PL.FakeBackend(a.judge.split(":", 1)[1]); revision, hw = "fake", "cpu"
    else:
        pins = {j["model_id"]: j for j in pins_all["judges"]}
        if a.judge not in pins or not pins[a.judge].get("revision"):
            sys.exit(f"no pinned revision for {a.judge}")
        import exp100_hf_judge as HF
        backend = HF.HFBackend(a.judge, pins[a.judge]["revision"], device_map=a.device_map)
        revision, hw = pins[a.judge]["revision"], f"{platform.node()} {a.device_map}"
    fn = out / (a.judge.replace("/", "__").replace(":", "_") + ".jsonl")
    dropped = PL.recover_partial_tail(fn)    # registered resume rule: drop (and log) a truncated trailing line left by a hard kill
    if dropped:
        print(f"RESUME: dropped {dropped} bytes of a truncated trailing line from {fn}", flush=True)
    done = {json.loads(l)["id"] for l in fn.open()} if fn.exists() else set()
    t0 = time.time()
    status = dict(judge=a.judge, revision=revision, host=hw, registration_commit=a.registration_commit, started=time.strftime("%Y-%m-%d %H:%M:%S"),
                  prompt_template_sha256=PL.prompt_template_hash(), resumed_from=len(done), dropped_partial_tail_bytes=dropped, per_set={}, stopped=None,
                  git_head=(anchor or RP.head_record())["head"], freeze_anchor=anchor, inputs_sha256=PL.sha256_file(a.inputs), lib_versions=PL.lib_versions(),
                  python=platform.python_version())
    fh = fn.open("a")
    def sink(recs):
        for r in recs:
            fh.write(json.dumps(r) + "\n")
        fh.flush()
    batches = {s: a.batch or RP.BATCH[s] for s in L.SETS}
    for s in L.SETS:
        items = [i for i in inputs if i["set"] == s]
        _, st = PL.forecast_items(backend, items, batch=batches[s], deadline_s=a.deadline_hours * 3600 - (time.time() - t0), existing_ids=done,
                                  log=lambda m: print(m, flush=True), sink=sink)
        status["per_set"][s] = st
        if st["stopped"]:
            status["stopped"] = f"{st['stopped']} on {s}"; break
    fh.close()
    status["elapsed_s"] = round(time.time() - t0, 1)
    (out / f"forecast_status_{a.judge.replace('/', '__').replace(':', '_')}.json").write_text(json.dumps(status, indent=1) + "\n")
    print(json.dumps(status, indent=1))
    sys.exit(0 if not status["stopped"] else 4)


def _registered_analysis_guard(a, names):
    """Real modes only run the registered analysis: n, replicates, splits, the seven pinned judges in order, the registered files, a frozen checkout."""
    anchor = RP.verify_freeze(a.registration_commit)          # file hashes AND the git anchor (HEAD, Freeze commit line, origin/main)
    reg = RP.load_registration()
    if (a.reps, a.splits, a.n) != (reg["replicates"], reg["splits_per_replicate"], reg["n_labeled"]):
        raise RP.GoRefused(f"a registered analysis uses n={reg['n_labeled']}, reps={reg['replicates']}, splits={reg['splits_per_replicate']}; use --mode exploratory for anything else")
    if names != [j["model_id"] for j in RP.load_pins()["judges"]]:
        raise RP.GoRefused("a registered analysis needs all seven pinned judges in the pinned order")
    RP.require_registered_input(a.human, "analysis_human_counts_sha256")
    RP.require_registered_input(a.inputs, "analysis_inputs_sha256")      # also for the unanimous secondary (S8a)
    if a.secondary_unanimous:
        if not a.full_manifest:
            raise RP.GoRefused("the unanimous-raters secondary needs --full-manifest")
        RP.require_registered_full_manifest(a.full_manifest)             # the drop list comes from the registered private full manifest (S8a)
    RP.verify_forecast_dir(a.forecasts, names, a.registration_commit, "primary", a.forecast_sums or None)   # S8b
    return anchor


def cmd_analyze(a):
    names = a.judges.split(",") if a.judges else [j["model_id"] for j in RP.load_pins()["judges"]]
    anchor = None
    if a.mode != "exploratory":      # every registered check first (files, git anchor, forecast directory), before any file of the analysis is opened
        anchor = _registered_analysis_guard(a, names)
    inputs = PL.read_jsonl_gz(a.inputs)
    human = {r["id"]: r["counts"] for r in PL.read_jsonl_gz(a.human)}
    mode = a.mode
    out = Path(a.out)
    if a.secondary_unanimous:      # registered descriptive secondary: drop the summaries whose raters split (at least one 'yes' and one 'no' vote) (ids from the private full manifest), written apart, never the headline
        if (out / "primary_results.json").exists() or not a.full_manifest:
            sys.exit("the unanimous-raters secondary needs --full-manifest and its own empty output directory")
        drop = {r["task_id"] for r in PL.read_jsonl_gz(a.full_manifest) if min(r["counts"]) > 0}
        inputs = [i for i in inputs if i["id"] not in drop]
        mode = "secondary-unanimous" if mode != "exploratory" else mode
    recs = RP.load_forecasts(a.forecasts, names)
    ok, note = load_pilot_status(a.pilot_results)
    meta = dict(inputs_sha256=PL.sha256_file(a.inputs), human_counts_sha256=PL.sha256_file(a.human), registration_commit=a.registration_commit,
                code_sha256={f: PL.sha256_file(HERE / f) for f in RP.REGISTERED_CODE},
                pins_sha256=PL.sha256_file(PINS), frozen_manifest_sha256=PL.sha256_file(EXP / "manifest" / "task_manifest.jsonl.gz"), python=platform.python_version(),
                numpy=np.__version__, registered_analysis=(mode != "exploratory"), n_items_analyzed=len(inputs),
                git_head=(anchor or RP.head_record())["head"], freeze_anchor=anchor, argv=sys.argv[1:], utc_time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                exploratory_run_note="every exploratory run that touches analysis-split votes is reported with this record (PROTOCOL section 6.8)" if mode == "exploratory" else None)
    if a.secondary_unanimous:
        meta["split_vote_ids_dropped"] = len(drop); meta["full_manifest_sha256"] = PL.sha256_file(a.full_manifest)
        meta["descriptive_note"] = "descriptive secondary: it cannot rescue or overturn the primary verdict"
    res = analyze_primary(inputs, human, recs, names, ok, note, reps=a.reps, splits=a.splits, n=a.n, workers=a.workers, mode=mode, extra_meta=meta, log=lambda m: print(m, flush=True))
    out.mkdir(parents=True, exist_ok=True)
    (out / "primary_results.json").write_text(json.dumps(res, indent=2) + "\n")
    (out / "PRIMARY_TABLE.md").write_text(results_table_md(res))
    print(json.dumps(res["decision"], indent=1)[:3000])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("status"); p.set_defaults(f=cmd_status)
    p = sp.add_parser("selftest"); p.add_argument("--out", required=True); p.add_argument("--scenario", default="mixed", choices=sorted(PL.SCENARIOS))
    p.add_argument("--reps", type=int, default=20); p.add_argument("--splits", type=int, default=5); p.add_argument("--n", type=int, default=N_LABELED)
    p.add_argument("--workers", type=int, default=1); p.set_defaults(f=cmd_selftest)
    p = sp.add_parser("build-items"); p.add_argument("--full-manifest", required=True); p.add_argument("--out", required=True); p.set_defaults(f=cmd_build_items)
    p = sp.add_parser("forecast"); p.add_argument("--inputs", required=True); p.add_argument("--out", required=True); p.add_argument("--judge", required=True)
    p.add_argument("--registration-commit", default=""); p.add_argument("--pilot-results", default=""); p.add_argument("--device-map", default="cuda:0")
    p.add_argument("--deadline-hours", type=float, default=2.0)
    p.add_argument("--batch", type=int, default=0); p.set_defaults(f=cmd_forecast)
    p = sp.add_parser("analyze"); p.add_argument("--inputs", required=True); p.add_argument("--human", required=True); p.add_argument("--forecasts", required=True)
    p.add_argument("--out", required=True); p.add_argument("--judges", default=""); p.add_argument("--pilot-results", default=""); p.add_argument("--registration-commit", default="")
    p.add_argument("--reps", type=int, default=REPS); p.add_argument("--splits", type=int, default=SPLITS_PER_REP); p.add_argument("--n", type=int, default=N_LABELED)
    p.add_argument("--workers", type=int, default=16); p.add_argument("--mode", default="real-primary", choices=("real-primary", "exploratory"))
    p.add_argument("--secondary-unanimous", action="store_true"); p.add_argument("--full-manifest", default="")
    p.add_argument("--forecast-sums", default="", help="OUT_SHA256SUMS_primary.txt written by the launcher (default: next to the forecast directory)"); p.set_defaults(f=cmd_analyze)
    a = ap.parse_args(argv)
    try:
        a.f(a)
    except RP.GoRefused as e:
        print("REFUSED:", e, file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
