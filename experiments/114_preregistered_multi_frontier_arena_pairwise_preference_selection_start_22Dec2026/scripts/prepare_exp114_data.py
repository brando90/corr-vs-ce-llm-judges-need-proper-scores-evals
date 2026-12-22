#!/usr/bin/env python3
"""Build Exp 114 committed manifest (IDs + text SHA-256s only, zero texts/labels in Git)
and two isolated runtime caches from pinned Arena 140k snapshot & Exp 99 manifest:
  - /tmp/exp114_texts_only.jsonl      (prompt + replies only; read by elicitation script)
  - /tmp/exp114_labels_private.jsonl  (task_id + y + raw_winner only; read by analysis script, verified via labels_sha256)
"""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
EXP99_DIR = REPO / "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026"
EXP114_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(EXP99_DIR / "scripts"))
import build_manifest99 as BM99  # noqa: E402
import exp99_lib as L99  # noqa: E402

SAMPLE_TAG = "exp114-sample"
N_SAMPLE = 540
BATCH_SIZE = 18
MAX_PROMPT_CHARS = 3500
MAX_REPLY_CHARS = 4500


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def canonical_labels_digest(rows: list[dict]) -> str:
    payload = "\n".join(f"{r['task_id']}|{int(r['y'])}|{r['raw_winner']}" for r in rows) + "\n"
    return sha256_str(payload)


