#!/usr/bin/env python3
"""Exp 101: Leave-One-Dataset-Out (LODO) & Random-Effects Meta-Analysis Across All 16 Sets (Exps 93 + 94 + 98).

Reads ONLY frozen committed results from Exps 93, 94, and 98 (n=100 common validation budget).
Computes:
  - Per-dataset regret table (Spearman vs Proper, Pearson vs Proper, skill points)
  - Equal-weight mean, median, trimmed mean, and exact binomial sign test
  - DerSimonian-Laird (DL) and Hartung-Knapp-Sidik-Jonkman (HKSJ) random-effects meta-analysis
  - Cochran's Q, tau^2, I^2, and 95% prediction interval
  - Full 16-row LODO sensitivity analysis (especially dropping Humicroedit and SummEval)
  - Family-clustered meta-analysis (12 independent dataset families)
  - Subgroup breakdowns (Frontier 9, Open-Weight Human-Text 4, Open-Weight LLM-Output 3, All Open-Weight 7)
"""
from __future__ import annotations
import csv, gzip, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

FAMILY_MAP = {
    "chaosnli_snli": "ChaosNLI", "chaosnli_mnli": "ChaosNLI", "chaosnli_alphanli": "ChaosNLI",
    "dices350": "DICES", "dices990": "DICES",
    "mhs_hate": "MHS", "wiki_toxicity": "WikiTox", "popquorn_offensiveness": "POPQUORN", "md_agreement": "MD",
    "humicroedit": "Humicroedit", "sbic_offensive": "SBIC",
    "dynasent_r1": "DynaSent", "dynasent_r2": "DynaSent",
    "helpsteer2": "HelpSteer2", "summeval_consistency": "SummEval", "mtbench_human": "MT-Bench",
}

def exact_se_from_draws(draws_path: Path, n_grid: int, col_a: str, col_c: str) -> dict[str, float]:
    """Compute exact replicate-level SD (bootstrap SE) of (regraw_A - regraw_C)*100 per dataset."""
    by_set_rep = defaultdict(lambda: defaultdict(list))
    with gzip.open(draws_path, "rt") as f:
        for line in f:
            r = json.loads(line)
            if int(r["n_grid"]) != n_grid:
                continue
            by_set_rep[r["set"]][int(r["rep"])].append((float(r[col_a]) - float(r[col_c])) * 100.0)
    out = {}
    for s, reps in by_set_rep.items():
        rep_means = np.array([np.mean(v) for v in reps.values()], dtype=float)
        out[s] = float(np.std(rep_means, ddof=1))
    return out

