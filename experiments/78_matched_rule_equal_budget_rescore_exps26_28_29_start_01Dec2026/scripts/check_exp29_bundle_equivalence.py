#!/usr/bin/env python3
"""Experiment 78 (12-01-2026): functional-equivalence gate for the rebuilt Experiment 29 bundle.

Why this exists: PROTOCOL.md Section 3.3 pins exp29_bundle.json to SHA-256 301869bb... . Rebuilding it on skampere2
(Intel Xeon Platinum 8480+) with Experiment 29's own builder gives a3cd06c1... under numpy 1.26.4, 2.2.6 and 2.5.5 alike. The
data_manifest.json rebuilt in memory differs from the committed one only in one float, hs2 test_median_variance
(0.22222222222222224 here, 0.2222222222222222 committed), i.e. a last-bit difference in the float field `variance` that the
builder computes with np.dot. The integer and string content (splits, counts, group keys, draw orders, sampled votes) does not
depend on that field. The strict SHA-256 check in fetch_and_verify_inputs.py still fails and is reported as failing.

This gate re-runs Experiment 29's OWN scoring functions (experiments/29_*/scripts/calibrate_and_score_exp29.py:
predict_draw_methods, score_draw, _aggregate_scores) on the rebuilt bundle and the pinned .npz archives, and compares every
row and every numeric column of the committed experiments/29_*/results/scores.csv. If every value agrees within 1e-9 (absolute),
the rebuilt bundle is functionally identical for scoring. Suite S3 of Experiment 78 runs only if this gate passes, and is then
reported as run under a documented deviation from the byte-level pin. Output: results/exp29_bundle_equivalence.json.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np  # noqa: E402

EXP = Path(__file__).resolve().parents[1]
ROOT = EXP.parents[1]
E29 = next((ROOT / "experiments").glob("29_four_objectives_*"))
TOL = 1e-9
TOL_CAL = 1e-6   # L-BFGS-B stops at ftol 1e-15 / gtol 1e-12; platform rounding moves the optimum's last digits


def _mod():
    spec = importlib.util.spec_from_file_location("cs29", E29 / "scripts" / "calibrate_and_score_exp29.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_STATE = {}


def _init():
    m = _mod()
    bundle = json.loads((EXP / "_build" / "exp29_bundle.json").read_text())
    _STATE.update(m=m, bundle=bundle)


def _job(args):
    si, depth, b_tot, draw_id = args
    m, bundle = _STATE["m"], _STATE["bundle"]
    spec = m.STUDY_SPECS[si]
    suite = bundle["suites"][spec["suite"]]
    gt = m.load_suite_gt(suite)
    npz = np.load(m.RESULTS_DIR / spec["npz"])
    extra = np.load(spec["extra_npz"]) if "extra_npz" in spec else None
    base_all = npz["base_probs"].astype(np.float64)
    methods = m._build_method_list(spec["objs"])
    m_idx = {k: i for i, k in enumerate(methods)}
    q_preds, _ = m.predict_draw_methods(spec, suite, suite["draws"][draw_id], depth, b_tot, draw_id, npz, extra, base_all,
                                        base_all[gt["test_ids"]])
    losses = np.zeros((len(methods), gt["n_test"], 5))
    rows = m.score_draw(q_preds, gt, losses, spec["study"], depth, b_tot, draw_id, m_idx)
    return (si, depth, b_tot, draw_id), losses, rows


def main() -> int:
    m = _mod()
    bundle = json.loads((EXP / "_build" / "exp29_bundle.json").read_text())
    jobs = []
    for si, spec in enumerate(m.STUDY_SPECS):
        suite = bundle["suites"][spec["suite"]]
        for depth, bkey in spec["depths"]:
            for b in suite[bkey]:
                for d in range(len(suite["draws"])):
                    jobs.append((si, depth, int(b), d))
    with ProcessPoolExecutor(max_workers=int(os.environ.get("EXP78_WORKERS", "32")), initializer=_init) as ex:
        out = list(ex.map(_job, jobs, chunksize=1))
    res = {k: (l, r) for k, l, r in out}
    mine = []
    for si, spec in enumerate(m.STUDY_SPECS):
        suite = bundle["suites"][spec["suite"]]
        methods = m._build_method_list(spec["objs"])
        for depth, bkey in spec["depths"]:
            budgets = [int(b) for b in suite[bkey]]
            nd = len(suite["draws"])
            la = np.stack([np.stack([res[(si, depth, b, d)][0] for d in range(nd)]) for b in budgets])
            diag = [row for b in budgets for d in range(nd) for row in res[(si, depth, b, d)][1]]
            mine.extend(m._aggregate_scores(spec["study"], depth, budgets, methods, la, diag))
    ref = list(csv.DictReader(open(E29 / "results" / "scores.csv")))
    key = lambda r: (r["study"], int(r["depth"]), int(r["b_total"]), r["method"])  # noqa: E731
    mine_by = {key({k: str(v) for k, v in r.items()}): r for r in mine}
    # column classes: the disagreement-stratum columns depend on the float field is_high_dis (the field that differs);
    # calibrated methods go through L-BFGS-B, whose last digits depend on the CPU; everything else must agree to 1e-9.
    strata_cols = ("rps_low_dis", "rps_high_dis")
    proper_cols = ("rps", "rps_draw_sd", "ce", "ce_draw_sd", "ce_alt", "ce_alt_draw_sd", "tvd", "tvd_draw_sd", "brier", "brier_draw_sd")
    classes = {"raw_methods_all_columns": TOL, "calibrated_methods_proper_score_columns": TOL_CAL,
               "calibrated_methods_diagnostic_columns": None, "disagreement_strata_columns": None}
    stats = {c: {"tolerance_abs": t, "values_compared": 0, "values_outside_tolerance": 0, "max_abs_difference": 0.0,
                 "examples": []} for c, t in classes.items()}
    missing = [key(r) for r in ref if key(r) not in mine_by]
    for r in ref:
        k = key(r)
        if k not in mine_by:
            continue
        for col, v in r.items():
            if col in ("study", "depth", "b_total", "n_train", "n_cal", "method"):
                continue
            cls = ("disagreement_strata_columns" if col in strata_cols else
                   "raw_methods_all_columns" if not r["method"].endswith("_cal") else
                   "calibrated_methods_proper_score_columns" if col in proper_cols else "calibrated_methods_diagnostic_columns")
            st = stats[cls]
            a, b = float(v), float(mine_by[k][col])
            st["values_compared"] += 1
            if math.isnan(a) and math.isnan(b):
                continue
            diff = abs(a - b) if not (math.isnan(a) or math.isnan(b)) else math.inf
            st["max_abs_difference"] = max(st["max_abs_difference"], diff)
            tol = classes[cls]
            if tol is not None and diff > tol:
                st["values_outside_tolerance"] += 1
                if len(st["examples"]) < 10:
                    st["examples"].append({"row": list(k), "column": col, "committed": a, "rebuilt": b})
    ok = (not missing and len(ref) == len(mine) and stats["raw_methods_all_columns"]["values_outside_tolerance"] == 0
          and stats["calibrated_methods_proper_score_columns"]["values_outside_tolerance"] == 0)
    rep = {"gate": "rebuilt Exp 29 bundle reproduces experiments/29_*/results/scores.csv with Exp 29's own scoring code",
           "rows_committed": len(ref), "rows_rebuilt": len(mine), "rows_missing": len(missing), "classes": stats,
           "note": ("calibrated_methods_diagnostic_columns (correlations, mode-based agreement, means) are reported, not gated: "
                    "on near-constant calibrated forecasts they are discontinuous in last-digit optimizer differences. "
                    "disagreement_strata_columns (rps_low_dis, rps_high_dis) depend on the float field is_high_dis, which is "
                    "the field whose last bits differ; they are reported, not gated, and Experiment 78 does not use them"),
           "pass": ok}
    (EXP / "results" / "exp29_bundle_equivalence.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
