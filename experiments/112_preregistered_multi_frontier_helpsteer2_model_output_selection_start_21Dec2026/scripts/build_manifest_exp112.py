#!/usr/bin/env python3
"""Build the frozen Exp 112 HelpSteer2 sample manifest (T=240 prompt clusters, N=480 responses).

Draws T=240 distinct prompt clusters deterministically (seed=20261221) from Exp 98's
frozen `helpsteer2` `analysis` split (416 prompts / 832 responses). Stores ONLY task IDs,
group IDs, vote counts (0..4), and text SHA-256 hashes (no raw text committed to git).
"""
from __future__ import annotations

import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
EXP112_DIR = Path(__file__).resolve().parents[1]
EXP98_MANIFEST = (
    REPO_ROOT
    / "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/manifest/task_manifest.jsonl.gz"
)
SEED = 20261221
N_CLUSTERS = 240


def main() -> int:
    by_group: dict[str, list[dict]] = defaultdict(list)
    with gzip.open(EXP98_MANIFEST, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row.get("set") == "helpsteer2" and row.get("split") == "analysis":
                by_group[str(row["group_id"])].append(row)

    all_groups = sorted(by_group.keys())
    assert len(all_groups) == 416, f"Expected 416 analysis HelpSteer2 prompts, got {len(all_groups)}"

    rng = np.random.default_rng(SEED)
    chosen_idx = sorted(rng.choice(len(all_groups), size=N_CLUSTERS, replace=False).tolist())
    chosen_groups = [all_groups[i] for i in chosen_idx]

    tasks = []
    total_votes = 0
    for gid in chosen_groups:
        rows = sorted(by_group[gid], key=lambda r: str(r["task_id"]))
        for r in rows:
            counts = [int(x) for x in r["counts"]]
            assert len(counts) == 5 and sum(counts) >= 2
            total_votes += sum(counts)
            tasks.append(
                {
                    "task_id": str(r["task_id"]),
                    "group_id": gid,
                    "counts": counts,
                    "text_sha256": str(r.get("text_sha256", "")),
                }
            )

    # Verify n=100 feasibility across 10,000 50/50 prompt-disjoint splits
    g_sizes = np.array([len(by_group[g]) for g in chosen_groups], dtype=int)
    rng_feas = np.random.default_rng(SEED + 1)
    min_half = int(g_sizes.sum())
    for _ in range(10000):
        perm = rng_feas.permutation(N_CLUSTERS)
        h1 = int(g_sizes[perm[: N_CLUSTERS // 2]].sum())
        h2 = int(g_sizes[perm[N_CLUSTERS // 2 :]].sum())
        min_half = min(min_half, h1, h2)
    assert min_half >= 100, f"n=100 infeasible: min_half={min_half}"

    manifest = {
        "experiment": "112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026",
        "source_manifest": "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/manifest/task_manifest.jsonl.gz",
        "dataset": "nvidia/HelpSteer2",
        "dataset_revision": "990b2711a36180dd19d9c94b8627844866f8982a",
        "split_source": "exp98_analysis_split_only",
        "seed": SEED,
        "n_prompt_clusters": N_CLUSTERS,
        "n_tasks": len(tasks),
        "n_votes": total_votes,
        "k_classes": 5,
        "min_half_items_10k_splits": min_half,
        "tasks": tasks,
    }
    manifest_bytes = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    manifest["manifest_sha256_body"] = hashlib.sha256(manifest_bytes).hexdigest()

    out_dir = EXP112_DIR / "manifest"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "exp112_sample_manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {out_path}: clusters={N_CLUSTERS}, tasks={len(tasks)}, votes={total_votes}, "
        f"min_half={min_half}, sha256={hashlib.sha256(out_path.read_bytes()).hexdigest()[:16]}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