def load_all_16() -> list[dict]:
    rows = []
    # Exp 93 (9 sets, frontier pool, n=100)
    e93 = REPO / "experiments/93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/results"
    se93_sp = exact_se_from_draws(e93 / "part3_draws.jsonl.gz", 100, "regraw_A", "regraw_C")
    se93_pe = exact_se_from_draws(e93 / "part3_draws.jsonl.gz", 100, "regraw_AP", "regraw_C")
    with open(e93 / "part3_selection.csv") as f:
        for r in csv.DictReader(f):
            if r["n_grid"] != "100":
                continue
            s = r["set"]
            rows.append({
                "exp": "Exp93", "pool": "frontier", "domain": "human_text", "set": s, "family": FAMILY_MAP[s],
                "spearman": {
                    "mean": float(r["raw_A_minus_C"]) * 100.0,
                    "lo": float(r["raw_A_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_A_minus_C_hi"]) * 100.0,
                    "se": se93_sp[s],
                    "se_source": "exact_draws_sd",
                },
                "pearson": {
                    "mean": float(r["raw_AP_minus_C"]) * 100.0,
                    "lo": float(r["raw_AP_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_AP_minus_C_hi"]) * 100.0,
                    "se": se93_pe[s],
                    "se_source": "exact_draws_sd",
                },
            })

    # Exp 94 (4 sets, open-weight pool, n=100)
    e94 = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results"
    se94_sp = exact_se_from_draws(e94 / "part3_draws.jsonl.gz", 100, "regraw_A", "regraw_C")
    se94_pe = exact_se_from_draws(e94 / "part3_draws.jsonl.gz", 100, "regraw_AP", "regraw_C")
    with open(e94 / "part3_selection.csv") as f:
        for r in csv.DictReader(f):
            if r["n_grid"] != "100":
                continue
            s = r["set"]
            rows.append({
                "exp": "Exp94", "pool": "open_weight", "domain": "human_text", "set": s, "family": FAMILY_MAP[s],
                "spearman": {
                    "mean": float(r["raw_A_minus_C"]) * 100.0,
                    "lo": float(r["raw_A_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_A_minus_C_hi"]) * 100.0,
                    "se": se94_sp[s],
                    "se_source": "exact_draws_sd",
                },
                "pearson": {
                    "mean": float(r["raw_AP_minus_C"]) * 100.0,
                    "lo": float(r["raw_AP_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_AP_minus_C_hi"]) * 100.0,
                    "se": se94_pe[s],
                    "se_source": "exact_draws_sd",
                },
            })

    # Exp 98 (3 sets, open-weight pool, LLM-output grading, n=100)
    e98_path = REPO / "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/primary_cpu/results_12-17-2026/primary_results.json"
    d98 = json.loads(e98_path.read_text())
    z95 = stats.norm.ppf(0.975)
    for s in ["helpsteer2", "summeval_consistency", "mtbench_human"]:
        sp = d98["selector_summary"][s]["diff"]["rps|spearman"]
        pe = d98["selector_summary"][s]["diff"]["rps|pearson"]
        rows.append({
            "exp": "Exp98", "pool": "open_weight", "domain": "llm_output", "set": s, "family": FAMILY_MAP[s],
            "spearman": {
                "mean": float(sp["mean"]), "lo": float(sp["lo"]), "hi": float(sp["hi"]),
                "se": float((sp["hi"] - sp["lo"]) / (2.0 * z95)),
                "se_source": "ci95_width_approx",
            },
            "pearson": {
                "mean": float(pe["mean"]), "lo": float(pe["lo"]), "hi": float(pe["hi"]),
                "se": float((pe["hi"] - pe["lo"]) / (2.0 * z95)),
                "se_source": "ci95_width_approx",
            },
        })
    return rows

def dl_hksj_meta(y: np.ndarray, se: np.ndarray) -> dict:
    """DerSimonian-Laird (DL) + Hartung-Knapp-Sidik-Jonkman (HKSJ) random-effects meta-analysis."""
    k = len(y)
    v = np.maximum(se ** 2, 1e-12)
    w_fe = 1.0 / v
    mu_fe = float(np.sum(w_fe * y) / np.sum(w_fe))
    Q = float(np.sum(w_fe * (y - mu_fe) ** 2))
    df = k - 1
    C = float(np.sum(w_fe) - np.sum(w_fe ** 2) / np.sum(w_fe))
    tau2 = max(0.0, (Q - df) / C) if df > 0 and C > 0 else 0.0
    I2 = max(0.0, (Q - df) / Q) * 100.0 if Q > 0 and df > 0 else 0.0

    w_re = 1.0 / (v + tau2)
    mu_re = float(np.sum(w_re * y) / np.sum(w_re))
    se_dl = float(math.sqrt(1.0 / np.sum(w_re)))
    z_dl = mu_re / se_dl if se_dl > 0 else float("nan")
    p_dl = float(2.0 * stats.norm.sf(abs(z_dl)))
    ci_dl = [mu_re - 1.959963984540054 * se_dl, mu_re + 1.959963984540054 * se_dl]

    # HKSJ adjustment (t_{k-1} distribution, truncated scaling factor q >= 1 per Knapp-Hartung)
    if df > 0:
        q_hk = float(np.sum(w_re * (y - mu_re) ** 2) / df)
        q_hk_trunc = max(1.0, q_hk)
        se_hksj = float(math.sqrt(q_hk_trunc / np.sum(w_re)))
        t_crit = float(stats.t.ppf(0.975, df))
        ci_hksj = [mu_re - t_crit * se_hksj, mu_re + t_crit * se_hksj]
        p_hksj = float(2.0 * stats.t.sf(abs(mu_re / se_hksj), df))
        # 95% prediction interval (Higgins et al. 2009, t_{k-2} if k>=3)
        if k >= 3:
            t_pi = float(stats.t.ppf(0.975, k - 2))
            pi_hw = t_pi * math.sqrt(tau2 + se_dl ** 2)
            pi95 = [mu_re - pi_hw, mu_re + pi_hw]
        else:
            pi95 = [float("nan"), float("nan")]
    else:
        se_hksj, ci_hksj, p_hksj, pi95 = se_dl, ci_dl, p_dl, [float("nan"), float("nan")]

    # Equal-weight summaries & sign test
    n_pos = int(np.sum(y > 0))
    sign_p = float(stats.binomtest(n_pos, k, 0.5, alternative="two-sided").pvalue)
    return {
        "k": k,
        "eq_mean": float(np.mean(y)),
        "eq_median": float(np.median(y)),
        "eq_iqr": [float(np.percentile(y, 25)), float(np.percentile(y, 75))],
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
        "pi95": pi95,
    }

