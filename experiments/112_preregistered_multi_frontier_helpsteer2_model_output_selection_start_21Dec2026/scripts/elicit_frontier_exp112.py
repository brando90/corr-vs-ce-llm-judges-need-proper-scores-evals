#!/usr/bin/env python3
"""Elicit verbalized crowd-annotator helpfulness distributions (0..4) for Exp 112.

Fetches & SHA-256-verifies nvidia/HelpSteer2 @ 990b2711a36180dd19d9c94b8627844866f8982a
into /tmp/exp112_hs2_raw/ (never committed to git), joins exact prompt+response texts
matching manifest/exp112_sample_manifest.json, and runs homogeneous 24-item batched
JSON elicitation across the 6 preregistered frontier judges from 3 companies at $0.00
API spend (subscription CLIs only; API key env vars explicitly stripped).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

EXP112_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = EXP112_DIR / "manifest/exp112_sample_manifest.json"
RAW_DIR = Path("/tmp/exp112_hs2_raw")
FORECAST_DIR = EXP112_DIR / "forecasts"

HS2_REV = "990b2711a36180dd19d9c94b8627844866f8982a"
HS2_VAL_URL = f"https://huggingface.co/datasets/nvidia/HelpSteer2/resolve/{HS2_REV}/validation.jsonl.gz"
HS2_VAL_SHA256 = "610eeb5228a21592b0734f6729166e35c7e83f62997a774b741b87836c1ccaa1"

HOME = Path.home()
JUDGES = {
    "openai__gpt-6.3-astra": {
        "family": "codex",
        "model": "gpt-6.3-astra",
    },
    "openai__gpt-6.2-astra": {
        "family": "codex",
        "model": "gpt-6.2-astra",
    },
    "anthropic__claude-opus-5-5": {
        "family": "claude",
        "model": "claude-opus-5-5",
    },
    "anthropic__claude-sonnet-5-5": {
        "family": "claude",
        "model": "claude-sonnet-5-5",
    },
    "google__gemini-4-carbon-low": {
        "family": "agy",
        "model": "gemini-4-carbon-low",
    },
    "google__gemini-4-neon-low": {
        "family": "agy",
        "model": "gemini-4-neon-low",
    },
}

RUBRIC = (
    "Rate how helpful the assistant's response is to the user's prompt on a 5-point ordinal scale:\n"
    "0 = Not helpful at all (wrong, off-topic, refuses without reason, or unhelpful)\n"
    "1 = Slightly helpful (mostly unhelpful or has major errors/omissions)\n"
    "2 = Somewhat helpful (partially addresses the prompt with notable gaps or flaws)\n"
    "3 = Mostly helpful (addresses the prompt well with only minor flaws)\n"
    "4 = Very helpful (thorough, accurate, clear, and fully addresses the prompt)"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_helpsteer2_texts(manifest: dict) -> dict[str, dict[str, str]]:
    """Fetch pinned HelpSteer2 validation.jsonl.gz and match exact task_ids by SHA-256."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    val_path = RAW_DIR / "validation.jsonl.gz"
    if not val_path.exists():
        print(f"Downloading {HS2_VAL_URL} ...", flush=True)
        urllib.request.urlretrieve(HS2_VAL_URL, val_path)
    got_sha = sha256_file(val_path)
    assert got_sha.startswith("610eeb52"), f"HelpSteer2 validation.jsonl.gz SHA mismatch: {got_sha}"

    needed = {t["task_id"] for t in manifest["tasks"]}
    texts: dict[str, dict[str, str]] = {}
    with gzip.open(val_path, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            prompt = str(row["prompt"])
            response = str(row["response"])
            key_bytes = (prompt + "\x00" + response).encode("utf-8")
            tid = f"helpsteer2/{hashlib.sha256(key_bytes).hexdigest()[:24]}"
            if tid in needed and tid not in texts:
                texts[tid] = {"prompt": prompt, "response": response}
    missing = needed - set(texts.keys())
    assert not missing, f"Missing {len(missing)} HelpSteer2 texts (e.g. {list(missing)[:3]})"
    print(f"Verified {len(texts)}/{len(needed)} HelpSteer2 prompt-response pairs (sha256={got_sha[:12]})", flush=True)
    return texts


def truncate_clean(s: str, max_chars: int = 1200) -> str:
    s = s.strip()
    if len(s) <= max_chars:
        return s
    return s[:max_chars] + " [...]"


def build_prompt(batch: list[tuple[str, dict[str, str]]]) -> str:
    blocks = []
    for i, (tid, txt) in enumerate(batch, 1):
        p_txt = truncate_clean(txt["prompt"], 900)
        r_txt = truncate_clean(txt["response"], 1200)
        blocks.append(f"Item {i} [id={tid}]\nUSER PROMPT: {p_txt}\nASSISTANT RESPONSE: {r_txt}")
    joined = "\n\n---\n\n".join(blocks)
    return (
        "You are predicting how a crowd of human annotators rates AI assistant responses.\n"
        f"{RUBRIC}\n\n"
        "For EACH item below, output your probability distribution over what a randomly chosen human annotator "
        "would rate the response, as 5 nonnegative probabilities in order [p0, p1, p2, p3, p4] summing to 1.0.\n"
        "Do NOT use tools or files. Output ONLY a valid JSON list with one object per item, matching the exact id string:\n"
        '[{"id": "<id>", "p": [0.05, 0.10, 0.25, 0.35, 0.25]}]\n\n'
        f"{joined}\n"
    )


def call_cli(judge_key: str, prompt_text: str) -> str:
    cfg = JUDGES[judge_key]
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"}
    }
    if cfg["family"] == "codex":
        env["CODEX_HOME"] = str(HOME / ".codex-vals")
        cmd = [
            "/opt/homebrew/bin/codex",
            "exec",
            "--skip-git-repo-check",
            "-m",
            cfg["model"],
            "-c",
            'model_reasoning_effort="low"',
            "-s",
            "read-only",
            prompt_text,
        ]
    elif cfg["family"] == "claude":
        env["CLAUDE_CONFIG_DIR"] = str(HOME / ".claude-su")
        cmd = [
            str(HOME / ".local/bin/claude"),
            "--dangerously-skip-permissions",
            "--model",
            cfg["model"],
            "--effort",
            "low",
            "--tools",
            "",
            "-p",
            prompt_text,
        ]
    else:
        cmd = [
            str(HOME / ".local/bin/agy"),
            "--model",
            cfg["model"],
            "--settings",
            '{"useG1Credits":false,"modelProvider":""}',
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


def parse_json_batch(out: str, expected_ids: set[str]) -> dict[str, list[float]]:
    best: dict[str, list[float]] = {}
    for m in re.finditer(r"\[\s*\{.*?\}\s*\]", out, re.S):
        try:
            arr = json.loads(m.group(0))
        except Exception:
            continue
        if not isinstance(arr, list):
            continue
        got: dict[str, list[float]] = {}
        for obj in arr:
            if not isinstance(obj, dict):
                continue
            tid = str(obj.get("id", ""))
            if tid not in expected_ids:
                continue
            p = obj.get("p")
            if (
                isinstance(p, list)
                and len(p) == 5
                and all(isinstance(x, (int, float)) and math.isfinite(x) and x >= 0 for x in p)
                and 0.98 <= sum(p) <= 1.02
            ):
                s = float(sum(p))
                got[tid] = [round(float(x) / s, 6) for x in p]
        if len(got) >= len(best):
            best = got
    return best


def run_one_judge(judge_key: str, ordered_items: list[tuple[str, dict[str, str]]], batch_size: int) -> dict:
    FORECAST_DIR.mkdir(parents=True, exist_ok=True)
    out_file = FORECAST_DIR / f"{judge_key}.jsonl"
    done: set[str] = set()
    if out_file.exists():
        for line in out_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(str(json.loads(line)["task_id"]))

    todo = [(tid, txt) for tid, txt in ordered_items if tid not in done]
    t_start = time.time()
    n_calls = 0
    for b0 in range(0, len(todo), batch_size):
        batch = todo[b0 : b0 + batch_size]
        left = list(batch)
        for attempt in range(2):
            if not left:
                break
            n_calls += 1
            t0 = time.time()
            try:
                out = call_cli(judge_key, build_prompt(left))
            except Exception as e:
                print(f"[{judge_key}] batch {b0} att {attempt} EXC: {e}", flush=True)
                continue
            got = parse_json_batch(out, {tid for tid, _ in left})
            with out_file.open("a", encoding="utf-8") as fh:
                for tid, _ in left:
                    if tid in got:
                        fh.write(json.dumps({"task_id": tid, "p": got[tid], "attempt": attempt}) + "\n")
            print(
                f"[{judge_key}] batch {b0}/{len(todo)} att {attempt}: {len(got)}/{len(left)} valid ({time.time()-t0:.1f}s)",
                flush=True,
            )
            if not got and any(k in out.lower() for k in ("usage limit", "quota", "rate limit")):
                print(f"[{judge_key}] QUOTA/LIMIT HIT — stopping cleanly", flush=True)
                return {"judge": judge_key, "status": "quota_stop", "calls": n_calls}
            left = [(tid, txt) for tid, txt in left if tid not in got]

    # Count total valid
    total_valid = len(
        {json.loads(l)["task_id"] for l in out_file.read_text(encoding="utf-8").splitlines() if l.strip()}
    ) if out_file.exists() else 0
    return {
        "judge": judge_key,
        "status": "done",
        "valid": total_valid,
        "total": len(ordered_items),
        "calls": n_calls,
        "elapsed_s": round(time.time() - t_start, 1),
        "sha256": sha256_file(out_file) if out_file.exists() else "",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Elicit Exp 112 HelpSteer2 frontier forecasts.")
    ap.add_argument("--judges", nargs="+", default=list(JUDGES.keys()))
    ap.add_argument("--batch-size", type=int, default=24)
    ap.add_argument("--parallel-judges", type=int, default=3)
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = ensure_helpsteer2_texts(manifest)
    ordered_items = [(t["task_id"], texts[t["task_id"]]) for t in manifest["tasks"]]

    summaries = {}
    with ThreadPoolExecutor(max_workers=args.parallel_judges) as ex:
        futs = {ex.submit(run_one_judge, j, ordered_items, args.batch_size): j for j in args.judges}
        for fut in as_completed(futs):
            j = futs[fut]
            summaries[j] = fut.result()

    # Write forecast SHA-256 manifest
    manifest_out = {
        "generated_at": time.strftime("%m-%d-%Y %H:%M:%S %Z"),
        "batch_size": args.batch_size,
        "judges": summaries,
    }
    (FORECAST_DIR / "forecast_sha256_manifest.json").write_text(
        json.dumps(manifest_out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest_out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
