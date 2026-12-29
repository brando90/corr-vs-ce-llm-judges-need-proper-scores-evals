#!/usr/bin/env python3
"""Prepare the frozen 200-item unseen ACL 2025 Cultural Familiarity sample for Exp 147B (zero judge calls).

Source: google-research-datasets/cultural_familiarity_annotations (Lertvittayakumjorn et al., ACL 2025,
arXiv:2502.13497), Apache License 2.0, pinned GitHub commit 6cd74ed016aa81f2f7646f8619307ddf55d5401e.

Deterministic balanced design (zero inspection of rating values or judge outputs):
  - Parse Consolidated sheet (90 country-native evaluators across 10 countries, 100 unique (country, prompt) pairs)
    and Model Key sheet (mapping each generation to Vanilla, KB_RAG, or Search_Grounded strategy).
  - Deduplicate normalized (country, prompt, generation) items and retain items with >= 3 valid 0..4 ratings.
  - Within each of the 100 unique (country, prompt) clusters, select the top 2 unique generations by rater count
    (tie-broken deterministically by SHA-256 of normalized generation text), yielding exactly 200 unique items
    (2 items/prompt x 100 prompts; 20 items/country x 10 countries; 0.0% truncation).

Outputs:
  - /tmp/exp147_texts_only.jsonl      (external texts only, zero human ratings, never committed)
  - data/frozen_items_manifest.json   (item IDs, country, prompt_cluster_id, strategy, text SHA-256 & lengths, vote counts; zero raw text)
  - data/human_ratings.json           (per-item 0..4 vote histograms, individual votes, anonymized rater hashes; zero text)
"""
from __future__ import annotations

import collections
import hashlib
import json
from pathlib import Path
import re
import urllib.request
import numpy as np
import pandas as pd

EXP_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = Path("/tmp/cf_audit")
TEXTS_OUT = Path("/tmp/exp147_texts_only.jsonl")
DATA_DIR = EXP_DIR / "data"
PINNED_COMMIT = "6cd74ed016aa81f2f7646f8619307ddf55d5401e"
RAW_XLSX_URL = f"https://raw.githubusercontent.com/google-research-datasets/cultural_familiarity_annotations/{PINNED_COMMIT}/annotated_data.xlsx"
ITEMS_PER_PROMPT = 2


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).strip())


def canonical_country(c: str) -> str:
    c_clean = norm_ws(c)
    if c_clean == "USA":
        return "United States"
    return c_clean


