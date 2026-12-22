#!/usr/bin/env python3
"""Compute descriptive 21-set random-effects DL/HKSJ sensitivity (Exp 101d).

Appends Exp 112 (preregistered multi-frontier HelpSteer2, n=100) alongside Exp 101c's
20-set sensitivity (16 frozen Exp 101 + Exp 99 + Exp 100 + Exp 111 CodeSpec-A/B).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np
from scipy.stats import binomtest, norm, t as t_dist

REPO = Path(__file__).resolve().parents[3]
EXP112 = Path(__file__).resolve().parents[1]


def dl_hksj(means: list[float], ses: list[float], cis_lo: list[float], cis_hi: list[float]) -> dict:
    y = np.asarray(means, dtype=np.float64)
    se = np.asarray(ses, dtype=np.float64)
    v = np.maximum(se ** 2, 1e-12)
    k = len(y)
    w_fe = 1.0 / v
    mu_fe = float(np.sum(w_fe * y) / np.sum(w_fe))
    Q = float(np.sum(w_fe * (y - mu_fe) ** 2))
    df = k - 1
    c = float(np.sum(w_fe) - np.sum(w_fe ** 2) / np.sum(w_fe))
    tau2 = max(0.0, (Q - df) / c) if c > 0 else 0.0
    I2 = max(0.0, 100.0 * (Q - df) / Q) if Q > 0 else 0.0

    w_re = 1.0 / (v + tau2)
    mu_re = float(np.sum(w_re * y) / np.sum(w_re))
    se_dl = float(math.sqrt(1.0 / np.sum(w_re)))
    ci_dl = [mu_re - 1.959963984540054 * se_dl, mu_re + 1.959963984540054 * se_dl]
    p_dl = float(2.0 * norm.sf(abs(mu_re / se_dl))) if se_dl > 0 else 1.0

    q_hksj = float(np.sum(w_re * (y - mu_re) ** 2) / df) if df > 0 else 1.0
    se_hksj = float(math.sqrt(max(1.0, q_hksj) / np.sum(w_re)))
    t_crit = float(t_dist.ppf(0.975, df)) if df > 0 else 1.96
    ci_hksj = [mu_re - t_crit * se_hksj, mu_re + t_crit * se_hksj]
    p_hksj = float(2.0 * t_dist.sf(abs(mu_re / se_hksj), df)) if se_hksj > 0 and df > 0 else 1.0

    n_pos = int(np.sum(y > 0))
    sign_p = float(binomtest(n_pos, k, 0.5).pvalue)
    n_ci_pos = int(sum(1 for lo in cis_lo if lo > 0))
    n_ci_neg = int(sum(1 for hi in cis_hi if hi < 0))
    return {
        "k": k,
        "eq_mean": float(np.mean(y)),
        "eq_median": float(np.median(y)),
        "n_pos": n_pos,
        "sign_p": sign_p,
        "mu_re": mu_re,
        "se_dl": se_dl,
        "ci_dl": ci_dl,
        "p_dl": p_dl,
        "se_hksj": se_hksj,
        "ci_hksj": ci_hksj,
        "p_hksj": p_hksj,
        "Q": Q,
        "tau2": tau2,
        "I2_pct": I2,
        "n_ci_above_0": n_ci_pos,
        "n_ci_below_0": n_ci_neg,
    }


def main() -> int:
    m18 = json.loads(
        (REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_18sets_sensitivity.json").read_text(encoding="utf-8")
    )
    e111 = json.loads(
        (REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_results.json").read_text(encoding="utf-8")
    )
    e112 = json.loads((EXP112 / "results/exp112_results.json").read_text(encoding="utf-8"))

    rows = list(m18["datasets"])
    # Add CodeSpec-A and CodeSpec-B (All-11, matching Exp 101c)
    for key, sname in [("A__All11__m12", "codespec_a"), ("B20__All11__m10", "codespec_b")]:
        c = e111["within_pool"][key]
        rows.append(
            {
                "exp": "Exp111",
                "pool": "all11",
                "domain": "model_output",
                "set": sname,
                "spearman": {
                    "mean": c["vs_spearman_nrps_sp"]["mean"],
                    "lo": c["vs_spearman_nrps_sp"]["ci95_lo"],
                    "hi": c["vs_spearman_nrps_sp"]["ci95_hi"],
                    "se": c["vs_spearman_nrps_sp"]["sd"],
                },
                "pearson": {
                    "mean": c["vs_pearson_nrps_sp"]["mean"],
                    "lo": c["vs_pearson_nrps_sp"]["ci95_lo"],
                    "hi": c["vs_pearson_nrps_sp"]["ci95_hi"],
                    "se": c["vs_pearson_nrps_sp"]["sd"],
                },
            }
        )

    # Add Exp 112 primary n=100
    c112 = e112["primary_frontier_all"]["100"]
    rows.append(
        {
            "exp": "Exp112",
            "pool": "frontier6_3co",
            "domain": "model_output",
            "set": "helpsteer2_frontier6",
            "spearman": {
                "mean": c112["vs_spearman_nrps_sp"]["mean"],
                "lo": c112["vs_spearman_nrps_sp"]["ci95_lo"],
                "hi": c112["vs_spearman_nrps_sp"]["ci95_hi"],
                "se": c112["vs_spearman_nrps_sp"]["sd"],
            },
            "pearson": {
                "mean": c112["vs_pearson_nrps_sp"]["mean"],
                "lo": c112["vs_pearson_nrps_sp"]["ci95_lo"],
                "hi": c112["vs_pearson_nrps_sp"]["ci95_hi"],
                "se": c112["vs_pearson_nrps_sp"]["sd"],
            },
        }
    )

    out = {"note": "Descriptive 21-set sensitivity (Exp 101d): 18-set + Exp 111 CodeSpec-A/B + Exp 112 HelpSteer2 Frontier-6.", "subgroups": {}}
    for comp in ("spearman", "pearson"):
        out["subgroups"][comp] = {
            "all_21": dl_hksj(
                [r[comp]["mean"] for r in rows],
                [r[comp]["se"] for r in rows],
                [r[comp]["lo"] for r in rows],
                [r[comp]["hi"] for r in rows],
            )
        }
    out_path = EXP112 / "results/meta_analysis_21sets_sensitivity.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