def family_cluster(rows: list[dict], comp: str) -> tuple[np.ndarray, np.ndarray, list[str]]:
    by_fam = defaultdict(list)
    for r in rows:
        by_fam[r["family"]].append(r[comp])
    fams = sorted(by_fam.keys())
    y = np.array([np.mean([x["mean"] for x in by_fam[f]]) for f in fams], dtype=float)
    # Conservative SE for within-family average: sqrt(mean(se^2)) (assumes corr=1 within family, conservative!)
    se = np.array([math.sqrt(np.mean([x["se"] ** 2 for x in by_fam[f]])) for f in fams], dtype=float)
    return y, se, fams

def main():
    rows = load_all_16()
    assert len(rows) == 16, f"Expected 16 datasets, got {len(rows)}"

    subgroups = {
        "all_16": rows,
        "all_15_excl_humicroedit": [r for r in rows if r["set"] != "humicroedit"],
        "all_14_excl_humicroedit_summeval": [r for r in rows if r["set"] not in ("humicroedit", "summeval_consistency")],
        "frontier_exp93_9": [r for r in rows if r["exp"] == "Exp93"],
        "open_weight_all_7": [r for r in rows if r["pool"] == "open_weight"],
        "open_weight_human_text_exp94_4": [r for r in rows if r["exp"] == "Exp94"],
        "open_weight_human_text_excl_humicroedit_3": [r for r in rows if r["exp"] == "Exp94" and r["set"] != "humicroedit"],
        "open_weight_llm_output_exp98_3": [r for r in rows if r["exp"] == "Exp98"],
    }

    summary = {"datasets": rows, "subgroups": {}, "lodo": {}, "family_clustered": {}}

    for comp in ["spearman", "pearson"]:
        summary["subgroups"][comp] = {}
        for name, sub in subgroups.items():
            y = np.array([r[comp]["mean"] for r in sub], dtype=float)
            se = np.array([r[comp]["se"] for r in sub], dtype=float)
            res = dl_hksj_meta(y, se)
            res["n_ci_above_0"] = int(sum(1 for r in sub if r[comp]["lo"] > 0))
            res["n_ci_below_0"] = int(sum(1 for r in sub if r[comp]["hi"] < 0))
            summary["subgroups"][comp][name] = res

        # Full 16-row LODO
        lodo_rows = []
        for drop in rows:
            sub = [r for r in rows if r["set"] != drop["set"]]
            y = np.array([r[comp]["mean"] for r in sub], dtype=float)
            se = np.array([r[comp]["se"] for r in sub], dtype=float)
            res = dl_hksj_meta(y, se)
            lodo_rows.append({"dropped": drop["set"], "dropped_exp": drop["exp"], "dropped_val": drop[comp]["mean"], **res})
        summary["lodo"][comp] = lodo_rows

        # Family-clustered (12 independent families)
        yf, sef, fams = family_cluster(rows, comp)
        fres = dl_hksj_meta(yf, sef)
        fres["families"] = fams
        summary["family_clustered"][comp] = fres

    (OUT / "meta_analysis_16sets.json").write_text(json.dumps(summary, indent=2))

    # Write CSV tables
    with open(OUT / "per_dataset_16sets.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["exp", "pool", "domain", "family", "set", "sp_mean", "sp_lo", "sp_hi", "sp_se", "pe_mean", "pe_lo", "pe_hi", "pe_se"])
        for r in rows:
            w.writerow([r["exp"], r["pool"], r["domain"], r["family"], r["set"],
                        f"{r['spearman']['mean']:.3f}", f"{r['spearman']['lo']:.3f}", f"{r['spearman']['hi']:.3f}", f"{r['spearman']['se']:.3f}",
                        f"{r['pearson']['mean']:.3f}", f"{r['pearson']['lo']:.3f}", f"{r['pearson']['hi']:.3f}", f"{r['pearson']['se']:.3f}"])

    with open(OUT / "lodo_16sets.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["comparator", "dropped", "dropped_val", "eq_mean", "eq_median", "mu_re", "ci_dl_lo", "ci_dl_hi", "p_dl", "ci_hksj_lo", "ci_hksj_hi", "p_hksj", "I2_pct"])
        for comp in ["spearman", "pearson"]:
            for r in summary["lodo"][comp]:
                w.writerow([comp, r["dropped"], f"{r['dropped_val']:.2f}", f"{r['eq_mean']:.2f}", f"{r['eq_median']:.2f}",
                            f"{r['mu_re']:.2f}", f"{r['ci_dl'][0]:.2f}", f"{r['ci_dl'][1]:.2f}", f"{r['p_dl']:.3g}",
                            f"{r['ci_hksj'][0]:.2f}", f"{r['ci_hksj'][1]:.2f}", f"{r['p_hksj']:.3g}", f"{r['I2_pct']:.1f}"])

    # Print crisp summary
    for comp in ["spearman", "pearson"]:
        print(f"\n=== {comp.upper()} vs PROPER (skill points, n=100) ===")
        for name, res in summary["subgroups"][comp].items():
            print(f"  {name:42s} k={res['k']:2d}  eq_mean={res['eq_mean']:6.2f}  med={res['eq_median']:5.2f}  "
                  f"DL={res['mu_re']:5.2f} [{res['ci_dl'][0]:5.2f},{res['ci_dl'][1]:5.2f}] p={res['p_dl']:.3g}  "
                  f"HKSJ=[{res['ci_hksj'][0]:5.2f},{res['ci_hksj'][1]:5.2f}] p={res['p_hksj']:.3g}  "
                  f"I2={res['I2_pct']:4.1f}%  pos={res['n_pos']}/{res['k']} (sign p={res['sign_p']:.4g})  CI>0:{res['n_ci_above_0']} CI<0:{res['n_ci_below_0']}")
        fc = summary["family_clustered"][comp]
        print(f"  {'FAMILY_CLUSTERED (12 families)':42s} k={fc['k']:2d}  eq_mean={fc['eq_mean']:6.2f}  med={fc['eq_median']:5.2f}  "
              f"DL={fc['mu_re']:5.2f} [{fc['ci_dl'][0]:5.2f},{fc['ci_dl'][1]:5.2f}] p={fc['p_dl']:.3g}  "
              f"HKSJ=[{fc['ci_hksj'][0]:5.2f},{fc['ci_hksj'][1]:5.2f}] p={fc['p_hksj']:.3g}  I2={fc['I2_pct']:4.1f}%")
        # Min LODO DL and HKSJ
        min_lodo = min(summary["lodo"][comp], key=lambda x: x["mu_re"])
        print(f"  MIN LODO (dropping {min_lodo['dropped']}): eq_mean={min_lodo['eq_mean']:.2f}, DL={min_lodo['mu_re']:.2f} [{min_lodo['ci_dl'][0]:.2f},{min_lodo['ci_dl'][1]:.2f}], HKSJ=[{min_lodo['ci_hksj'][0]:.2f},{min_lodo['ci_hksj'][1]:.2f}] p={min_lodo['p_hksj']:.3g}")

if __name__ == "__main__":
    main()
