#!/usr/bin/env python3
"""Exp 109 runner (confirmatory H4-FRANK + H4-FRANK-recal on FRANK CNN/DM, 4-test Holm family).

Subcommands:
  build-items    Write judge-visible inputs and human counts for pilot or analysis split (outside Git).
  forecast       Run one pinned HF judge over pilot or analysis inputs (GPU host).
  analyze-pilot  Run elicitation gate + pilot dominance gate (2,000 article draws, seed 20261490).
  analyze        Run primary confirmatory 4-test Holm analysis ({Spearman, Pearson} x {as-is, recalibrated},
                 B=1,000 article-bootstrap replicates x 50 article-disjoint splits, n=100, seed 20261491)
                 plus descriptive secondaries (CE, TVD, held-out AUC/Spearman, unanimous, ignore-GramE).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(HERE))
import exp109_lib as L
import exp109_pilot_lib as PL

PRIMARY_SEED = 20261491
N_LABELED = 100
SPLITS_PER_REP = 50
REPS = 1000
LOGIT_BOUND = 10.0
SELECTORS = ("rps", "spearman", "pearson")
COMPARATORS = ("spearman", "pearson")
TARGETS = ("rps", "ce", "tvd")
G = {}


def _pick(values, rng):
    v = np.asarray(values, float)
    m = np.max(v)
    if not np.isfinite(m):
        return int(rng.integers(len(v))), 0, 1
    c = np.where(v >= m - 1e-12)[0]
    return int(rng.choice(c)), int(len(c) > 1), 0


def fit_logit_shift(p_fact, y, iters: int = 60):
    z = np.log(p_fact) - np.log1p(-p_fact)
    lo = np.full(z.shape[1], -LOGIT_BOUND)
    hi = np.full(z.shape[1], LOGIT_BOUND)
    yv = np.asarray(y, float)[:, None]
    for _ in range(iters):
        mid = (lo + hi) / 2.0
        g = (1.0 / (1.0 + np.exp(-(z + mid))) - yv).sum(0)
        hi = np.where(g > 0, mid, hi)
        lo = np.where(g > 0, lo, mid)
    return (lo + hi) / 2.0


def apply_logit_shift(P, delta):
    p1 = P[..., 1]
    q1 = 1.0 / (1.0 + np.exp(-(np.log(p1) - np.log1p(-p1) + delta)))
    return L.floor_probs(np.stack([1.0 - q1, q1], -1))


def heldout_discrimination(xm_T, hT):
    hy = hT[:, 1]
    rx = rankdata(xm_T, axis=0)
    rh = rankdata(hy)
    sx = rx.std(0)
    sh = rh.std()
    with np.errstate(invalid="ignore", divide="ignore"):
        sp = ((rx - rx.mean(0)) * (rh - rh.mean())[:, None]).mean(0) / (sx * sh)
    sp = np.where((sx < 1e-12) | (sh < 1e-12), np.nan, sp)
    pos, neg = hy > 0.5, hy < 0.5
    npos, nneg = int(pos.sum()), int(neg.sum())
    if npos == 0 or nneg == 0:
        return sp, np.full(xm_T.shape[1], np.nan)
    sub = pos | neg
    rs = rankdata(xm_T[sub], axis=0)
    auc = (rs[pos[sub]].sum(0) - npos * (npos + 1) / 2.0) / (npos * nneg)
    return sp, auc


def _mean_valid(xs) -> float:
    x = np.asarray(xs, float)
    x = x[np.isfinite(x)]
    return float(x.mean()) if len(x) else float("nan")


def prepare_set(P, C, groups):
    P = np.asarray(P, float)
    C = np.asarray(C, float)
    L.check_forecasts(P, C, groups)
    N, J, K = P.shape
    H = C / C.sum(1, keepdims=True)
    Hb = np.broadcast_to(H[:, None, :], P.shape)
    grp = np.asarray(groups)
    ug = np.unique(grp)
    return dict(
        P=P,
        C=C,
        H=H,
        K=K,
        J=J,
        N=N,
        groups=grp,
        ug=ug,
        gi={g: np.where(grp == g)[0] for g in ug},
        xm=P @ np.arange(K, dtype=float),
        item=dict(rps=L.rps(P, Hb), ce=L.ce(P, Hb), tvd=L.tvd(P, Hb)),
    )


def _init(data, seed, n, splits):
    G["data"], G["seed"], G["n"], G["splits"] = data, seed, n, splits


def rep_task(rep: int):
    d = G["data"]
    n_lab, n_splits = G["n"], G["splits"]
    P, C, H, K, J = d["P"], d["C"], d["H"], d["K"], d["J"]
    ug, gi, grp = d["ug"], d["gi"], d["groups"]
    rng = np.random.default_rng(np.random.SeedSequence([G["seed"], 0, rep]))
    rng2 = np.random.default_rng(np.random.SeedSequence([G["seed"], 0, rep, 2]))
    draw = ug[rng.integers(0, len(ug), len(ug))]
    mult = {}
    for g in draw:
        mult[g] = mult.get(g, 0) + 1
    uniq = np.array(sorted(mult))
    v = np.arange(K, dtype=float)

    reg = {t: {s: [] for s in SELECTORS} for t in TARGETS}
    rc = {s: [] for s in SELECTORS}
    dis = {m: {s: [] for s in SELECTORS} for m in ("auc", "spearman")}
    picks = {s: [0] * J for s in SELECTORS}
    rc_picks = {s: [0] * J for s in SELECTORS}
    n_used = []
    clip_count = 0

    # Compute CE and TVD on recalibrated forecasts too (4-test descriptive Holm families per DRAFT_REGISTRATION_109.md §5)
    rc_ce = {s: [] for s in SELECTORS}
    rc_tvd = {s: [] for s in SELECTORS}
    for _ in range(n_splits):
        perm = uniq[rng.permutation(len(uniq))]
        poolg, testg = perm[: len(perm) // 2], perm[len(perm) // 2 :]
        assert not (set(poolg.tolist()) & set(testg.tolist())), "pool/test share article"
        idxP = np.concatenate([np.repeat(gi[g], mult[g]) for g in poolg])
        idxT = np.concatenate([np.repeat(gi[g], mult[g]) for g in testg])
        uP = np.unique(idxP)
        if len(uP) < n_lab:
            raise RuntimeError(f"replicate {rep}: pool half has {len(uP)} < n={n_lab}")
        Li = rng.choice(uP, size=n_lab, replace=False)
        y = np.array([rng.choice(K, p=H[i]) for i in Li])
        oh = np.eye(K)[y]
        assert not (set(grp[Li].tolist()) & set(grp[idxT].tolist())), "labeled/test share article"

        qL = P[Li]
        rawL = L.rps(qL, oh[:, None, :]).mean(0)
        sp = np.array([L.rank_corr(qL[:, j] @ v, y.astype(float)) for j in range(J)])
        pe = np.array([L.rank_corr(qL[:, j] @ v, y.astype(float), True) for j in range(J)])
        pick = {}
        for name, vec in (("rps", -rawL), ("spearman", sp), ("pearson", pe)):
            pick[name], _, _ = _pick(vec, rng)
            picks[name][pick[name]] += 1

        base = L.floor_probs(C[idxP].sum(0) / C[idxP].sum())
        bt = float(L.rps(np.broadcast_to(base, (len(idxT), K)), H[idxT]).mean())
        test = {t: d["item"][t][idxT].mean(0) for t in TARGETS}
        for t in TARGETS:
            best = float(test[t].min())
            norm = 100.0 / bt if t == "rps" else (1.0 if t == "ce" else 100.0)
            for s in SELECTORS:
                reg[t][s].append((float(test[t][pick[s]]) - best) * norm)

        # Confirmatory calibration-controlled H4-FRANK-recal (DRAFT_REGISTRATION_109.md §2)
        delta = fit_logit_shift(qL[:, :, 1], y)
        clip_count += int((np.abs(delta) >= LOGIT_BOUND - 1e-3).sum())
        qLr = apply_logit_shift(qL, delta)
        rawLr = L.rps(qLr, oh[:, None, :]).mean(0)
        spr = np.array([L.rank_corr(qLr[:, j] @ v, y.astype(float)) for j in range(J)])
        per = np.array([L.rank_corr(qLr[:, j] @ v, y.astype(float), True) for j in range(J)])
        testr_p = apply_logit_shift(P[idxT], delta)
        testr = L.rps(testr_p, H[idxT][:, None, :]).mean(0)
        testr_ce = L.ce(testr_p, H[idxT][:, None, :]).mean(0)
        testr_tvd = L.tvd(testr_p, H[idxT][:, None, :]).mean(0)
        for name, vec in (("rps", -rawLr), ("spearman", spr), ("pearson", per)):
            pr, _, _ = _pick(vec, rng2)
            rc_picks[name][pr] += 1
            rc[name].append((float(testr[pr]) - float(testr.min())) * 100.0 / bt)
            rc_ce[name].append(float(testr_ce[pr]) - float(testr_ce.min()))
            rc_tvd[name].append((float(testr_tvd[pr]) - float(testr_tvd.min())) * 100.0)

        sp_t, auc_t = heldout_discrimination(d["xm"][idxT], H[idxT])
        for m, vals in (("spearman", sp_t), ("auc", auc_t)):
            ok = bool(np.isfinite(vals).all())
            for name in SELECTORS:
                dis[m][name].append(100.0 * (float(vals.max()) - float(vals[pick[name]])) if ok else float("nan"))
        n_used.append(int(len(Li)))

    out = dict(
        rep=int(rep),
        n_used_min=int(min(n_used)),
        n_used_max=int(max(n_used)),
        logit_clip_count=int(clip_count),
        pick_share={s: [c / n_splits for c in picks[s]] for s in SELECTORS},
        recal_pick_share={s: [c / n_splits for c in rc_picks[s]] for s in SELECTORS},
    )
    for t in TARGETS:
        out[f"regret_{t}"] = {s: float(np.mean(reg[t][s])) for s in SELECTORS}
        out[f"diff_{t}"] = {c: float(np.mean(np.array(reg[t][c]) - np.array(reg[t]["rps"]))) for c in COMPARATORS}
    out["recal_rps"] = dict(
        regret={s: _mean_valid(rc[s]) for s in SELECTORS},
        diff={c: _mean_valid(np.array(rc[c]) - np.array(rc["rps"])) for c in COMPARATORS},
    )
    out["recal_ce"] = dict(
        regret={s: _mean_valid(rc_ce[s]) for s in SELECTORS},
        diff={c: _mean_valid(np.array(rc_ce[c]) - np.array(rc_ce["rps"])) for c in COMPARATORS},
    )
    out["recal_tvd"] = dict(
        regret={s: _mean_valid(rc_tvd[s]) for s in SELECTORS},
        diff={c: _mean_valid(np.array(rc_tvd[c]) - np.array(rc_tvd["rps"])) for c in COMPARATORS},
    )
    for m in ("auc", "spearman"):
        out[f"disc_{m}"] = dict(
            regret={s: _mean_valid(dis[m][s]) for s in SELECTORS},
            diff={c: _mean_valid(np.array(dis[m][c]) - np.array(dis[m]["rps"])) for c in COMPARATORS},
        )
    return out


def summarize_diffs(vec):
    a = np.asarray(vec, float)
    a = a[np.isfinite(a)]
    p_up, p_dn = L.bootstrap_p(a)
    return dict(
        mean=float(a.mean()),
        sd=float(a.std(ddof=1)) if len(a) > 1 else 0.0,
        lo=float(np.percentile(a, 2.5)),
        hi=float(np.percentile(a, 97.5)),
        p=L.two_sided_p(p_up, p_dn),
    )


def run_analysis(P, C, groups, judge_names, reps=REPS, splits=SPLITS_PER_REP, n=N_LABELED, seed=PRIMARY_SEED, workers=4):
    data = prepare_set(P, C, groups)
    if workers <= 1:
        _init(data, seed, n, splits)
        rep_rows = [rep_task(r) for r in range(reps)]
    else:
        with Pool(workers, initializer=_init, initargs=(data, seed, n, splits)) as pool:
            rep_rows = list(pool.imap(rep_task, range(reps), chunksize=8))

    panel, refs = PL.metric_panel(P, C, groups)
    full_gate = L.dominance_gate(P, C, groups)
    if "top_judge_index" in full_gate:
        full_gate["top_judge"] = judge_names[full_gate["top_judge_index"]]

    cells = {
        (L.PRIMARY_SET, "as_is|spearman"): summarize_diffs([r["diff_rps"]["spearman"] for r in rep_rows]),
        (L.PRIMARY_SET, "as_is|pearson"): summarize_diffs([r["diff_rps"]["pearson"] for r in rep_rows]),
        (L.PRIMARY_SET, "recal|spearman"): summarize_diffs([r["recal_rps"]["diff"]["spearman"] for r in rep_rows]),
        (L.PRIMARY_SET, "recal|pearson"): summarize_diffs([r["recal_rps"]["diff"]["pearson"] for r in rep_rows]),
    }
    keys = sorted(cells)
    adj = dict(zip(keys, L.holm([cells[k]["p"] for k in keys])))
    for k in keys:
        cells[k]["p_holm"] = float(adj[k])

    raw_v, desc_l = L.verdict(cells)
    final_v, final_l = L.final_verdict(raw_v, desc_l, full_gate["status"])

    sec_ce = {
        "as_is|spearman": summarize_diffs([r["diff_ce"]["spearman"] for r in rep_rows]),
        "as_is|pearson": summarize_diffs([r["diff_ce"]["pearson"] for r in rep_rows]),
        "recal|spearman": summarize_diffs([r["recal_ce"]["diff"]["spearman"] for r in rep_rows]),
        "recal|pearson": summarize_diffs([r["recal_ce"]["diff"]["pearson"] for r in rep_rows]),
    }
    sec_tvd = {
        "as_is|spearman": summarize_diffs([r["diff_tvd"]["spearman"] for r in rep_rows]),
        "as_is|pearson": summarize_diffs([r["diff_tvd"]["pearson"] for r in rep_rows]),
        "recal|spearman": summarize_diffs([r["recal_tvd"]["diff"]["spearman"] for r in rep_rows]),
        "recal|pearson": summarize_diffs([r["recal_tvd"]["diff"]["pearson"] for r in rep_rows]),
    }
    for dsec in (sec_ce, sec_tvd):
        skeys = sorted(dsec)
        ps = L.holm([dsec[k]["p"] for k in skeys])
        for k, pv in zip(skeys, ps):
            dsec[k]["p_holm"] = float(pv)

    return dict(
        experiment="109_confirmatory_h4_frank_cnndm_summary_factuality",
        set=L.PRIMARY_SET,
        n_tasks=int(P.shape[0]),
        n_groups=int(len(np.unique(groups))),
        n_votes=int(C.sum()),
        n_labeled=int(n),
        replicates=int(reps),
        splits_per_replicate=int(splits),
        seed=int(seed),
        judges=list(judge_names),
        n_used_min=int(min(r["n_used_min"] for r in rep_rows)),
        logit_clip_total=int(sum(r["logit_clip_count"] for r in rep_rows)),
        verdict_before_dominance_rule=raw_v,
        verdict=final_v,
        descriptive_label=final_l,
        primary_4test_holm={k[1]: cells[k] for k in keys},
        secondary_ce=sec_ce,
        secondary_tvd=sec_tvd,
        secondary_disc_auc={c: summarize_diffs([r["disc_auc"]["diff"][c] for r in rep_rows]) for c in COMPARATORS},
        secondary_disc_spearman={c: summarize_diffs([r["disc_spearman"]["diff"][c] for r in rep_rows]) for c in COMPARATORS},
        pick_share_as_is={s: np.mean([r["pick_share"][s] for r in rep_rows], axis=0).tolist() for s in SELECTORS},
        pick_share_recal={s: np.mean([r["recal_pick_share"][s] for r in rep_rows], axis=0).tolist() for s in SELECTORS},
        judge_panel={j: panel[i] for i, j in enumerate(judge_names)},
        references=refs,
        full_dominance_gate=full_gate,
    )


def cmd_build_items(args):
    inputs, human, rep = PL.build_items(args.full_manifest, split=args.split, counts_key=args.counts_key)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    inp_path = out / f"items_inputs_{args.split}.jsonl.gz"
    hum_path = out / f"items_human_{args.split}.json"
    PL.write_jsonl_gz(inp_path, inputs)
    hum_path.write_text(json.dumps(human, sort_keys=True) + "\n", encoding="utf-8")
    rep["inputs_sha256"] = PL.sha256_file(inp_path)
    rep["human_sha256"] = PL.sha256_file(hum_path)
    (out / f"items_report_{args.split}.json").write_text(json.dumps(rep, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=2, sort_keys=True))


def cmd_forecast(args):
    import exp109_hf_judge as HF

    pins = json.loads((EXP / "pilot/model_pins.json").read_text(encoding="utf-8"))["judges"]
    rev = next(j["revision"] for j in pins if j["model_id"] == args.judge)
    inputs = PL.read_jsonl_gz(args.inputs)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    fname = args.judge.replace("/", "__") + ".jsonl"
    fpath = out_dir / fname
    dropped = PL.recover_partial_tail(fpath)
    existing = []
    if fpath.exists():
        existing = [json.loads(l)["id"] for l in fpath.read_text(encoding="utf-8").splitlines() if l.strip()]
    backend = HF.HFBackend(args.judge, rev, device_map=args.device_map)
    t0 = time.time()

    def sink(recs):
        with fpath.open("a", encoding="utf-8") as fh:
            for r in recs:
                fh.write(json.dumps(r, sort_keys=True) + "\n")

    _, st = PL.forecast_items(
        backend,
        inputs,
        batch=args.batch,
        deadline_s=args.deadline_hours * 3600.0,
        existing_ids=existing,
        log=lambda m: print(m, flush=True),
        sink=sink,
    )
    st.update(
        judge=args.judge,
        revision=rev,
        registration_commit=args.registration_commit,
        elapsed_s=round(time.time() - t0, 2),
        dropped_partial_tail_bytes=dropped,
    )
    backend.free()
    st_path = out_dir / ("forecast_status_" + args.judge.replace("/", "__") + ".json")
    st_path.write_text(json.dumps(st, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if st.get("stopped"):
        sys.exit(4)


def _load_forecast_matrix(inputs, human, forecast_dir: Path, judge_names: list[str], unanimous_only: bool = False):
    recs_by_j = {}
    for j in judge_names:
        fp = forecast_dir / (j.replace("/", "__") + ".jsonl")
        recs_by_j[j] = [json.loads(l) for l in fp.read_text(encoding="utf-8").splitlines() if l.strip()]
    by = {j: {r["id"]: r for r in recs_by_j[j]} for j in judge_names}
    kept = []
    for it in sorted(inputs, key=lambda x: x["id"]):
        c = human[it["id"]]
        if unanimous_only and not (c[0] == 0 or c[1] == 0):
            continue
        kept.append(it)
    P = L.floor_probs(np.stack([np.stack([np.asarray(by[j][it["id"]]["p_raw"], float) for j in judge_names]) for it in kept]))
    C = np.array([human[it["id"]] for it in kept], float)
    groups = np.array([it["group_id"] for it in kept])
    return P, C, groups, recs_by_j


def cmd_analyze_pilot(args):
    if args.registration_commit and not args.exploratory_no_freeze:
        L.verify_freeze(EXP, expected_commit=args.registration_commit)
    pins = json.loads((EXP / "pilot/model_pins.json").read_text(encoding="utf-8"))["judges"]
    judge_names = [j["model_id"] for j in pins]
    inputs = PL.read_jsonl_gz(args.inputs)
    human = json.loads(Path(args.human).read_text(encoding="utf-8"))
    fdir = Path(args.forecasts)
    P, C, groups, recs_by_j = _load_forecast_matrix(inputs, human, fdir, judge_names)
    ok, egate = PL.elicitation_gate(recs_by_j, {L.PRIMARY_SET: inputs})
    gate = L.dominance_gate(P, C, groups)
    if "top_judge_index" in gate:
        gate["top_judge"] = judge_names[gate["top_judge_index"]]
    panel, refs = PL.metric_panel(P, C, groups)
    if not ok:
        dec = dict(status="INCONCLUSIVE_readiness_failure", stop=True)
    elif gate["status"] == "DOMINATED":
        dec = dict(status="INCONCLUSIVE_dominant_pool", stop=True)
    elif gate["status"] == "NON-DOMINANT":
        dec = dict(status="PILOT_PASSED_non_dominant_pooled", stop=False)
    else:
        dec = dict(status="INCONCLUSIVE_readiness_failure", stop=True)
    forecast_sha256 = {
        j: L.sha256_file(fdir / f"{j.replace('/', '__')}.jsonl")
        for j in judge_names
        if (fdir / f"{j.replace('/', '__')}.jsonl").exists()
    }
    res = dict(
        schema_version=PL.SCHEMA_VERSION,
        registration_commit=args.registration_commit,
        forecast_sha256=forecast_sha256,
        judges=judge_names,
        elicitation_gate=dict(passes=ok, cells=egate),
        dominance_gate=gate,
        judge_panel={j: panel[i] for i, j in enumerate(judge_names)},
        references=refs,
        decision=dec,
    )
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pilot_results.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dec, indent=2))


def verify_pilot_provenance(
    pilot_results: dict,
    expected_commit: str,
    pilot_forecasts_dir: Path,
    expected_judges: list[str],
) -> None:
    if pilot_results.get("decision", {}).get("status") != "PILOT_PASSED_non_dominant_pooled":
        raise SystemExit(
            f"REFUSED: pilot_results status is {pilot_results.get('decision', {}).get('status')}, not PILOT_PASSED_non_dominant_pooled"
        )
    got_c = str(pilot_results.get("registration_commit") or "")
    if not expected_commit or got_c != expected_commit:
        raise SystemExit(f"REFUSED: pilot_results registration_commit {got_c!r} != expected {expected_commit!r}")
    fshas = pilot_results.get("forecast_sha256")
    if not isinstance(fshas, dict) or set(fshas.keys()) != set(expected_judges):
        raise SystemExit(
            f"REFUSED: pilot_results forecast_sha256 keys mismatch expected judges: missing={sorted(set(expected_judges) - set(fshas or {}))}"
        )
    for j in expected_judges:
        want = fshas[j]
        fp = Path(pilot_forecasts_dir) / f"{j.replace('/', '__')}.jsonl"
        if not fp.exists():
            raise SystemExit(f"REFUSED: pilot forecast file missing for provenance check: {fp}")
        got = L.sha256_file(fp)
        if got != want:
            raise SystemExit(f"REFUSED: pilot forecast SHA mismatch for {j}: got {got[:12]} want {str(want)[:12]}")


def cmd_analyze(args):
    pins = json.loads((EXP / "pilot/model_pins.json").read_text(encoding="utf-8"))["judges"]
    judge_names = [j["model_id"] for j in pins]
    if not args.exploratory_no_pilot:
        if not args.pilot_results or not args.pilot_forecasts or not args.registration_commit:
            raise SystemExit(
                "REFUSED: --pilot-results, --pilot-forecasts, and --registration-commit are all required for confirmatory analysis "
                "(pass --exploratory-no-pilot only for exploratory runs)"
            )
        if not args.exploratory_no_freeze:
            L.verify_freeze(EXP, expected_commit=args.registration_commit)
        pr = json.loads(Path(args.pilot_results).read_text(encoding="utf-8"))
        verify_pilot_provenance(
            pr,
            expected_commit=args.registration_commit,
            pilot_forecasts_dir=Path(args.pilot_forecasts),
            expected_judges=judge_names,
        )
    if args.full_manifest and args.counts_key != "counts":
        inputs, human, _ = PL.build_items(args.full_manifest, split="analysis", counts_key=args.counts_key)
    else:
        inputs = PL.read_jsonl_gz(args.inputs)
        human = json.loads(Path(args.human).read_text(encoding="utf-8"))
    P, C, groups, _ = _load_forecast_matrix(inputs, human, Path(args.forecasts), judge_names, unanimous_only=args.secondary_unanimous)
    res = run_analysis(
        P,
        C,
        groups,
        judge_names,
        reps=args.reps,
        splits=args.splits,
        n=args.n,
        seed=args.seed,
        workers=args.workers,
    )
    res["mode"] = "secondary-unanimous" if args.secondary_unanimous else ("secondary-ignore-grame" if args.counts_key != "counts" else "primary")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "primary_results.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("mode", "verdict", "descriptive_label", "primary_4test_holm")}, indent=2))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build-items")
    b.add_argument("--full-manifest", required=True)
    b.add_argument("--split", choices=["pilot", "analysis"], required=True)
    b.add_argument("--counts-key", default="counts")
    b.add_argument("--out", required=True)

    f = sub.add_parser("forecast")
    f.add_argument("--inputs", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--judge", required=True)
    f.add_argument("--registration-commit", required=True)
    f.add_argument("--device-map", default="cuda:0")
    f.add_argument("--batch", type=int, default=4)
    f.add_argument("--deadline-hours", type=float, default=1.5)

    p = sub.add_parser("analyze-pilot")
    p.add_argument("--inputs", required=True)
    p.add_argument("--human", required=True)
    p.add_argument("--forecasts", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--registration-commit", help="Expected 40-char frozen commit SHA")
    p.add_argument("--exploratory-no-freeze", action="store_true")

    a = sub.add_parser("analyze")
    a.add_argument("--inputs")
    a.add_argument("--human")
    a.add_argument("--full-manifest")
    a.add_argument("--counts-key", default="counts")
    a.add_argument("--forecasts", required=True)
    a.add_argument("--pilot-results", help="Path to pilot_results.json (required; enforces PILOT_PASSED_non_dominant_pooled)")
    a.add_argument("--pilot-forecasts", help="Path to pilot forecast dir (required for confirmatory analysis; SHA-256 provenance verification)")
    a.add_argument("--registration-commit", help="Expected 40-char frozen commit SHA")
    a.add_argument("--exploratory-no-pilot", action="store_true", help="Explicit opt-in for non-confirmatory exploratory runs without pilot gate")
    a.add_argument("--exploratory-no-freeze", action="store_true")
    a.add_argument("--out", required=True)
    a.add_argument("--secondary-unanimous", action="store_true")
    a.add_argument("--reps", type=int, default=REPS)
    a.add_argument("--splits", type=int, default=SPLITS_PER_REP)
    a.add_argument("--n", type=int, default=N_LABELED)
    a.add_argument("--seed", type=int, default=PRIMARY_SEED)
    a.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))

    args = ap.parse_args()
    {"build-items": cmd_build_items, "forecast": cmd_forecast, "analyze-pilot": cmd_analyze_pilot, "analyze": cmd_analyze}[args.cmd](args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
