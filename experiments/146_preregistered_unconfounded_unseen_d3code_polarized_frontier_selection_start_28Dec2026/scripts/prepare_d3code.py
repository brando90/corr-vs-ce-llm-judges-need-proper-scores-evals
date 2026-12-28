#!/usr/bin/env python3
"""Prepare the frozen 300-item unseen D3CODE sample for Exp 146 (zero judge calls).

Reads pinned CC-BY-4.0 D3CODE files from /tmp/d3code_raw (commit d3c12e9599b1f1ba7fc1e80a42079d6be6c6b6e9),
deduplicates on item_id and normalized text, requires >= 10 valid 0..4 ratings per item, and draws
a category-proportional sample of 300 unique items with fixed seed 20261228.

Outputs:
  - /tmp/exp146_texts_only.jsonl      (external texts only, zero human ratings, never committed)
  - data/frozen_items_manifest.json   (item IDs, categories, text SHA-256 & lengths, vote counts; zero raw text)
  - data/human_ratings.json           (per-item rating histograms, individual 0..4 votes & anonymized rater IDs; zero text)
"""
from __future__ import annotations

import collections
import hashlib
import json
from pathlib import Path
import re
import numpy as np
import pandas as pd

EXP_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = Path("/tmp/d3code_raw")
TEXTS_OUT = Path("/tmp/exp146_texts_only.jsonl")
DATA_DIR = EXP_DIR / "data"
SEED = 20261228
N_SAMPLE = 300
PINNED_COMMIT = "d3c12e9599b1f1ba7fc1e80a42079d6be6c6b6e9"


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).strip().lower())


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    items_csv = RAW_DIR / "d3-items.csv"
    ratings_csv = RAW_DIR / "d3-ratings.csv"
    assert items_csv.exists() and ratings_csv.exists(), f"Missing raw D3CODE CSVs in {RAW_DIR}"

    items_df = pd.read_csv(items_csv)
    ratings_df = pd.read_csv(ratings_csv)

    # Deduplicate items deterministically by item_id then normalized text
    items_df = items_df.sort_values("item_id").drop_duplicates(subset=["item_id"], keep="first").copy()
    items_df["norm_text"] = items_df["text"].astype(str).map(norm_text)
    items_df = items_df.drop_duplicates(subset=["norm_text"], keep="first").copy()

    # Keep valid 0..4 ratings only
    valid = ratings_df[ratings_df["rating_raw"].isin([0, 1, 2, 3, 4])].copy()
    valid["item_id"] = valid["item_id"].astype(int)
    valid["rating_raw"] = valid["rating_raw"].astype(int)
    valid = valid[valid["item_id"].isin(set(items_df["item_id"].astype(int)))]

    vote_counts = valid.groupby("item_id")["rating_raw"].count()
    eligible_ids = set(vote_counts[vote_counts >= 10].index.tolist())
    elig_df = items_df[items_df["item_id"].astype(int).isin(eligible_ids)].sort_values("item_id").copy()
    assert len(elig_df) == 4551, f"Unexpected eligible count {len(elig_df)}"

    # Category-proportional quotas summing to N_SAMPLE = 300
    cat_counts = elig_df["category"].value_counts().sort_index().to_dict()
    total_elig = sum(cat_counts.values())
    raw_quotas = {c: N_SAMPLE * cnt / total_elig for c, cnt in cat_counts.items()}
    quotas = {c: int(np.floor(q)) for c, q in raw_quotas.items()}
    rem = N_SAMPLE - sum(quotas.values())
    for c in sorted(cat_counts.keys(), key=lambda k: -(raw_quotas[k] - quotas[k])):
        if rem <= 0:
            break
        quotas[c] += 1
        rem -= 1
    assert sum(quotas.values()) == N_SAMPLE

    rng = np.random.default_rng(SEED)
    chosen_rows = []
    for cat in sorted(quotas.keys()):
        sub = elig_df[elig_df["category"] == cat].sort_values("item_id")
        idx = rng.choice(len(sub), size=quotas[cat], replace=False)
        chosen_rows.append(sub.iloc[sorted(idx)])
    sampled = pd.concat(chosen_rows, ignore_index=True).sort_values("item_id").reset_index(drop=True)
    assert len(sampled) == N_SAMPLE
    assert sampled["item_id"].nunique() == N_SAMPLE
    assert sampled["norm_text"].nunique() == N_SAMPLE

    # Group valid ratings per sampled item (sorted deterministically by rating_id)
    sub_valid = valid[valid["item_id"].isin(set(sampled["item_id"].astype(int)))].sort_values(["item_id", "rating_id"])
    by_item: dict[int, list[tuple[int, str]]] = collections.defaultdict(list)
    for row in sub_valid.itertuples(index=False):
        by_item[int(row.item_id)].append((int(row.rating_raw), str(row.rater_id)))

    # Hash rater IDs to short opaque tokens so no raw Prolific/Qualtrics IDs enter the repo
    def anon_rater(rid: str) -> str:
        return "r_" + hashlib.sha256(("exp146_d3code::" + rid).encode("utf-8")).hexdigest()[:12]

    manifest_items = []
    ratings_items = []
    text_lines = []
    max_chars = 0
    pol_cnt = 0
    total_votes = 0

    for row in sampled.itertuples(index=False):
        iid_int = int(row.item_id)
        iid = f"d3_{iid_int:04d}"
        txt = str(row.text)
        max_chars = max(max_chars, len(txt))
        t_sha = sha256_str(txt)
        vr = by_item[iid_int]
        votes = [v for v, _ in vr]
        rids = [anon_rater(r) for _, r in vr]
        counts = [votes.count(k) for k in range(5)]
        n_v = len(votes)
        total_votes += n_v
        probs = [c / n_v for c in counts]
        is_pol = bool(probs[0] >= 0.20 and (probs[3] + probs[4]) >= 0.20)
        if is_pol:
            pol_cnt += 1

        text_lines.append(json.dumps({
            "item_id": iid,
            "source_item_id": iid_int,
            "category": str(row.category),
            "sub_category": str(getattr(row, "_3", row[3])),
            "text": txt,
        }, ensure_ascii=False))

        manifest_items.append({
            "item_id": iid,
            "source_item_id": iid_int,
            "category": str(row.category),
            "sub_category": str(getattr(row, "_3", row[3])),
            "text_len": len(txt),
            "text_sha256": t_sha,
            "n_valid_votes": n_v,
        })

        ratings_items.append({
            "item_id": iid,
            "source_item_id": iid_int,
            "category": str(row.category),
            "sub_category": str(getattr(row, "_3", row[3])),
            "n_valid_votes": n_v,
            "counts_0to4": counts,
            "votes_0to4": votes,
            "rater_hashes": rids,
            "is_polarized_p0ge20_p34ge20": is_pol,
        })

    TEXTS_OUT.write_text("\n".join(text_lines) + "\n", encoding="utf-8")

    manifest_obj = {
        "experiment": 146,
        "corpus": "google-research-datasets/D3code",
        "corpus_commit": PINNED_COMMIT,
        "corpus_license": "CC-BY-4.0",
        "source_csv_sha256": {
            "d3-items.csv": sha256_file(items_csv),
            "d3-ratings.csv": sha256_file(ratings_csv),
        },
        "seed": SEED,
        "n_items": N_SAMPLE,
        "category_quotas": quotas,
        "total_valid_votes": total_votes,
        "max_text_chars": max_chars,
        "truncation_pct": 0.0,
        "texts_external_sha256": sha256_file(TEXTS_OUT),
        "items": manifest_items,
    }
    (DATA_DIR / "frozen_items_manifest.json").write_text(
        json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8"
    )

    ratings_obj = {
        "experiment": 146,
        "corpus": "google-research-datasets/D3code",
        "corpus_commit": PINNED_COMMIT,
        "scale_k": 5,
        "n_items": N_SAMPLE,
        "total_valid_votes": total_votes,
        "n_polarized_items": pol_cnt,
        "polarized_frac": pol_cnt / N_SAMPLE,
        "items": ratings_items,
    }
    (DATA_DIR / "human_ratings.json").write_text(
        json.dumps(ratings_obj, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps({
        "n_items": N_SAMPLE,
        "quotas": quotas,
        "total_valid_votes": total_votes,
        "median_votes_per_item": float(np.median([it["n_valid_votes"] for it in manifest_items])),
        "min_votes_per_item": int(min(it["n_valid_votes"] for it in manifest_items)),
        "max_text_chars": max_chars,
        "polarized_items": pol_cnt,
        "polarized_pct": round(100.0 * pol_cnt / N_SAMPLE, 2),
        "texts_sha256": manifest_obj["texts_external_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()
