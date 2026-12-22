#!/usr/bin/env python3
"""Exp 112b (Exploratory Post Hoc Sensitivity): Complete anthropic__claude-opus-5-5's
48 missing items to evaluate the full 6-judge Frontier-6 pool on HelpSteer2.

Leaves frozen Exp 112 primary files (forecasts/*.jsonl, results/exp112_results.json,
results/exp112_summary.csv, PROTOCOL.md) 100% untouched. Writes all Exp 112b outputs
into exp112b_frontier6_sensitivity/.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

EXP112_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = EXP112_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import elicit_frontier_exp112 as elicit
import run_exp112 as scorer

OUT_DIR = EXP112_DIR / "exp112b_frontier6_sensitivity"
COMPLETE_OPUS = OUT_DIR / "anthropic__claude-opus-5-5_complete.jsonl"
HOME = Path.home()

CLAUDE_PROFILES = [
    ("stanford-claude", HOME / ".claude-su"),
    ("vals-claude", HOME / ".claude-vals"),
    ("personal-claude", HOME / ".claude"),
]


def call_claude_profile(profile_dir: Path, prompt_text: str) -> str:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"}
    }
    env["CLAUDE_CONFIG_DIR"] = str(profile_dir)
    cmd = [
        str(HOME / ".local/bin/claude"),
        "--dangerously-skip-permissions",
        "--model",
        "claude-opus-5-5",
        "--effort",
        "low",
        "--tools",
        "",
        "-p",
        prompt_text,
    ]
    r = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=300,
        stdin=subprocess.DEVNULL,
        cwd="/tmp",
        env=env,
    )
    return (r.stdout or "") + "\n" + (r.stderr or "")


def elicit_missing_opus(manifest: dict, batch_size: int = 12) -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frozen_opus = EXP112_DIR / "forecasts/anthropic__claude-opus-5-5.jsonl"
    if not COMPLETE_OPUS.exists():
        shutil.copy2(frozen_opus, COMPLETE_OPUS)

    done: set[str] = set()
    for line in COMPLETE_OPUS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            done.add(str(json.loads(line)["task_id"]))

    needed_ids = [t["task_id"] for t in manifest["tasks"] if t["task_id"] not in done]
    print(f"Exp 112b: {len(done)}/480 existing Opus 5.5 rows, {len(needed_ids)} missing.", flush=True)
    if not needed_ids:
        return {"status": "already_complete", "n_valid": len(done), "profiles_used": []}

    texts = elicit.ensure_helpsteer2_texts(manifest)
    todo = [(tid, texts[tid]) for tid in needed_ids]
    profiles_used: list[str] = []
    p_idx = 0

    for b0 in range(0, len(todo), batch_size):
        left = todo[b0 : b0 + batch_size]
        # Up to 3 attempts: batch_size -> split in half if partial/empty -> failover profile on limit
        for attempt in range(3):
            if not left:
                break
            sub_chunks = [left] if attempt == 0 else [left[: max(1, len(left) // 2)], left[max(1, len(left) // 2) :]]
            new_left = []
            for chunk in sub_chunks:
                if not chunk:
                    continue
                while p_idx < len(CLAUDE_PROFILES):
                    pname, pdir = CLAUDE_PROFILES[p_idx]
                    if not pdir.exists():
                        p_idx += 1
                        continue
                    t0 = time.time()
                    try:
                        out = call_claude_profile(pdir, elicit.build_prompt(chunk))
                    except Exception as e:
                        print(f"[opus-5-5 {pname}] EXC: {e}", flush=True)
                        p_idx += 1
                        continue
                    got = elicit.parse_json_batch(out, {tid for tid, _ in chunk})
                    print(
                        f"[opus-5-5 {pname}] chunk {len(chunk)} att {attempt}: {len(got)}/{len(chunk)} valid ({time.time()-t0:.1f}s)",
                        flush=True,
                    )
                    if got:
                        if pname not in profiles_used:
                            profiles_used.append(pname)
                        with COMPLETE_OPUS.open("a", encoding="utf-8") as fh:
                            for tid, _ in chunk:
                                if tid in got:
                                    fh.write(json.dumps({"task_id": tid, "p": got[tid], "attempt": attempt, "exp": "112b"}) + "\n")
                        for item in chunk:
                            if item[0] not in got:
                                new_left.append(item)
                        break
                    low = out.lower()
                    if any(k in low for k in ("usage limit", "quota", "rate limit", "hit your limit", "overage")):
                        print(f"[opus-5-5 {pname}] limit hit, failing over...", flush=True)
                        p_idx += 1
                        continue
                    # Empty/unparseable without limit: keep remaining for smaller-chunk retry
                    new_left.extend(chunk)
                    break
                else:
                    raise RuntimeError("All Claude subscription profiles exhausted during Exp 112b elicitation.")
            left = new_left

    final_ids = {
        str(json.loads(line)["task_id"])
        for line in COMPLETE_OPUS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    return {
        "status": "complete" if len(final_ids) == len(manifest["tasks"]) else "partial",
        "n_valid": len(final_ids),
        "n_total": len(manifest["tasks"]),
        "profiles_used": profiles_used,
        "sha256": elicit.sha256_file(COMPLETE_OPUS),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Run exploratory Exp 112b Frontier-6 sensitivity.")
    ap.add_argument("--skip-elicit", action="store_true")
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--splits", type=int, default=50)
    ap.add_argument("--seed", type=int, default=202612112)
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    args = ap.parse_args()

    manifest = json.loads((EXP112_DIR / "manifest/exp112_sample_manifest.json").read_text(encoding="utf-8"))
    elicit_info = {"status": "skipped"} if args.skip_elicit else elicit_missing_opus(manifest)

    # Assemble temporary combined forecast directory with 5 frozen judges + completed Opus 5.5
    combo_dir = OUT_DIR / "_combo_forecasts"
    if combo_dir.exists():
        shutil.rmtree(combo_dir)
    combo_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted((EXP112_DIR / "forecasts").glob("*.jsonl")):
        if src.name == "anthropic__claude-opus-5-5.jsonl":
            shutil.copy2(COMPLETE_OPUS, combo_dir / src.name)
        else:
            shutil.copy2(src, combo_dir / src.name)

    try:
        tasks = manifest["tasks"]
        counts = np.array([t["counts"] for t in tasks], dtype=np.float64)
        group_map = {g: i for i, g in enumerate(sorted({t["group_id"] for t in tasks}))}
        groups = np.array([group_map[t["group_id"]] for t in tasks], dtype=int)

        judge_names, P, usability = scorer.load_forecasts(manifest, combo_dir)
        panel = scorer.compute_judge_panel(judge_names, P, counts)
        lovo = scorer.leave_one_vote_out_human_metrics(counts)
        dom = scorer.dominance_diagnostic(judge_names, P, counts, groups, n_draws=2000, seed=args.seed)

        primary_all = scorer.run_selection_arm(
            P, counts, groups, budgets=(25, 100, 200), n_reps=args.reps, n_splits=args.splits,
            seed=args.seed, val_filter_base=False, workers=args.workers,
        )
        sec_val_above_base = scorer.run_selection_arm(
            P, counts, groups, budgets=(100,), n_reps=args.reps, n_splits=args.splits,
            seed=args.seed + 1000, val_filter_base=True, workers=args.workers,
        )
    finally:
        shutil.rmtree(combo_dir, ignore_errors=True)

    result = {
        "experiment": "112b_exploratory_frontier6_sensitivity",
        "exploratory_post_hoc": True,
        "frozen_exp112_untouched": True,
        "elicitation_completion": elicit_info,
        "n_prompt_clusters": int(manifest["n_prompt_clusters"]),
        "n_tasks": int(manifest["n_tasks"]),
        "n_votes": int(manifest["n_votes"]),
        "n_reps": args.reps,
        "n_splits": args.splits,
        "seed": args.seed,
        "usable_judges": judge_names,
        "usability_gate": usability,
        "human_lovo": lovo,
        "judge_panel": panel,
        "dominance_diagnostic": dom,
        "frontier6_all": primary_all,
        "frontier6_val_filtered_above_base": sec_val_above_base,
        "verdict_n100": primary_all["100"]["verdict"],
    }
    (OUT_DIR / "exp112b_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    csv_path = OUT_DIR / "exp112b_summary.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "arm", "n_budget", "n_used_min",
            "sp_nrps_mean", "sp_nrps_lo", "sp_nrps_hi", "sp_p_holm",
            "pe_nrps_mean", "pe_nrps_lo", "pe_nrps_hi", "pe_p_holm",
            "sp_ce_mean", "pe_ce_mean", "sp_tvd_x100_mean", "pe_tvd_x100_mean",
            "val_filter_fallback_rate", "verdict",
        ])
        for arm_name, arm_dict in [
            ("frontier6_all", primary_all),
            ("frontier6_val_filtered_above_base", sec_val_above_base),
        ]:
            for nb, row in arm_dict.items():
                sp = row["vs_spearman_nrps_sp"]
                pe = row["vs_pearson_nrps_sp"]
                w.writerow([
                    arm_name, nb, row["n_used_min"],
                    f"{sp['mean']:.4f}", f"{sp['ci95_lo']:.4f}", f"{sp['ci95_hi']:.4f}", f"{sp['p_holm']:.4f}",
                    f"{pe['mean']:.4f}", f"{pe['ci95_lo']:.4f}", f"{pe['ci95_hi']:.4f}", f"{pe['p_holm']:.4f}",
                    f"{row['vs_spearman_ce_nats']['mean']:.4f}", f"{row['vs_pearson_ce_nats']['mean']:.4f}",
                    f"{row['vs_spearman_tvd_x100']['mean']:.4f}", f"{row['vs_pearson_tvd_x100']['mean']:.4f}",
                    f"{row['val_filter_fallback_rate']:.4f}", row["verdict"],
                ])

    p100 = primary_all["100"]
    v100 = sec_val_above_base["100"]
    opus = panel.get("anthropic__claude-opus-5-5", {})
    md = (
        "# Exp 112b Exploratory Post Hoc Sensitivity: `Frontier-6` (Completing `anthropic__claude-opus-5-5`)\n\n"
        "**Date:** 12-21-2026  \n"
        "**Status:** Exploratory post hoc sensitivity only (frozen primary Exp 112 `Frontier-5` record is untouched).  \n"
        f"**Usable judges:** `{len(judge_names)}/6` (`anthropic__claude-opus-5-5`: "
        f"`{usability['anthropic__claude-opus-5-5']['n_valid']}/480` = "
        f"`{100.0 * usability['anthropic__claude-opus-5-5']['valid_rate']:.1f}%` valid; `$0.00` cash spend).\n\n"
        "## Headline Sensitivity Results (`n = 100`, `B = 1,000 × 50` cluster-disjoint splits)\n"
        f"- **Opus 5.5 panel score:** `nRPS = {opus.get('nrps', float('nan')):.4f}` "
        f"(`{opus.get('nrps_skill_sp', float('nan')):+.2f}` sp vs human base rate `0.1752`), "
        f"`CE = {opus.get('ce', float('nan')):.3f}`, `TVD = {opus.get('tvd', float('nan')):.3f}`, "
        f"`Spearman = {opus.get('spearman', float('nan')):.3f}`, `Pearson = {opus.get('pearson', float('nan')):.3f}`, "
        f"`bias = {opus.get('mean_bias', float('nan')):+.3f}`.\n"
        f"- **Full `Frontier-6` (`n = 100`):** **`{p100['verdict']}`** — "
        f"**{p100['vs_spearman_nrps_sp']['mean']:+.2f}** `[{p100['vs_spearman_nrps_sp']['ci95_lo']:+.2f}, {p100['vs_spearman_nrps_sp']['ci95_hi']:+.2f}]` sp vs Spearman "
        f"($p_{{\\text{{Holm}}}} = {p100['vs_spearman_nrps_sp']['p_holm']:.4f}$), "
        f"**{p100['vs_pearson_nrps_sp']['mean']:+.2f}** `[{p100['vs_pearson_nrps_sp']['ci95_lo']:+.2f}, {p100['vs_pearson_nrps_sp']['ci95_hi']:+.2f}]` sp vs Pearson "
        f"($p_{{\\text{{Holm}}}} = {p100['vs_pearson_nrps_sp']['p_holm']:.4f}$); "
        f"`CE {p100['vs_spearman_ce_nats']['mean']:+.3f}/{p100['vs_pearson_ce_nats']['mean']:+.3f}` nats; "
        f"`TVD {p100['vs_spearman_tvd_x100']['mean']:+.2f}/{p100['vs_pearson_tvd_x100']['mean']:+.2f} × 100`.\n"
        f"- **Leak-free `val_skill > 0` (`n = 100`, `{100.0*v100['val_filter_fallback_rate']:.2f}%` fallback):** **`{v100['verdict']}`** — "
        f"**{v100['vs_spearman_nrps_sp']['mean']:+.2f}** `[{v100['vs_spearman_nrps_sp']['ci95_lo']:+.2f}, {v100['vs_spearman_nrps_sp']['ci95_hi']:+.2f}]` sp vs Spearman "
        f"($p_{{\\text{{Holm}}}} = {v100['vs_spearman_nrps_sp']['p_holm']:.4f}$), "
        f"**{v100['vs_pearson_nrps_sp']['mean']:+.2f}** `[{v100['vs_pearson_nrps_sp']['ci95_lo']:+.2f}, {v100['vs_pearson_nrps_sp']['ci95_hi']:+.2f}]` sp vs Pearson "
        f"($p_{{\\text{{Holm}}}} = {v100['vs_pearson_nrps_sp']['p_holm']:.4f}$).\n"
        f"- **Dominance diagnostic:** joint-best share = `{100.0 * dom['max_joint_best_share']:.2f}%`.\n"
    )
    (OUT_DIR / "RESULTS_EXP112B_FRONTIER6.md").write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
