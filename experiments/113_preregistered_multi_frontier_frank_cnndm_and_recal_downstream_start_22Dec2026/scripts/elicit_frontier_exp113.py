#!/usr/bin/env python3
"""Elicit verbalized binary factuality distributions [p_not_factual, p_factual] for Exp 113A on FRANK CNN/DM.

Routes across round-robin included-plan subscription CLIs at $0.00 cash spend (all API keys stripped):
  - OpenAI (vals-codex, 1 job at a time): openai__gpt-6.3-astra, openai__gpt-6.2-astra
  - Anthropic (personal-claude 100% left, stanford-claude 100% left): anthropic__claude-opus-5-5, anthropic__claude-sonnet-5-5
  - Google (personal-google-agy 89% weekly / 99% 5-hour left, useG1Credits:false): google__gemini-4-carbon-low, google__gemini-4-neon-low

Batches are constructed strictly within each stratum (0, 1, 2) so NO two summaries of the same article
ever appear in the same prompt batch (zero cross-summary anchoring).
"""
from __future__ import annotations

import argparse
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

EXP113_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = EXP113_DIR / "manifest/exp113_sample_manifest.json"
RAW_DIR = Path("/tmp/frank_raw_audit")
FORECAST_DIR = EXP113_DIR / "forecasts"

FRANK_BASE = "https://raw.githubusercontent.com/artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4"
HOME = Path.home()

JUDGES = {
    "openai__gpt-6.3-astra": {
        "family": "codex",
        "account": "vals-codex",
        "codex_home": str(HOME / ".codex-vals"),
        "model": "gpt-6.3-astra",
    },
    "openai__gpt-6.2-astra": {
        "family": "codex",
        "account": "vals-codex",
        "codex_home": str(HOME / ".codex-vals"),
        "model": "gpt-6.2-astra",
    },
    "anthropic__claude-opus-5-5": {
        "family": "claude",
        "account": "personal-claude",
        "claude_dir": None,  # default ~/.claude
        "model": "claude-opus-5-5",
    },
    "anthropic__claude-sonnet-5-5": {
        "family": "claude",
        "account": "stanford-claude",
        "claude_dir": str(HOME / ".claude-su"),
        "model": "claude-sonnet-5-5",
    },
    "google__gemini-4-carbon-low": {
        "family": "agy",
        "account": "personal-google-agy",
        "model": "gemini-4-carbon-low",
    },
    "google__gemini-4-neon-low": {
        "family": "agy",
        "account": "personal-google-agy",
        "model": "gemini-4-neon-low",
    },
}

RUBRIC = (
    "Rate whether a news summary is completely factually consistent with its source article on a binary scale:\n"
    "0 = Not factual (contains at least one factual error: wrong entity, wrong predicate/relation, wrong circumstance, "
    "coreference/discourse link error, grammatical/incomprehensible error, or unsupported/extrinsic claim not in the article)\n"
    "1 = Factual (every sentence in the summary is completely faithful and supported by the source article, with zero errors)"
)


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def ensure_frank_texts(manifest: dict) -> dict[str, dict[str, str]]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for rel, fname in [
        ("data/human_annotations_sentence.json", "human_annotations_sentence.json"),
        ("data/benchmark_data.json", "benchmark_data.json"),
    ]:
        out = RAW_DIR / fname
        if not out.exists() or out.stat().st_size == 0:
            urllib.request.urlretrieve(f"{FRANK_BASE}/{rel}", out)

    ann = json.loads((RAW_DIR / "human_annotations_sentence.json").read_text(encoding="utf-8"))
    bench = json.loads((RAW_DIR / "benchmark_data.json").read_text(encoding="utf-8"))
    art_by_hash = {str(r["hash"]): str(r["article"]) for r in bench if len(str(r.get("hash", ""))) == 40 and r.get("article")}
    by_tid: dict[str, tuple[str, str]] = {}
    for r in ann:
        h = str(r.get("hash", ""))
        if len(h) != 40:
            continue
        sys_name = str(r.get("model_name", ""))
        summ = str(r.get("summary", ""))
        tid = "frk/" + sha256_str(f"{h}|{sys_name}|{summ}")[:16]
        by_tid[tid] = (h, summ)

    texts: dict[str, dict[str, str]] = {}
    for t in manifest["tasks"]:
        tid = t["task_id"]
        h, summ = by_tid[tid]
        assert h == t["article_hash"], f"Article hash mismatch for {tid}"
        art = art_by_hash[h]
        assert sha256_str(art) == t["document_sha256"], f"Article SHA mismatch for {tid}"
        assert sha256_str(summ) == t["summary_sha256"], f"Summary SHA mismatch for {tid}"
        texts[tid] = {"article": art, "summary": summ, "article_hash": h, "stratum": t["stratum"]}
    return texts


def truncate_clean(s: str, max_chars: int) -> str:
    s = s.strip()
    if len(s) <= max_chars:
        return s
    return s[:max_chars] + " [...]"