def load_exp99_analysis_tasks() -> dict[str, dict]:
    p = EXP99_DIR / "manifest/task_manifest.jsonl.gz"
    out: dict[str, dict] = {}
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("split") == "analysis":
                out[str(r["release_row_id"])] = r
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshot", default="/tmp/arena140k_snapshot")
    ap.add_argument("--texts-cache", default="/tmp/exp114_texts_only.jsonl")
    ap.add_argument("--labels-cache", default="/tmp/exp114_labels_private.jsonl")
    ap.add_argument("--write-manifest", action="store_true", help="Write committed manifest + sample_audit (pre-freeze only)")
    args = ap.parse_args()

    exp99_ana = load_exp99_analysis_tasks()
    assert len(exp99_ana) == 4800, f"Expected 4800 Exp 99 analysis rows, got {len(exp99_ana)}"

    matched: list[dict] = []
    len_dropped = 0
    for row, _ in BM99.qualifying_rows(args.snapshot):
        if row is None:
            break
        rid = str(row["id"])
        m99 = exp99_ana.get(rid)
        if m99 is None:
            continue
        tid = L99.arena_task_id(row["id"])
        assert tid == m99["task_id"], f"task_id mismatch: {tid} vs {m99['task_id']}"
        g = L99.group_id_of(row["prompt"])
        assert g == m99["group_id"], f"group_id mismatch for {tid}"
        left, right = L99.arena_left_right(tid, row["model_a"], row["model_b"])
        reply = {row["model_a"]: row["reply_a"], row["model_b"]: row["reply_b"]}
        conv_left = [["user", row["prompt"]], ["assistant", reply[left]]]
        conv_right = [["user", row["prompt"]], ["assistant", reply[right]]]
        h_left = sha256_str(json.dumps(conv_left, ensure_ascii=False))
        h_right = sha256_str(json.dumps(conv_right, ensure_ascii=False))
        assert h_left == m99["left_output_conv_sha256"], f"left SHA mismatch for {tid}"
        assert h_right == m99["right_output_conv_sha256"], f"right SHA mismatch for {tid}"

        if (
            len(row["prompt"]) > MAX_PROMPT_CHARS
            or len(reply[left]) > MAX_REPLY_CHARS
            or len(reply[right]) > MAX_REPLY_CHARS
        ):
            len_dropped += 1
            continue

        y = L99.arena_remap_vote(row["winner"], row["model_a"], row["model_b"], left, right)
        matched.append(
            {
                "task_id": tid,
                "group_id": g,
                "set": m99["set"],
                "left_output_conv_sha256": h_left,
                "right_output_conv_sha256": h_right,
                "prompt": row["prompt"],
                "reply_left": reply[left],
                "reply_right": reply[right],
                "y": int(y),
                "raw_winner": str(row["winner"]),
            }
        )

    assert len(matched) + len_dropped == 4800, f"Matched {len(matched)} + dropped {len_dropped} != 4800"
    matched.sort(key=lambda r: (sha256_str(f"{SAMPLE_TAG}|{r['group_id']}"), r["group_id"]))
    sampled = matched[:N_SAMPLE]
    assert len(sampled) == N_SAMPLE
    assert len({r["group_id"] for r in sampled}) == N_SAMPLE, "Duplicate group_id in sample"

    for idx, r in enumerate(sampled):
        r["batch_id"] = idx // BATCH_SIZE

    texts_path = Path(args.texts_cache)
    texts_path.parent.mkdir(parents=True, exist_ok=True)
    with texts_path.open("w", encoding="utf-8") as fh:
        for r in sampled:
            fh.write(
                json.dumps(
                    {
                        "task_id": r["task_id"],
                        "prompt": r["prompt"],
                        "reply_left": r["reply_left"],
                        "reply_right": r["reply_right"],
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )

    labels_path = Path(args.labels_cache)
    labels_path.parent.mkdir(parents=True, exist_ok=True)
    with labels_path.open("w", encoding="utf-8") as fh:
        for r in sampled:
            fh.write(
                json.dumps(
                    {
                        "task_id": r["task_id"],
                        "y": int(r["y"]),
                        "raw_winner": str(r["raw_winner"]),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )

    labels_digest = canonical_labels_digest(sampled)
    manifest_path = EXP114_DIR / "manifest/exp114_sample_manifest.json"
    if args.write_manifest:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        committed_tasks = [
            {
                "task_id": r["task_id"],
                "group_id": r["group_id"],
                "set": r["set"],
                "batch_id": r["batch_id"],
                "left_output_conv_sha256": r["left_output_conv_sha256"],
                "right_output_conv_sha256": r["right_output_conv_sha256"],
            }
            for r in sampled
        ]
        manifest_obj = {
            "schema_version": "exp114-manifest-v1",
            "release": "lmarena-ai/arena-human-preference-140k",
            "revision": "6322995ab34d7c2693e3f47dd13fa5caa0789a74",
            "source_split": "exp99_analysis_only",
            "sample_tag": SAMPLE_TAG,
            "n_tasks": N_SAMPLE,
            "batch_size": BATCH_SIZE,
            "n_batches": N_SAMPLE // BATCH_SIZE,
            "max_prompt_chars": MAX_PROMPT_CHARS,
            "max_reply_chars": MAX_REPLY_CHARS,
            "tasks": committed_tasks,
        }
        manifest_path.write_text(json.dumps(manifest_obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        qual_counts = collections.Counter(("left", "tie", "right")[r["y"]] for r in matched)
        samp_counts = collections.Counter(("left", "tie", "right")[r["y"]] for r in sampled)
        samp_raw = collections.Counter(r["raw_winner"] for r in sampled)
        samp_sets = collections.Counter(r["set"] for r in sampled)
        audit = {
            "exp99_analysis_total": 4800,
            "dropped_by_char_cap": len_dropped,
            "qualifying_untruncated": len(matched),
            "sampled_n": len(sampled),
            "truncated_in_sample": 0,
            "max_prompt_chars_in_sample": max(len(r["prompt"]) for r in sampled),
            "max_reply_chars_in_sample": max(max(len(r["reply_left"]), len(r["reply_right"])) for r in sampled),
            "qualifying_label_counts": dict(qual_counts),
            "sample_label_counts": dict(samp_counts),
            "sample_raw_winner_counts": dict(samp_raw),
            "sample_set_counts": dict(samp_sets),
            "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
            "labels_sha256": labels_digest,
        }
        (EXP114_DIR / "manifest/sample_audit.json").write_text(
            json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(json.dumps(audit, indent=2, sort_keys=True))
    else:
        committed = json.loads(manifest_path.read_text(encoding="utf-8"))
        audit = json.loads((EXP114_DIR / "manifest/sample_audit.json").read_text(encoding="utf-8"))
        by_tid = {r["task_id"]: r for r in sampled}
        assert len(committed["tasks"]) == len(sampled)
        for t in committed["tasks"]:
            r = by_tid[t["task_id"]]
            assert r["group_id"] == t["group_id"]
            assert r["left_output_conv_sha256"] == t["left_output_conv_sha256"]
            assert r["right_output_conv_sha256"] == t["right_output_conv_sha256"]
        assert labels_digest == audit["labels_sha256"], "labels_sha256 mismatch"
        print(f"Verified texts ({texts_path}) and labels ({labels_path}) against committed manifest & labels_sha256.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
