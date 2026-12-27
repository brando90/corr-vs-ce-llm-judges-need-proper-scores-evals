#!/usr/bin/env python3
"""Prepare frozen, untruncated, prompt-balanced HANNA sample for Exp 144.

Writes:
  - data/frozen_items_manifest.json (zero human ratings; hashes of prompts & stories)
  - data/human_ratings.json (individual 3-rater scores; NEVER read by elicit_hanna.py)
  - /tmp/exp144_texts_only.jsonl (texts only; verified by SHA-256 before elicitation)
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
from pathlib import Path
import random

EXP_DIR = Path(__file__).resolve().parents[1]
CSV_PATH = EXP_DIR / "data/hanna_stories_annotations.csv"
MANIFEST_PATH = EXP_DIR / "data/frozen_items_manifest.json"
RATINGS_PATH = EXP_DIR / "data/human_ratings.json"
TEXTS_PATH = Path("/tmp/exp144_texts_only.jsonl")
SEED = 20261227


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    by_story: dict[tuple[str, str, str, str], list[dict]] = collections.defaultdict(list)
    for r in rows:
        key = (r["Story ID"], r["Prompt"], r["Model"], r["Story"])
        by_story[key].append(r)

    assert len(by_story) == 1056, f"Expected 1056 stories, got {len(by_story)}"
    for k, v in by_story.items():
        assert len(v) == 3, f"Expected 3 raters for {k[0]}, got {len(v)}"

    by_prompt: dict[str, list[tuple[str, str, str, str]]] = collections.defaultdict(list)
    for k in sorted(by_story.keys(), key=lambda x: (int(x[0]), x[2])):
        by_prompt[k[1]].append(k)

    prompts_sorted = sorted(by_prompt.keys())
    assert len(prompts_sorted) == 96, f"Expected 96 prompts, got {len(prompts_sorted)}"

    rng = random.Random(SEED)
    # Deterministic balanced sampling: 3 distinct models per prompt, balancing global model counts
    model_counts: collections.Counter[str] = collections.Counter()
    selected: list[tuple[int, tuple[str, str, str, str]]] = []
    for p_idx, prompt_text in enumerate(prompts_sorted):
        cands = list(by_prompt[prompt_text])
        rng.shuffle(cands)
        # Prefer least-used models globally, breaking ties randomly (already shuffled)
        cands.sort(key=lambda x: model_counts[x[2]])
        chosen = cands[:3]
        for c in chosen:
            model_counts[c[2]] += 1
            selected.append((p_idx, c))

    assert len(selected) == 288, f"Expected 288 stories, got {len(selected)}"
    manifest_items = []
    ratings_items = []
    text_lines = []

    for idx, (p_idx, key) in enumerate(selected):
        story_id_raw, prompt_text, model_name, story_text = key
        item_id = f"hanna_{idx:03d}_sid{story_id_raw}"
        prompt_id = f"prompt_{p_idx:02d}"
        ann = by_story[key]
        rel_votes = [int(r["Relevance"]) - 1 for r in ann]  # 0..4
        coh_votes = [int(r["Coherence"]) - 1 for r in ann]  # 0..4
        assert all(0 <= v <= 4 for v in rel_votes + coh_votes)

        manifest_items.append({
            "item_id": item_id,
            "story_id": int(story_id_raw),
            "prompt_id": prompt_id,
            "system_model": model_name,
            "prompt_len": len(prompt_text),
            "story_len": len(story_text),
            "prompt_sha256": sha256_str(prompt_text),
            "story_sha256": sha256_str(story_text),
        })
        ratings_items.append({
            "item_id": item_id,
            "story_id": int(story_id_raw),
            "prompt_id": prompt_id,
            "system_model": model_name,
            "relevance_votes_0to4": rel_votes,
            "coherence_votes_0to4": coh_votes,
        })
        text_lines.append(json.dumps({
            "item_id": item_id,
            "prompt_id": prompt_id,
            "prompt": prompt_text,
            "story": story_text,
        }, ensure_ascii=False))

    manifest = {
        "experiment": "Exp 144",
        "dataset": "HANNA (dig-team/hanna-benchmark-asg, MIT License)",
        "source_csv_sha256": sha256_file(CSV_PATH),
        "seed": SEED,
        "n_items": len(manifest_items),
        "n_prompt_clusters": 96,
        "stories_per_prompt": 3,
        "K": 5,
        "primary_criterion": "Relevance",
        "system_counts": dict(sorted(model_counts.items())),
        "max_prompt_plus_story_chars": max(x["prompt_len"] + x["story_len"] for x in manifest_items),
        "items": manifest_items,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    RATINGS_PATH.write_text(json.dumps({"n_items": len(ratings_items), "K": 5, "items": ratings_items}, indent=2) + "\n", encoding="utf-8")
    TEXTS_PATH.write_text("\n".join(text_lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "n_items": len(manifest_items),
        "n_prompts": 96,
        "system_counts": dict(sorted(model_counts.items())),
        "max_chars": manifest["max_prompt_plus_story_chars"],
        "manifest_sha256": sha256_file(MANIFEST_PATH),
    }, indent=2))


if __name__ == "__main__":
    main()