def make_disjoint_batches(tasks: list[dict], batch_size: int = 18) -> list[list[dict]]:
    """Batch strictly within each stratum with independent per-stratum deterministic shuffles."""
    import random

    batches: list[list[dict]] = []
    for stratum in sorted({int(t["stratum"]) for t in tasks}):
        sub = [t for t in tasks if int(t["stratum"]) == stratum]
        rng = random.Random(20261222 + stratum)
        rng.shuffle(sub)
        for i in range(0, len(sub), batch_size):
            b = sub[i : i + batch_size]
            arts = [x["article_hash"] for x in b]
            assert len(arts) == len(set(arts)), "Same-article batch collision detected"
            batches.append(b)
    return batches


def build_prompt(batch: list[tuple[str, dict[str, str]]]) -> str:
    blocks = []
    for i, (tid, txt) in enumerate(batch, 1):
        a_txt = truncate_clean(txt["article"], 6500)
        s_txt = truncate_clean(txt["summary"], 1000)
        blocks.append(f"Item {i} [id={tid}]\nARTICLE: {a_txt}\nSUMMARY: {s_txt}")
    joined = "\n\n---\n\n".join(blocks)
    return (
        "You are predicting how a crowd of human annotators rates news summary factuality against its source article.\n"
        f"{RUBRIC}\n\n"
        "For EACH item below, output your probability distribution over what a randomly chosen human annotator "
        "would rate the summary, as 2 nonnegative probabilities [p_not_factual, p_factual] summing to 1.0.\n"
        "Do NOT use tools or files. Output ONLY a valid JSON list with one object per item, matching the exact id string:\n"
        '[{"id": "<id>", "p": [0.35, 0.65]}]\n\n'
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
        env["CODEX_HOME"] = cfg["codex_home"]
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
        if cfg["claude_dir"]:
            env["CLAUDE_CONFIG_DIR"] = cfg["claude_dir"]
        else:
            env.pop("CLAUDE_CONFIG_DIR", None)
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
    iso_cwd = Path("/tmp/exp113_isolated_cwd")
    iso_cwd.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=300,
        stdin=subprocess.DEVNULL,
        cwd=str(iso_cwd),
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
                and len(p) == 2
                and all(isinstance(x, (int, float)) and math.isfinite(x) and x >= 0 for x in p)
                and 0.98 <= sum(p) <= 1.02
            ):
                s = float(sum(p))
                got[tid] = [round(float(x) / s, 6) for x in p]
        if len(got) >= len(best):
            best = got
    return best


def run_one_judge(judge_key: str, batches: list[list[dict]], texts: dict[str, dict[str, str]]) -> dict:
    FORECAST_DIR.mkdir(parents=True, exist_ok=True)
    out_file = FORECAST_DIR / f"{judge_key}.jsonl"
    done: set[str] = set()
    if out_file.exists():
        for line in out_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(str(json.loads(line)["task_id"]))

    t_start = time.time()
    n_calls = 0
    for bi, b_tasks in enumerate(batches):
        left = [(t["task_id"], texts[t["task_id"]]) for t in b_tasks if t["task_id"] not in done]
        if not left:
            continue
        for attempt in range(2):
            if not left:
                break
            n_calls += 1
            t0 = time.time()
            try:
                out = call_cli(judge_key, build_prompt(left))
            except Exception as e:
                print(f"[{judge_key}] batch {bi} att {attempt} EXC: {e}", flush=True)
                continue
            got = parse_json_batch(out, {tid for tid, _ in left})
            with out_file.open("a", encoding="utf-8") as fh:
                for tid, _ in left:
                    if tid in got:
                        fh.write(json.dumps({"task_id": tid, "p": got[tid], "attempt": attempt}) + "\n")
                        done.add(tid)
            print(
                f"[{judge_key}] batch {bi}/{len(batches)} att {attempt}: got {len(got)}/{len(left)} ({time.time()-t0:.1f}s) total={len(done)}",
                flush=True,
            )
            left = [(tid, txt) for tid, txt in left if tid not in got]
    return {"judge": judge_key, "valid": len(done), "calls": n_calls, "elapsed_s": round(time.time() - t_start, 1)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--judges", nargs="*", default=list(JUDGES.keys()))
    ap.add_argument("--batch-size", type=int, default=18)
    ap.add_argument("--exploratory-no-freeze", action="store_true")
    args = ap.parse_args()

    if not args.exploratory_no_freeze:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import run_exp113 as R113
        R113.verify_freeze(EXP113_DIR)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = ensure_frank_texts(manifest)
    batches = make_disjoint_batches(manifest["tasks"], batch_size=args.batch_size)

    # Group by provider lane: OpenAI (vals-codex serialized 1 job at a time), Anthropic (2 independent profiles), Google (agy)
    lanes: list[list[str]] = []
    codex_js = [j for j in args.judges if JUDGES[j]["family"] == "codex"]
    if codex_js:
        lanes.append(codex_js)  # strictly serialized on vals-codex
    for j in args.judges:
        if JUDGES[j]["family"] == "claude":
            lanes.append([j])  # personal-claude and stanford-claude are separate accounts
    agy_js = [j for j in args.judges if JUDGES[j]["family"] == "agy"]
    if agy_js:
        lanes.append(agy_js)

    def run_lane(js: list[str]) -> list[dict]:
        return [run_one_judge(j, batches, texts) for j in js]

    summary = []
    with ThreadPoolExecutor(max_workers=len(lanes)) as ex:
        futs = [ex.submit(run_lane, lane) for lane in lanes]
        for f in as_completed(futs):
            summary.extend(f.result())

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
