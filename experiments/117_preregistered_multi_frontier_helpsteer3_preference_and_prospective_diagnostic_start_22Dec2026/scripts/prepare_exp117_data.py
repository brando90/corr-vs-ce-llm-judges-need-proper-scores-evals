#!/usr/bin/env python3
"""Prepare Exp 117 manifest (nvidia/HelpSteer3 preference/validation.jsonl.gz @ f6d145777bcbde96137596340fab89793acd1031).

Writes:
  - manifest/exp117_sample_manifest.json  (committed: task IDs, group_id, domain, swap, counts [c0..c6] under CC-BY-4.0, text SHA-256s; ZERO raw texts)
  - manifest/sample_audit.json            (committed: filter counts, zero-overlap audit vs HelpSteer2 & Arena 140k, counts_sha256)
  - /tmp/exp117_texts_only.jsonl          (runtime cache: prompt + response_A + response_B ONLY; ZERO counts/scores)
"""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import re
from pathlib import Path

EXP117_DIR = Path(__file__).resolve().parents[1]
REPO = EXP117_DIR.parents[1]
MANIFEST_DIR = EXP117_DIR / "manifest"

HS3_REPO = "nvidia/HelpSteer3"
HS3_REV = "f6d145777bcbde96137596340fab89793acd1031"
N_SAMPLE = 480
BATCH_SIZE = 6
MAX_TOTAL_CHARS = 9000


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def render_context(ctx: object) -> str:
    if isinstance(ctx, str):
        return ctx.strip()
    if isinstance(ctx, list):
        parts = []
        for turn in ctx:
            if isinstance(turn, dict):
                role = str(turn.get("role", "user")).upper()
                content = str(turn.get("content", "")).strip()
                parts.append(f"{role}: {content}")
            else:
                parts.append(str(turn).strip())
        return "\n\n".join(parts)
    return str(ctx).strip()


