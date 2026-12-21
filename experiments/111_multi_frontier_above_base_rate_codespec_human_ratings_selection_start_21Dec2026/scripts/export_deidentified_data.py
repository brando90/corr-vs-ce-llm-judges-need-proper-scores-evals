#!/usr/bin/env python3
"""Export de-identified, double-blind-safe item histograms and 11-judge forecasts for Exp 111."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

EXP_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = EXP_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CJ_ROOT = Path("/Users/brandomiranda/cert-judge")
TTJ_ROOT = Path("/Users/brandomiranda/trustworthy-theorem-judges")

PLACEHOLDER_TASKS = {
    "0_unsafeCopy_safe",
    "1_unsafeMultiply_safe",
    "4_unsafeCounter_safe",
    "5_unsafeFormatString_safe",
    "9_pathTraversal_safe",
}

JUDGES_META = [
    {"name": "gpt-6-astra", "tier": "frontier", "company": "OpenAI", "elicitation": "cli_verbal"},
    {"name": "gemini-4-argon-high", "tier": "frontier", "company": "Google", "elicitation": "cli_verbal"},
    {"name": "gemini-4-neon-high", "tier": "frontier", "company": "Google", "elicitation": "cli_verbal"},
    {"name": "claude-opus-5-5-high", "tier": "frontier", "company": "Anthropic", "elicitation": "cli_verbal"},
    {"name": "gpt-5.4-verbal", "tier": "api", "company": "OpenAI", "elicitation": "api_verbal"},
    {"name": "gpt-5.4-native", "tier": "api", "company": "OpenAI", "elicitation": "api_logprob"},
    {"name": "gpt-4.1-verbal", "tier": "api", "company": "OpenAI", "elicitation": "api_verbal"},
    {"name": "gpt-4.1-native", "tier": "api", "company": "OpenAI", "elicitation": "api_logprob"},
    {"name": "gpt-oss-20b-verbal", "tier": "open_weight", "company": "OpenAI-OW", "elicitation": "vllm_verbal"},
    {"name": "qwen3-8b-native", "tier": "open_weight", "company": "Alibaba-OW", "elicitation": "vllm_logprob"},
    {"name": "qwen3-8b-verbal", "tier": "open_weight", "company": "Alibaba-OW", "elicitation": "vllm_verbal"},
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def parse_probs(raw_text: str) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    for line in raw_text.splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        p = (r.get("parsed") or {}).get("probs")
        if (
            isinstance(p, list)
            and len(p) == 6
            and all(isinstance(v, (int, float)) and v >= 0 for v in p)
            and sum(p) > 0
        ):
            s = float(sum(p))
            out[r["id"]] = [float(v) / s for v in p]
    return out


def main() -> int:
    nat_path = CJ_ROOT / "experiments/94_live_human_ratings_salvage_audit_and_ceiling_eval_start_06Dec2026/results/ratings_item_hist_N318_live.csv"
    old_path = TTJ_ROOT / "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/data_11-26-2026/human_ratings_old_11-26-2026.csv"
    e77 = CJ_ROOT / "experiments/77_frontier_vs_api_vs_open_weight_same_prompt_175_files_start_02Dec2026/forecasts"
    e28 = TTJ_ROOT / "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results"

    prov = {
        "codespec_a_ratings_sha256": sha256_bytes(nat_path.read_bytes()),
        "codespec_b_ratings_sha256": sha256_bytes(old_path.read_bytes()),
        "judges_sha256": {},
    }

    items = []
    orig_id_order = []

    # CodeSpec-A (25 tasks, 100 items, 318 ratings)
    nat_rows = list(csv.DictReader(open(nat_path, encoding="utf-8")))
    nat_task_map: dict[str, str] = {}
    for idx, r in enumerate(nat_rows):
        t = r["task"]
        if t not in nat_task_map:
            nat_task_map[t] = f"A_T{len(nat_task_map):02d}"
        counts = [int(r[f"c{k}"]) for k in range(6)]
        orig_id_order.append(r["item_id"])
        items.append({
            "item_idx": f"A_{idx:03d}",
            "pool": "CodeSpec-A",
            "task_idx": nat_task_map[t],
            "non_placeholder": 1,
            "counts": counts,
        })

    # CodeSpec-B (25 tasks total: 20 clean non-placeholder + 5 placeholder, 75 items, 195 ratings)
    old_rows = list(csv.DictReader(open(old_path, encoding="utf-8")))
    old_task_map: dict[str, str] = {}
    for idx, r in enumerate(old_rows):
        t = r["task"]
        if t not in old_task_map:
            old_task_map[t] = f"B_T{len(old_task_map):02d}"
        vals = [int(x) for x in r["ratings_sorted_0to5_rater_identity_removed"].split()]
        counts = [vals.count(k) for k in range(6)]
        assert sum(counts) == int(r["n_ratings"])
        orig_id_order.append(r["item"])
        items.append({
            "item_idx": f"B_{idx:03d}",
            "pool": "CodeSpec-B",
            "task_idx": old_task_map[t],
            "non_placeholder": 0 if t in PLACEHOLDER_TASKS else 1,
            "counts": counts,
        })

    assert len(items) == 175
    assert sum(sum(it["counts"]) for it in items if it["pool"] == "CodeSpec-A") == 318
    assert sum(sum(it["counts"]) for it in items if it["pool"] == "CodeSpec-B" and it["non_placeholder"] == 1) == 165
    assert sum(sum(it["counts"]) for it in items if it["pool"] == "CodeSpec-B") == 195

    raw_sources: dict[str, bytes] = {
        "gpt-6-astra": (e28 / "h4_codex_astra_11-26-2026.jsonl").read_bytes(),
        "gemini-4-argon-high": (e28 / "h4_agy_argon_11-26-2026.jsonl").read_bytes(),
        "claude-opus-5-5-high": (e28 / "h4_agy_opus_11-26-2026.jsonl").read_bytes(),
        "gemini-4-neon-high": subprocess.check_output(
            [
                "git",
                "-C",
                str(CJ_ROOT),
                "show",
                "origin/main:experiments/98_frontier_judge_test_retest_and_new_gemini_neon_harvest_175_files_agy_start_13Dec2026/forecasts/new_neon_high.jsonl",
            ]
        ),
        "gpt-5.4-verbal": (e77 / "api_verbal_gpt-5_4.jsonl").read_bytes(),
        "gpt-5.4-native": (e77 / "api_native_gpt-5_4.jsonl").read_bytes(),
        "gpt-4.1-verbal": (e77 / "api_verbal_gpt-4_1.jsonl").read_bytes(),
        "gpt-4.1-native": (e77 / "api_native_gpt-4_1.jsonl").read_bytes(),
        "gpt-oss-20b-verbal": (e77 / "vllm_verbal_gpt_oss_20b.jsonl").read_bytes(),
        "qwen3-8b-native": (e77 / "vllm_native_qwen3_8b.jsonl").read_bytes(),
        "qwen3-8b-verbal": (e77 / "vllm_verbal_qwen3_8b.jsonl").read_bytes(),
    }

    parsed_by_judge = {}
    for meta in JUDGES_META:
        name = meta["name"]
        b = raw_sources[name]
        prov["judges_sha256"][name] = sha256_bytes(b)
        parsed_by_judge[name] = parse_probs(b.decode("utf-8"))

    # Write de-identified items CSV
    csv_path = DATA_DIR / "codespec_items.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item_idx", "pool", "task_idx", "non_placeholder", "c0", "c1", "c2", "c3", "c4", "c5"])
        for it in items:
            w.writerow([it["item_idx"], it["pool"], it["task_idx"], it["non_placeholder"], *it["counts"]])

    # Write de-identified forecast tensor JSON
    probs = []
    valid_mask = []
    for oid in orig_id_order:
        row_p = []
        row_v = []
        for meta in JUDGES_META:
            d = parsed_by_judge[meta["name"]]
            if oid in d:
                row_p.append(d[oid])
                row_v.append(True)
            else:
                row_p.append([1.0 / 6.0] * 6)
                row_v.append(False)
        probs.append(row_p)
        valid_mask.append(row_v)

    fc_out = {
        "judges": JUDGES_META,
        "item_idx": [it["item_idx"] for it in items],
        "probs": probs,
        "valid_mask": valid_mask,
    }
    (DATA_DIR / "forecasts_11judges.json").write_text(json.dumps(fc_out, indent=2) + "\n", encoding="utf-8")
    (DATA_DIR / "provenance_sha256.json").write_text(json.dumps(prov, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Exported {len(items)} de-identified items and {len(JUDGES_META)} judges to {DATA_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