def canonical_strategy(key_label: str) -> tuple[str, str]:
    kl = norm_ws(key_label)
    low = kl.lower()
    if "vanilla" in low:
        return "Vanilla", kl
    if "rag" in low or "kb" in low:
        return "KB_RAG", kl
    if "search" in low:
        return "Search_Grounded", kl
    return "Unknown", kl


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    xlsx_path = RAW_DIR / "annotated_data.xlsx"
    if not xlsx_path.exists():
        urllib.request.urlretrieve(RAW_XLSX_URL, str(xlsx_path))

    xl = pd.ExcelFile(xlsx_path)
    df = xl.parse("Consolidated")
    mk = xl.parse("Model Key")

    # Build strategy lookup from Model Key sheet: (country, norm_prompt, norm_gen) -> (strategy_group, strategy_variant)
    strategy_map: dict[tuple[str, str, str], tuple[str, str]] = {}
    for r_idx in range(2, len(mk)):
        row = mk.iloc[r_idx]
        if pd.isna(row.iloc[0]):
            continue
        country = canonical_country(str(row.iloc[0]))
        # Columns repeat in blocks of 8 starting at col 1: Prompt, Order, Gen.1, Key.1, Gen.2, Key.2, Gen.3, Key.3
        col = 1
        while col + 7 < mk.shape[1]:
            p_val = row.iloc[col]
            if pd.notna(p_val):
                p_txt = norm_ws(str(p_val))
                for offset in (2, 4, 6):
                    g_val = row.iloc[col + offset]
                    k_val = row.iloc[col + offset + 1]
                    if pd.notna(g_val) and pd.notna(k_val):
                        g_txt = norm_ws(str(g_val))
                        strategy_map[(country, p_txt, g_txt)] = canonical_strategy(str(k_val))
            col += 8

    # Parse Consolidated individual ratings
    # Group by (country, norm_prompt, norm_gen) preserving canonical raw prompt & generation from first occurrence
    raw_texts: dict[tuple[str, str, str], tuple[str, str]] = {}
    votes_by_item: dict[tuple[str, str, str], list[tuple[int, str]]] = collections.defaultdict(list)

    for r_idx, row in df.iterrows():
        country = canonical_country(str(row["Country"]))
        ann_num = int(row["Annotator #"]) if pd.notna(row["Annotator #"]) else r_idx
        rater_raw = f"{country}::ann_{ann_num}"
        rater_hash = "r_" + sha256_str("exp147_cf::" + rater_raw)[:12]
        for p_i in range(1, 11):
            p_orig = str(row[f"Prompt{p_i}"]).strip()
            p_norm = norm_ws(p_orig)
            for g_j in range(1, 4):
                g_orig = str(row[f"Generation {p_i}.{g_j}"]).strip()
                g_norm = norm_ws(g_orig)
                sc = row[f"Score {p_i}.{g_j}"]
                if pd.notna(sc) and g_norm and g_norm.lower() != "nan":
                    val = int(round(float(sc)))
                    if 0 <= val <= 4:
                        key = (country, p_norm, g_norm)
                        if key not in raw_texts:
                            raw_texts[key] = (p_orig, g_orig)
                        votes_by_item[key].append((val, rater_hash))

    # Group eligible (>= 3 raters) items by (country, p_norm)
    by_prompt: dict[tuple[str, str], list[tuple[int, str, str, list[tuple[int, str]]]]] = collections.defaultdict(list)
    for (country, p_norm, g_norm), vr in votes_by_item.items():
        if len(vr) >= 3:
            g_sha = sha256_str(g_norm)
            # Sort votes deterministically by rater_hash
            vr_sorted = sorted(vr, key=lambda x: x[1])
            # Deduplicate if same rater ever appeared twice on exact same item (keep first)
            dedup_vr = []
            seen_r = set()
            for v, rh in vr_sorted:
                if rh not in seen_r:
                    seen_r.add(rh)
                    dedup_vr.append((v, rh))
            if len(dedup_vr) >= 3:
                by_prompt[(country, p_norm)].append((-len(dedup_vr), g_sha, g_norm, dedup_vr))

    assert len(by_prompt) == 100, f"Expected 100 unique (country, prompt) clusters, got {len(by_prompt)}"

    manifest_items = []
    ratings_items = []
    text_lines = []
    max_chars = 0
    total_votes = 0
    distinct_raters = set()
    strat_counts: dict[str, int] = collections.Counter()

    # Sort prompt clusters deterministically by (country, sha256(p_norm))
    sorted_prompts = sorted(by_prompt.keys(), key=lambda cp: (cp[0], sha256_str(cp[1])))
    for p_idx, (country, p_norm) in enumerate(sorted_prompts):
        cluster_id = f"cf_p{p_idx:03d}"
        cands = sorted(by_prompt[(country, p_norm)])
        assert len(cands) >= ITEMS_PER_PROMPT, f"Prompt {cluster_id} has < {ITEMS_PER_PROMPT} items"
        chosen = cands[:ITEMS_PER_PROMPT]
        for slot_idx, (_, g_sha, g_norm, vr) in enumerate(chosen):
            item_idx = p_idx * ITEMS_PER_PROMPT + slot_idx
            iid = f"cf_{item_idx:03d}"
            p_orig, g_orig = raw_texts[(country, p_norm, g_norm)]
            strat_grp, strat_var = strategy_map.get((country, p_norm, g_norm), ("Unknown", "Unknown"))
            strat_counts[strat_grp] += 1
            combined_payload = f"COUNTRY: {country}\nPROMPT: {p_orig}\nRESPONSE:\n{g_orig}"
            c_sha = sha256_str(combined_payload)
            max_chars = max(max_chars, len(combined_payload))

            votes = [v for v, _ in vr]
            rids = [rh for _, rh in vr]
            distinct_raters.update(rids)
            counts = [votes.count(k) for k in range(5)]
            n_v = len(votes)
            total_votes += n_v
            emp_p = [c / n_v for c in counts]
            emp_mean = sum(k * emp_p[k] for k in range(5))
            emp_var = sum(((k - emp_mean) ** 2) * emp_p[k] for k in range(5))
            has_disagreement = bool((max(votes) - min(votes)) >= 2)

            text_lines.append(json.dumps({
                "item_id": iid,
                "prompt_cluster_id": cluster_id,
                "country": country,
                "strategy_group": strat_grp,
                "strategy_variant": strat_var,
                "prompt": p_orig,
                "generation": g_orig,
                "payload": combined_payload,
            }, ensure_ascii=False))

            manifest_items.append({
                "item_id": iid,
                "prompt_cluster_id": cluster_id,
                "country": country,
                "strategy_group": strat_grp,
                "strategy_variant": strat_var,
                "payload_chars": len(combined_payload),
                "payload_sha256": c_sha,
                "prompt_sha256": sha256_str(p_norm),
                "generation_sha256": g_sha,
                "n_valid_votes": n_v,
            })

            ratings_items.append({
                "item_id": iid,
                "prompt_cluster_id": cluster_id,
                "country": country,
                "strategy_group": strat_grp,
                "strategy_variant": strat_var,
                "n_valid_votes": n_v,
                "counts_0to4": counts,
                "votes_0to4": votes,
                "rater_hashes": rids,
                "emp_var": round(emp_var, 6),
                "spread_ge2": has_disagreement,
            })

    TEXTS_OUT.write_text("\n".join(text_lines) + "\n", encoding="utf-8")

    manifest_obj = {
        "experiment": 147,
        "corpus": "google-research-datasets/cultural_familiarity_annotations",
        "corpus_citation": "Lertvittayakumjorn et al., ACL 2025 (arXiv:2502.13497)",
        "corpus_commit": PINNED_COMMIT,
        "corpus_license": "Apache-2.0",
        "source_xlsx_sha256": sha256_file(xlsx_path),
        "items_per_prompt_cluster": ITEMS_PER_PROMPT,
        "n_prompt_clusters": 100,
        "n_countries": 10,
        "n_items": len(manifest_items),
        "total_valid_votes": total_votes,
        "distinct_raters": len(distinct_raters),
        "strategy_group_counts": dict(strat_counts),
        "max_payload_chars": max_chars,
        "truncation_pct": 0.0,
        "texts_external_sha256": sha256_file(TEXTS_OUT),
        "items": manifest_items,
    }
    (DATA_DIR / "frozen_items_manifest.json").write_text(
        json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8"
    )

    n_spread = sum(1 for it in ratings_items if it["spread_ge2"])
    ratings_obj = {
        "experiment": 147,
        "corpus": "google-research-datasets/cultural_familiarity_annotations",
        "corpus_commit": PINNED_COMMIT,
        "scale_k": 5,
        "n_items": len(ratings_items),
        "n_prompt_clusters": 100,
        "n_countries": 10,
        "total_valid_votes": total_votes,
        "distinct_raters": len(distinct_raters),
        "n_spread_ge2_items": n_spread,
        "spread_ge2_frac": n_spread / len(ratings_items),
        "items": ratings_items,
    }
    (DATA_DIR / "human_ratings.json").write_text(
        json.dumps(ratings_obj, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps({
        "n_items": len(manifest_items),
        "n_prompt_clusters": 100,
        "n_countries": 10,
        "total_valid_votes": total_votes,
        "distinct_raters": len(distinct_raters),
        "min_votes_per_item": int(min(it["n_valid_votes"] for it in manifest_items)),
        "median_votes_per_item": float(np.median([it["n_valid_votes"] for it in manifest_items])),
        "strategy_group_counts": dict(strat_counts),
        "n_spread_ge2_items": n_spread,
        "max_payload_chars": max_chars,
        "texts_sha256": manifest_obj["texts_external_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()