def load_prior_prompt_hashes() -> set[str]:
    """Collect raw & normalized prompt hashes from HelpSteer2 (Exps 98 & 112) & Arena 140k (Exp 114)."""
    prior: set[str] = set()
    # 1. Committed Exp 112 HelpSteer2 manifest (group_id = sha256(raw prompt))
    p112 = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/manifest/exp112_sample_manifest.json"
    if p112.exists():
        m = json.loads(p112.read_text(encoding="utf-8"))
        for t in m.get("tasks", []):
            if t.get("group_id"):
                prior.add(str(t["group_id"]))
            if t.get("prompt_sha256"):
                prior.add(str(t["prompt_sha256"]))
    # 2. Committed Exp 98 HelpSteer2 manifest (all 519 prompts, group_id = sha256(raw prompt))
    p98 = REPO / "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/manifest/task_manifest.jsonl.gz"
    if p98.exists():
        with gzip.open(p98, "rt", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    r = json.loads(line)
                    if r.get("set") == "helpsteer2" and r.get("group_id"):
                        prior.add(str(r["group_id"]))
    # 3. Committed Exp 114 Arena 140k manifest + optional /tmp normalized text cache
    p114_m = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/exp114_sample_manifest.json"
    if p114_m.exists():
        m = json.loads(p114_m.read_text(encoding="utf-8"))
        for t in m.get("tasks", []):
            if t.get("prompt_sha256"):
                prior.add(str(t["prompt_sha256"]))
    p114 = Path("/tmp/exp114_texts_only.jsonl")
    if p114.exists():
        for line in p114.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                raw_p = str(r.get("prompt", ""))
                prior.add(sha256_str(raw_p))
                prior.add(sha256_str(norm_text(raw_p)))
    return prior


def candidate_context_hashes(ctx: object, ctx_str: str) -> set[str]:
    """Generate raw and normalized SHA-256 candidates (with and without role prefix) for overlap exclusion."""
    cands: set[str] = {sha256_str(ctx_str), sha256_str(norm_text(ctx_str))}
    if isinstance(ctx, list) and ctx:
        first = ctx[0]
        u0 = str(first.get("content", "")) if isinstance(first, dict) else str(first)
        cands.add(sha256_str(u0))
        cands.add(sha256_str(u0.strip()))
        cands.add(sha256_str(norm_text(u0)))
        joined = "\n\n".join(
            (str(t.get("content", "")).strip() if isinstance(t, dict) else str(t).strip())
            for t in ctx
        )
        cands.add(sha256_str(joined))
        cands.add(sha256_str(norm_text(joined)))
    return cands


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="/tmp/helpsteer3_snapshot/preference/validation.jsonl.gz")
    ap.add_argument("--texts-cache", default="/tmp/exp117_texts_only.jsonl")
    ap.add_argument("--write-manifest", action="store_true")
    args = ap.parse_args()

    prior_hashes = load_prior_prompt_hashes()
    stats = collections.Counter()
    seen_groups: set[str] = set()
    eligible: list[dict] = []

    with gzip.open(args.input, "rt", encoding="utf-8") as fh:
        for row_idx, line in enumerate(fh):
            if not line.strip():
                continue
            stats["total_rows"] += 1
            r = json.loads(line)
            if str(r.get("language", "")).lower() != "english":
                stats["dropped_non_english"] += 1
                continue
            ctx_str = render_context(r.get("context", ""))
            resp1 = str(r.get("response1", "")).strip()
            resp2 = str(r.get("response2", "")).strip()
            if not ctx_str or not resp1 or not resp2:
                stats["dropped_empty_text"] += 1
                continue
            if len(ctx_str) + len(resp1) + len(resp2) > MAX_TOTAL_CHARS:
                stats["dropped_length"] += 1
                continue
            indiv = r.get("individual_preference") or []
            scores = []
            for item in indiv:
                if isinstance(item, dict) and isinstance(item.get("score"), int) and not isinstance(item.get("score"), bool):
                    sc = int(item["score"])
                    if -3 <= sc <= 3:
                        scores.append(sc)
            if len(scores) < 3:
                stats["dropped_lt3_raters"] += 1
                continue
            p_hash = sha256_str(norm_text(ctx_str))
            if candidate_context_hashes(r.get("context", ""), ctx_str) & prior_hashes:
                stats["dropped_prior_overlap"] += 1
                continue
            if p_hash in seen_groups:
                stats["dropped_dup_context"] += 1
                continue
            seen_groups.add(p_hash)
            tid = "hs3/" + sha256_str(f"{row_idx}|{p_hash}|{sha256_str(resp1)}|{sha256_str(resp2)}")[:16]
            swap = sha256_str(f"exp117-ab|{tid}")[0] in "89abcdef"
            resp_a, resp_b = (resp2, resp1) if swap else (resp1, resp2)
            # Map oriented score s in [-3..+3] to k = s + 3 in {0..6} (0 = A much better, 3 = Tie, 6 = B much better)
            counts = [0] * 7
            for sc in scores:
                oriented = -sc if swap else sc
                counts[oriented + 3] += 1
            eligible.append({
                "task_id": tid,
                "group_id": p_hash[:16],
                "domain": str(r.get("domain", "unknown")),
                "swap": swap,
                "counts": counts,
                "n_raters": sum(counts),
                "context_sha256": sha256_str(ctx_str),
                "response_a_sha256": sha256_str(resp_a),
                "response_b_sha256": sha256_str(resp_b),
                "total_chars": len(ctx_str) + len(resp_a) + len(resp_b),
                "_ctx": ctx_str,
                "_resp_a": resp_a,
                "_resp_b": resp_b,
            })

    stats["eligible_unique_contexts"] = len(eligible)
    assert len(eligible) >= N_SAMPLE, f"Only {len(eligible)} eligible rows, need {N_SAMPLE}"

    eligible.sort(key=lambda x: (sha256_str(f"exp117-sample|{x['group_id']}"), x["task_id"]))
    chosen = eligible[:N_SAMPLE]
    # Assign 80 deterministic batches of 6 pairs each
    for i, item in enumerate(chosen):
        item["batch_id"] = i // BATCH_SIZE

    texts_path = Path(args.texts_cache)
    texts_path.parent.mkdir(parents=True, exist_ok=True)
    with texts_path.open("w", encoding="utf-8") as fh:
        for item in chosen:
            fh.write(
                json.dumps(
                    {
                        "task_id": item["task_id"],
                        "group_id": item["group_id"],
                        "domain": item["domain"],
                        "batch_id": item["batch_id"],
                        "context": item["_ctx"],
                        "response_a": item["_resp_a"],
                        "response_b": item["_resp_b"],
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )

    manifest_tasks = [
        {k: v for k, v in item.items() if not k.startswith("_")}
        for item in chosen
    ]
    counts_payload = "\n".join(f"{t['task_id']}|{t['counts']}" for t in manifest_tasks) + "\n"
    counts_sha = sha256_str(counts_payload)

    audit = {
        "schema_version": "exp117-sample-audit-v1",
        "source_repo": HS3_REPO,
        "source_revision": HS3_REV,
        "license": "cc-by-4.0",
        "n_sample": N_SAMPLE,
        "batch_size": BATCH_SIZE,
        "n_batches": N_SAMPLE // BATCH_SIZE,
        "max_total_chars": MAX_TOTAL_CHARS,
        "truncated_count": 0,
        "prior_overlap_checked": len(prior_hashes),
        "prior_overlap_dropped": stats["dropped_prior_overlap"],
        "domain_counts": dict(collections.Counter(t["domain"] for t in manifest_tasks)),
        "rater_counts": dict(collections.Counter(t["n_raters"] for t in manifest_tasks)),
        "swap_true_count": sum(1 for t in manifest_tasks if t["swap"]),
        "total_human_votes": sum(t["n_raters"] for t in manifest_tasks),
        "feasibility_expected_val_unique": round(0.316 * N_SAMPLE, 2),
        "counts_sha256": counts_sha,
        "filter_stats": dict(stats),
    }

    if args.write_manifest:
        MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
        (MANIFEST_DIR / "exp117_sample_manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": "exp117-manifest-v1",
                    "source_repo": HS3_REPO,
                    "source_revision": HS3_REV,
                    "license": "cc-by-4.0",
                    "K": 7,
                    "n_tasks": N_SAMPLE,
                    "batch_size": BATCH_SIZE,
                    "counts_sha256": counts_sha,
                    "tasks": manifest_tasks,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        (MANIFEST_DIR / "sample_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote committed manifest ({N_SAMPLE} tasks, {audit['total_human_votes']} votes) and texts cache {texts_path}")
    else:
        print(f"Wrote runtime texts cache {texts_path} (manifest untouched)")
    print(json.dumps(audit, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
