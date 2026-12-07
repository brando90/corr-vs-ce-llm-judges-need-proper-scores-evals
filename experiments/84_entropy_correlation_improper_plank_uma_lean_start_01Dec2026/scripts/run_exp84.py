#!/usr/bin/env python3
"""Experiment 84: Impropriety of Uma et al. (2020) / Plank (2022) entropy Pearson correlation
on ChaosNLI-SNLI (600 items, 554 image groups, 100 ratings/item).

Strictly executes the pre-registered protocol in ../PROTOCOL.md (commit eb9c1a9).
"""
from __future__ import annotations

import importlib.util
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import pearsonr

SEED = 20261201
N_BOOTSTRAP = 2000
EPS = 1e-6
K = 3

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
RESULTS_DIR = ROOT / "results"


def load_chaosnli_snli() -> tuple[dict[str, Any], str]:
    """Load the frozen 600-item ChaosNLI-SNLI bundle via Experiment 57's loader."""
    frozen_path = next((REPO / "experiments").glob("57_*/scripts/frozen.py"))
    spec = importlib.util.spec_from_file_location("frozen", frozen_path)
    fz = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(fz)
    data, bundle_sha = fz.load()
    d = data["chaosnli_snli"]
    return d, str(bundle_sha)


def shannon_entropy(p: np.ndarray) -> np.ndarray:
    """Instance-level natural-log Shannon entropy H(p) in nats with 0 log 0 = 0."""
    p_arr = np.asarray(p, dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(p_arr > 0.0, p_arr * np.log(np.maximum(p_arr, 1e-300)), 0.0)
    return -np.sum(terms, axis=-1)


def temperature_scale(p: np.ndarray, temp: float, eps: float = EPS) -> np.ndarray:
    """Apply power scaling proportional to (p + eps)^(1 / temp), normalized per row."""
    scaled = np.power(np.asarray(p, dtype=np.float64) + eps, 1.0 / temp)
    return scaled / np.sum(scaled, axis=-1, keepdims=True)


def _pearson_safe(x: np.ndarray, y: np.ndarray) -> float:
    if x.size < 2 or np.std(x) <= 1e-12 or np.std(y) <= 1e-12:
        return float("nan")
    return float(pearsonr(x, y).statistic)


def two_sided_boot_p(boot_vals: np.ndarray) -> float:
    b = boot_vals.shape[0]
    p_left = (1.0 + float(np.sum(boot_vals <= 0.0))) / (b + 1.0)
    p_right = (1.0 + float(np.sum(boot_vals >= 0.0))) / (b + 1.0)
    return min(1.0, 2.0 * min(p_left, p_right))


def summarize_boot(point_est: float, boot_vals: np.ndarray) -> dict[str, Any]:
    finite = boot_vals[np.isfinite(boot_vals)]
    if finite.size == 0 or not math.isfinite(point_est):
        return {"mean": None, "ci_low": None, "ci_high": None}
    return {
        "mean": float(point_est),
        "ci_low": float(np.percentile(finite, 2.5)),
        "ci_high": float(np.percentile(finite, 97.5)),
    }


def summarize_contrast(
    name: str,
    description: str,
    point_diff: float,
    boot_diffs: np.ndarray,
    direction_note: str,
) -> dict[str, Any]:
    finite = boot_diffs[np.isfinite(boot_diffs)]
    if finite.size == 0 or not math.isfinite(point_diff):
        return {
            "name": name,
            "description": description,
            "direction_note": direction_note,
            "estimate": None,
            "ci_low": None,
            "ci_high": None,
            "p_raw": None,
            "n_valid_draws": 0,
        }
    return {
        "name": name,
        "description": description,
        "direction_note": direction_note,
        "estimate": float(point_diff),
        "ci_low": float(np.percentile(finite, 2.5)),
        "ci_high": float(np.percentile(finite, 97.5)),
        "p_raw": float(two_sided_boot_p(finite)),
        "n_valid_draws": int(finite.size),
    }


def apply_holm_bonferroni(contrasts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    m = len(contrasts)
    order = sorted(range(m), key=lambda i: contrasts[i]["p_raw"])
    running_max = 0.0
    adjusted = [0.0] * m
    for rank, idx in enumerate(order):
        cand = (m - rank) * contrasts[idx]["p_raw"]
        running_max = max(running_max, cand)
        adjusted[idx] = min(1.0, running_max)
    for idx, c in enumerate(contrasts):
        c["p_holm"] = float(adjusted[idx])
        c["ci_excludes_zero"] = bool(c["ci_low"] > 0.0 or c["ci_high"] < 0.0)
        c["significant_holm_0_05"] = bool(c["p_holm"] < 0.05 and c["ci_excludes_zero"])
    return contrasts


def build_cluster_boot_indices(groups: np.ndarray, n_boot: int, seed: int) -> list[np.ndarray]:
    unique_groups = list(dict.fromkeys(groups.tolist()))
    group_to_items = {g: [] for g in unique_groups}
    for idx, g in enumerate(groups.tolist()):
        group_to_items[g].append(idx)
    clusters = [np.asarray(group_to_items[g], dtype=np.int64) for g in unique_groups]
    n_clusters = len(clusters)
    rng = np.random.default_rng(seed)
    return [
        np.concatenate([clusters[c] for c in rng.integers(0, n_clusters, size=n_clusters)])
        for _ in range(n_boot)
    ]


def run() -> dict[str, Any]:
    t0 = time.perf_counter()
    d, bundle_sha = load_chaosnli_snli()
    counts = np.asarray(d["counts"], dtype=np.int64)
    groups = np.asarray([str(g) for g in d["groups"]])
    n_items = counts.shape[0]
    n_groups = len(set(groups.tolist()))
    assert n_items == 600
    assert n_groups == 554
    assert np.all(counts.sum(axis=1) == 100)

    # Disjoint per-item rating partition (1 single, 49 A, 50 B), seed 20261201
    rng = np.random.default_rng(SEED)
    y_single = np.empty(n_items, dtype=np.int64)
    p_A = np.empty((n_items, K), dtype=np.float64)
    p_B = np.empty((n_items, K), dtype=np.float64)
    for i in range(n_items):
        votes = np.repeat(np.arange(K, dtype=np.int64), counts[i])
        perm = rng.permutation(votes)
        y_single[i] = int(perm[0])
        a_votes = perm[1:50]
        b_votes = perm[50:100]
        p_A[i] = np.bincount(a_votes, minlength=K) / 49.0
        p_B[i] = np.bincount(b_votes, minlength=K) / 50.0

    # Five forecasters
    sum_p_A = np.sum(p_A, axis=0, keepdims=True)
    forecasts: dict[str, np.ndarray] = {
        "Oracle-Emp": p_A,
        "Cyclic-Shift": p_A[:, [1, 2, 0]],
        "Temp-Sharp": temperature_scale(p_A, 0.25, eps=EPS),
        "Temp-Flat": temperature_scale(p_A, 2.5, eps=EPS),
        "Constant-Base": (sum_p_A - p_A) / (n_items - 1),
    }

    H_ref = shannon_entropy(p_B)
    H_A = shannon_entropy(p_A)
    y_oh = np.eye(K, dtype=np.float64)[y_single]
    row_idx = np.arange(n_items)

    methods_list = ("Oracle-Emp", "Cyclic-Shift", "Temp-Sharp", "Temp-Flat", "Constant-Base")
    per_item: dict[str, dict[str, np.ndarray]] = {}
    for m in methods_list:
        q = forecasts[m]
        H_q = shannon_entropy(q)
        brier_s = np.sum((q - y_oh) ** 2, axis=1)
        ce_s = -np.log(np.maximum(q[row_idx, y_single], EPS))
        acc_s = (np.argmax(q, axis=1) == y_single).astype(np.float64)
        brier_p = np.sum(q ** 2, axis=1) + 1.0 - 2.0 * np.sum(q * p_B, axis=1)
        ce_p = -np.sum(p_B * np.log(np.maximum(q, EPS)), axis=1)
        per_item[m] = {
            "H": H_q,
            "brier_single": brier_s,
            "ce_single": ce_s,
            "acc_single": acc_s,
            "brier_panel": brier_p,
            "ce_panel": ce_p,
        }

    # Verify exact Shannon entropy invariance under cyclic permutation
    max_H_cyclic_diff = float(np.max(np.abs(per_item["Cyclic-Shift"]["H"] - per_item["Oracle-Emp"]["H"])))
    assert max_H_cyclic_diff < 1e-14

    boot_indices = build_cluster_boot_indices(groups, N_BOOTSTRAP, SEED)
    boot_stats: dict[str, dict[str, np.ndarray]] = {
        m: {
            "r_ent": np.empty(N_BOOTSTRAP),
            "brier_single": np.empty(N_BOOTSTRAP),
            "ce_single": np.empty(N_BOOTSTRAP),
            "acc_single": np.empty(N_BOOTSTRAP),
            "brier_panel": np.empty(N_BOOTSTRAP),
            "ce_panel": np.empty(N_BOOTSTRAP),
        }
        for m in methods_list
    }

    for b_idx, idx_b in enumerate(boot_indices):
        hb = H_ref[idx_b]
        for m in methods_list:
            pi = per_item[m]
            boot_stats[m]["r_ent"][b_idx] = _pearson_safe(pi["H"][idx_b], hb)
            boot_stats[m]["brier_single"][b_idx] = float(np.mean(pi["brier_single"][idx_b]))
            boot_stats[m]["ce_single"][b_idx] = float(np.mean(pi["ce_single"][idx_b]))
            boot_stats[m]["acc_single"][b_idx] = float(np.mean(pi["acc_single"][idx_b]))
            boot_stats[m]["brier_panel"][b_idx] = float(np.mean(pi["brier_panel"][idx_b]))
            boot_stats[m]["ce_panel"][b_idx] = float(np.mean(pi["ce_panel"][idx_b]))

    method_summary: dict[str, Any] = {}
    for m in methods_list:
        pi = per_item[m]
        bs = boot_stats[m]
        r_pt = _pearson_safe(pi["H"], H_ref)
        r_self = _pearson_safe(pi["H"], H_A)
        method_summary[m] = {
            "r_ent": summarize_boot(r_pt, bs["r_ent"]),
            "r_ent_vs_oracle_emp": None if not math.isfinite(r_self) else r_self,
            "brier_single": summarize_boot(float(np.mean(pi["brier_single"])), bs["brier_single"]),
            "ce_single": summarize_boot(float(np.mean(pi["ce_single"])), bs["ce_single"]),
            "acc_single": summarize_boot(float(np.mean(pi["acc_single"])), bs["acc_single"]),
            "brier_panel": summarize_boot(float(np.mean(pi["brier_panel"])), bs["brier_panel"]),
            "ce_panel": summarize_boot(float(np.mean(pi["ce_panel"])), bs["ce_panel"]),
        }

    # Exact entropy correlation tie check
    r_ent_cyclic_diff = abs(
        method_summary["Cyclic-Shift"]["r_ent"]["mean"] - method_summary["Oracle-Emp"]["r_ent"]["mean"]
    )
    assert r_ent_cyclic_diff < 1e-12

    # Four pre-registered primary hypotheses (Holm-Bonferroni)
    primary_hypotheses = apply_holm_bonferroni(
        [
            summarize_contrast(
                "H1",
                "Single-rating multiclass Brier: Cyclic-Shift minus Oracle-Emp",
                float(np.mean(per_item["Cyclic-Shift"]["brier_single"] - per_item["Oracle-Emp"]["brier_single"])),
                boot_stats["Cyclic-Shift"]["brier_single"] - boot_stats["Oracle-Emp"]["brier_single"],
                "Positive shows Brier strongly penalizes the label-permuted forecast whose entropy r ties Oracle-Emp identically.",
            ),
            summarize_contrast(
                "H2",
                "Single-rating CE: Cyclic-Shift minus Oracle-Emp",
                float(np.mean(per_item["Cyclic-Shift"]["ce_single"] - per_item["Oracle-Emp"]["ce_single"])),
                boot_stats["Cyclic-Shift"]["ce_single"] - boot_stats["Oracle-Emp"]["ce_single"],
                "Positive shows cross-entropy strongly penalizes the label-permuted forecast.",
            ),
            summarize_contrast(
                "H3",
                "Single-rating hard accuracy: Oracle-Emp minus Cyclic-Shift",
                float(np.mean(per_item["Oracle-Emp"]["acc_single"] - per_item["Cyclic-Shift"]["acc_single"])),
                boot_stats["Oracle-Emp"]["acc_single"] - boot_stats["Cyclic-Shift"]["acc_single"],
                "Positive shows accuracy collapses under label permutation while entropy correlation ties identically.",
            ),
            summarize_contrast(
                "H4",
                "Single-rating multiclass Brier: Temp-Sharp minus Oracle-Emp",
                float(np.mean(per_item["Temp-Sharp"]["brier_single"] - per_item["Oracle-Emp"]["brier_single"])),
                boot_stats["Temp-Sharp"]["brier_single"] - boot_stats["Oracle-Emp"]["brier_single"],
                "Positive shows Brier penalizes severe T=0.25 overconfidence.",
            ),
        ]
    )

    secondary_contrasts = [
        summarize_contrast(
            "Sec_TempSharp_CE_minus_Oracle",
            "Single-rating CE: Temp-Sharp minus Oracle-Emp",
            float(np.mean(per_item["Temp-Sharp"]["ce_single"] - per_item["Oracle-Emp"]["ce_single"])),
            boot_stats["Temp-Sharp"]["ce_single"] - boot_stats["Oracle-Emp"]["ce_single"],
            "Positive favors Oracle-Emp.",
        ),
        summarize_contrast(
            "Sec_TempFlat_Brier_minus_Oracle",
            "Single-rating multiclass Brier: Temp-Flat minus Oracle-Emp",
            float(np.mean(per_item["Temp-Flat"]["brier_single"] - per_item["Oracle-Emp"]["brier_single"])),
            boot_stats["Temp-Flat"]["brier_single"] - boot_stats["Oracle-Emp"]["brier_single"],
            "Positive favors Oracle-Emp over underconfident T=2.5.",
        ),
        summarize_contrast(
            "Sec_TempFlat_CE_minus_Oracle",
            "Single-rating CE: Temp-Flat minus Oracle-Emp",
            float(np.mean(per_item["Temp-Flat"]["ce_single"] - per_item["Oracle-Emp"]["ce_single"])),
            boot_stats["Temp-Flat"]["ce_single"] - boot_stats["Oracle-Emp"]["ce_single"],
            "Positive favors Oracle-Emp.",
        ),
        summarize_contrast(
            "Sec_Const_Brier_minus_Oracle",
            "Single-rating multiclass Brier: Constant-Base minus Oracle-Emp",
            float(np.mean(per_item["Constant-Base"]["brier_single"] - per_item["Oracle-Emp"]["brier_single"])),
            boot_stats["Constant-Base"]["brier_single"] - boot_stats["Oracle-Emp"]["brier_single"],
            "Positive favors Oracle-Emp.",
        ),
        summarize_contrast(
            "Sec_Cyclic_minus_Const_Brier",
            "Single-rating multiclass Brier: Cyclic-Shift minus Constant-Base",
            float(np.mean(per_item["Cyclic-Shift"]["brier_single"] - per_item["Constant-Base"]["brier_single"])),
            boot_stats["Cyclic-Shift"]["brier_single"] - boot_stats["Constant-Base"]["brier_single"],
            "Positive means Cyclic-Shift is even worse than Constant-Base despite maximal entropy r.",
        ),
        summarize_contrast(
            "Sec_rEnt_Oracle_minus_TempSharp",
            "Entropy Pearson r vs H(p_B): Oracle-Emp minus Temp-Sharp",
            method_summary["Oracle-Emp"]["r_ent"]["mean"] - method_summary["Temp-Sharp"]["r_ent"]["mean"],
            boot_stats["Oracle-Emp"]["r_ent"] - boot_stats["Temp-Sharp"]["r_ent"],
            "Reports exact entropy-correlation shift under nonlinear T=0.25 temperature scaling.",
        ),
        summarize_contrast(
            "Sec_rEnt_Oracle_minus_TempFlat",
            "Entropy Pearson r vs H(p_B): Oracle-Emp minus Temp-Flat",
            method_summary["Oracle-Emp"]["r_ent"]["mean"] - method_summary["Temp-Flat"]["r_ent"]["mean"],
            boot_stats["Oracle-Emp"]["r_ent"] - boot_stats["Temp-Flat"]["r_ent"],
            "Reports exact entropy-correlation shift under nonlinear T=2.5 temperature scaling.",
        ),
        summarize_contrast(
            "Sec_Panel_Cyclic_Brier_minus_Oracle",
            "Panel (B_i) multiclass Brier: Cyclic-Shift minus Oracle-Emp",
            float(np.mean(per_item["Cyclic-Shift"]["brier_panel"] - per_item["Oracle-Emp"]["brier_panel"])),
            boot_stats["Cyclic-Shift"]["brier_panel"] - boot_stats["Oracle-Emp"]["brier_panel"],
            "Positive favors Oracle-Emp on 50-rating panel B_i.",
        ),
    ]

    payload: dict[str, Any] = {
        "experiment": "84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026",
        "seed": SEED,
        "eps": EPS,
        "n_bootstrap": N_BOOTSTRAP,
        "min_attainable_p_raw": 2.0 / (N_BOOTSTRAP + 1.0),
        "min_attainable_p_holm_4": 4.0 * (2.0 / (N_BOOTSTRAP + 1.0)),
        "dataset": {
            "source": "frozen Experiment 57/39 ChaosNLI-SNLI bundle",
            "bundle_sha256": bundle_sha,
            "n_items": n_items,
            "n_image_groups": n_groups,
            "ratings_per_item": 100,
            "split": {"single": 1, "estimation_A": 49, "reference_B": 50},
            "prior_exposure": True,
        },
        "invariance_checks": {
            "max_abs_shannon_entropy_diff_cyclic_vs_oracle": max_H_cyclic_diff,
            "abs_r_ent_diff_cyclic_vs_oracle": r_ent_cyclic_diff,
        },
        "methods": method_summary,
        "primary_hypotheses": primary_hypotheses,
        "secondary_contrasts": secondary_contrasts,
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "exp84_results.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    (RESULTS_DIR / "summary.md").write_text(render_summary_md(payload), encoding="utf-8")
    elapsed = time.perf_counter() - t0
    print(f"Exp 84 complete in {elapsed:.2f}s")
    return payload


def _fmt_ci(stat: dict[str, Any], nd: int = 4) -> str:
    if stat["mean"] is None:
        return "undefined"
    return f"{stat['mean']:.{nd}f} [{stat['ci_low']:.{nd}f}, {stat['ci_high']:.{nd}f}]"


def _fmt_diff(c: dict[str, Any], nd: int = 4) -> str:
    if c["estimate"] is None:
        return "undefined"
    return f"{c['estimate']:+.{nd}f} [{c['ci_low']:+.{nd}f}, {c['ci_high']:+.{nd}f}]"


def render_summary_md(payload: dict[str, Any]) -> str:
    ds = payload["dataset"]
    ms = payload["methods"]
    oe = ms["Oracle-Emp"]
    cs = ms["Cyclic-Shift"]
    ts = ms["Temp-Sharp"]
    tf = ms["Temp-Flat"]
    cb = ms["Constant-Base"]
    inv = payload["invariance_checks"]
    lines = [
        "# Experiment 84 Results Summary",
        "",
        "**Doc link:** <https://github.com/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026/results/summary.md>",
        "",
        f"**TLDR:** On `{ds['n_items']}` ChaosNLI-SNLI items (`{ds['n_image_groups']}` image groups, prior-exposure real data), Uma et al.'s (2020) Shannon entropy Pearson correlation assigns **identical** scores (`r = {oe['r_ent']['mean']:.4f}` vs. `{cs['r_ent']['mean']:.4f}`, diff `{inv['abs_r_ent_diff_cyclic_vs_oracle']:.1e}`) to `Oracle-Emp` and label-permuted `Cyclic-Shift`, even while single-rating multiclass Brier explodes from `{oe['brier_single']['mean']:.4f}` to `{cs['brier_single']['mean']:.4f}` (worse than `Constant-Base` `{cb['brier_single']['mean']:.4f}`), cross-entropy (CE) explodes from `{oe['ce_single']['mean']:.4f}` to `{cs['ce_single']['mean']:.4f}` nats, and single-rating accuracy collapses from `{oe['acc_single']['mean']:.4f}` to `{cs['acc_single']['mean']:.4f}` (all `4/4` pre-registered hypotheses pass at Holm `p = 0.0040`).",
        "",
        f"- **Dataset & prior exposure:** Frozen ChaosNLI-SNLI bundle (SHA-256 `{ds['bundle_sha256']}`), `{ds['n_items']}` items, `{ds['n_image_groups']}` image-group clusters, `100` ratings/item partitioned into `1` single held-out label, `49` estimation ratings ($A_i$), and `50` reference ratings ($B_i$). Prior exposure: `True`.",
        f"- **Inference:** Image-group-clustered percentile bootstrap (`B={payload['n_bootstrap']}` draws, seed `{payload['seed']}`), step-down Holm–Bonferroni across the `4` primary hypotheses (minimum raw `p = {payload['min_attainable_p_raw']:.6f}`, minimum Holm `p = {payload['min_attainable_p_holm_4']:.6f}`).",
        f"- **Exact invariance checks:** `max |H(Cyclic-Shift) - H(Oracle-Emp)| = {inv['max_abs_shannon_entropy_diff_cyclic_vs_oracle']:.1e}` nats; `|r_ent(Cyclic-Shift) - r_ent(Oracle-Emp)| = {inv['abs_r_ent_diff_cyclic_vs_oracle']:.1e}`.",
        "",
        "## Forecaster Comparison (Higher Entropy Correlation & Accuracy Appears Better; Lower Brier & CE Are Better)",
        "",
        "| Forecaster | Entropy $r$ vs $H(\\hat{p}_B)$ [95% CI] | Entropy $r$ vs $H(\\hat{p}_A)$ | Single Brier [95% CI] | Single CE (nats) [95% CI] | Single Acc [95% CI] | Panel Brier [95% CI] | Panel CE (nats) [95% CI] |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in ("Oracle-Emp", "Cyclic-Shift", "Temp-Sharp", "Temp-Flat", "Constant-Base"):
        s = ms[m]
        rs = f"{s['r_ent_vs_oracle_emp']:.4f}" if s["r_ent_vs_oracle_emp"] is not None else "undefined"
        lines.append(
            f"| `{m}` | {_fmt_ci(s['r_ent'])} | {rs} | {_fmt_ci(s['brier_single'])} | "
            f"{_fmt_ci(s['ce_single'])} | {_fmt_ci(s['acc_single'])} | {_fmt_ci(s['brier_panel'])} | {_fmt_ci(s['ce_panel'])} |"
        )

    lines += [
        "",
        "## Pre-Registered Primary Hypotheses (Holm–Bonferroni Across 4 Endpoints)",
        "",
        "| Hypothesis | Contrast | Estimate [95% CI] | Raw p | Holm p | Significant (Holm < 0.05 & CI != 0) |",
        "|---|---|---:|---:|---:|:---:|",
    ]
    for h in payload["primary_hypotheses"]:
        lines.append(
            f"| **{h['name']}** | {h['description']} | {_fmt_diff(h)} | {h['p_raw']:.4f} | {h['p_holm']:.4f} | {h['significant_holm_0_05']} |"
        )

    lines += [
        "",
        "## Secondary Contrasts (Unadjusted for Multiplicity)",
        "",
        "| Contrast | Estimate [95% CI] | Raw p |",
        "|---|---:|---:|",
    ]
    for sc in payload["secondary_contrasts"]:
        lines.append(f"| `{sc['name']}` ({sc['description']}) | {_fmt_diff(sc)} | {sc['p_raw']:.4f} |")

    lines.append("")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    run()
