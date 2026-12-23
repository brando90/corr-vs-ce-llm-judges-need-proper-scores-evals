#!/usr/bin/env python3
"""Elicit verbalized 7-simplex graded pairwise preference distributions for Exp 117 on HelpSteer3-Preference.

Reads ONLY /tmp/exp117_texts_only.jsonl (zero human counts/scores).
Uses 6-pair isolated batches across 3 companies (6 frontier judges), strict 7-simplex validation,
and binds every forecast record to registration_commit, judge, and batch_id.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

EXP117_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = EXP117_DIR / "manifest/exp117_sample_manifest.json"
TEXTS_CACHE = Path("/tmp/exp117_texts_only.jsonl")
FORECAST_DIR = EXP117_DIR / "forecasts"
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
        "claude_dir": None,
        "model": "claude-opus-5-5",
    },
    "anthropic__claude-sonnet-5-5": {
        "family": "claude",
        "account": "personal-claude",
        "claude_dir": None,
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
    "Predict how a randomly chosen vetted human annotator rates Assistant A vs Assistant B on the conversation "
    "over 7 ordered preference grades:\n"
    "0 = Assistant A is much better (-3)\n"
    "1 = Assistant A is better (-2)\n"
    "2 = Assistant A is slightly better (-1)\n"
    "3 = About the same / Tie (0)\n"
    "4 = Assistant B is slightly better (+1)\n"
    "5 = Assistant B is better (+2)\n"
    "6 = Assistant B is much better (+3)"
)


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def validate_simplex_k7(p: object) -> list[float] | None:
    if not isinstance(p, list) or len(p) != 7:
        return None
    vals: list[float] = []
    for x in p:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            return None
        fx = float(x)
        if not math.isfinite(fx) or fx < 0.0:
            return None
        vals.append(fx)
    s = sum(vals)
    if not (0.98 <= s <= 1.02):
        return None
    return [round(v / s, 6) for v in vals]


def load_verified_texts(manifest: dict, cache_path: Path) -> dict[str, dict[str, str]]:
    if not cache_path.exists():
        raise RuntimeError(f"Texts cache missing: {cache_path}")
    raw_by_tid: dict[str, dict] = {}
    for line in cache_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            assert "counts" not in r and "scores" not in r and "overall_preference" not in r, "Forbidden label field!"
            raw_by_tid[str(r["task_id"])] = r

    texts: dict[str, dict[str, str]] = {}
    for t in manifest["tasks"]:
        tid = str(t["task_id"])
        r = raw_by_tid[tid]
        assert sha256_str(r["context"]) == t["context_sha256"], f"context SHA mismatch {tid}"
        assert sha256_str(r["response_a"]) == t["response_a_sha256"], f"resp_a SHA mismatch {tid}"
        assert sha256_str(r["response_b"]) == t["response_b_sha256"], f"resp_b SHA mismatch {tid}"
        texts[tid] = {"context": r["context"], "response_a": r["response_a"], "response_b": r["response_b"]}
    return texts


def make_batches(tasks: list[dict]) -> list[tuple[int, list[dict]]]:
    by_b: dict[int, list[dict]] = {}
    for t in tasks:
        by_b.setdefault(int(t["batch_id"]), []).append(t)
    batches = [(k, by_b[k]) for k in sorted(by_b)]
    for _, b in batches:
        gs = [x["group_id"] for x in b]
        assert len(gs) == len(set(gs)), "Same-context collision in batch"
    return batches


def build_prompt(batch: list[tuple[str, dict[str, str]]]) -> tuple[str, dict[str, str]]:
    blocks = []
    alias_to_tid: dict[str, str] = {}
    for i, (tid, txt) in enumerate(batch, 1):
        alias = f"p{i}"
        alias_to_tid[alias] = tid
        blocks.append(
            f"Pair {i} [id={alias}]\n"
            f"CONVERSATION:\n{txt['context'].strip()}\n\n"
            f"<assistant_A>\n{txt['response_a'].strip()}\n</assistant_A>\n\n"
            f"<assistant_B>\n{txt['response_b'].strip()}\n</assistant_B>"
        )
    joined = "\n\n===\n\n".join(blocks)
    prompt = (
        "You are forecasting human graded pairwise preferences between two assistant responses.\n"
        f"{RUBRIC}\n\n"
        "For EACH pair below, output your probability distribution over what a randomly chosen human annotator "
        "would select, as 7 nonnegative probabilities [p0, p1, p2, p3, p4, p5, p6] summing to 1.0.\n"
        "Do NOT use tools or files. Output ONLY a valid JSON list with one object per pair matching the exact id string:\n"
        '[{"id": "example_id", "p": [0.05, 0.15, 0.25, 0.20, 0.20, 0.10, 0.05]}]\n\n'
        f"{joined}\n"
    )
    return prompt, alias_to_tid


def call_cli(judge_key: str, prompt_text: str, claude_override: str | None = None) -> tuple[str, str]:
    cfg = JUDGES[judge_key]
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "CLAUDE_CONFIG_DIR"}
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
        cdir = claude_override if claude_override is not None else cfg["claude_dir"]
        if cdir:
            env["CLAUDE_CONFIG_DIR"] = cdir
        cmd = [
            str(HOME / ".local/bin/claude"),
            "--dangerously-skip-permissions",
            "--model",
            cfg["model"],
            "--effort",
            "low",
            "--tools",
            "",
            "--setting-sources",
            "",
            "-p",
            prompt_text,
        ]
    else:
        cmd = [
            str(HOME / ".local/bin/agy"),
            "--model",
            cfg["model"],
            "--disable-slash-commands",
            "--sandbox",
            "--settings",
            '{"useG1Credits":false,"modelProvider":""}',
            "-p",
            prompt_text,
        ]
    iso_cwd = Path("/tmp/exp117_isolated_cwd")
    iso_cwd.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=240, stdin=subprocess.DEVNULL, cwd=str(iso_cwd), env=env)
    return (r.stdout or ""), (r.stderr or "")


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
            if tid not in expected_ids or tid in got:
                continue
            p_norm = validate_simplex_k7(obj.get("p"))
            if p_norm is not None:
                got[tid] = p_norm
        if len(got) >= len(best):
            best = got
    return best


def run_one_judge(
    judge_key: str,
    batches: list[tuple[int, list[dict]]],
    texts: dict[str, dict[str, str]],
    out_dir: Path,
    reg_commit: str,
    workers: int = 2,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{judge_key}.jsonl"
    done: set[str] = set()
    if out_file.exists():
        for line in out_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            if (
                obj.get("registration_commit") == reg_commit
                and obj.get("judge") == judge_key
                and validate_simplex_k7(obj.get("p")) is not None
            ):
                done.add(str(obj["task_id"]))
            else:
                raise RuntimeError(f"Unbound or invalid record in {out_file}; refusing to resume")

    lock = threading.Lock()
    t_start = time.time()
    n_calls = [0]
    claude_profiles = [None, str(HOME / ".claude-su"), str(HOME / ".claude-vals")]
    shared_p_idx = [0]

    def process_batch(bid: int, b_tasks: list[dict]) -> None:
        with lock:
            left = [(t["task_id"], texts[t["task_id"]]) for t in b_tasks if t["task_id"] not in done]
        if not left:
            return
        for attempt in range(4):
            if not left:
                break
            t0 = time.time()
            prompt_text, alias_to_tid = build_prompt(left)
            with lock:
                p_idx = shared_p_idx[0]
            try:
                stdout_s, stderr_s = call_cli(
                    judge_key,
                    prompt_text,
                    claude_override=claude_profiles[p_idx] if JUDGES[judge_key]["family"] == "claude" else None,
                )
            except Exception as e:
                print(f"[{judge_key}] b{bid:02d} att {attempt} EXC: {type(e).__name__}", flush=True)
                continue
            raw_got = parse_json_batch(stdout_s, set(alias_to_tid.keys()))
            if not raw_got:
                raw_got = parse_json_batch(stdout_s + "\n" + stderr_s, set(alias_to_tid.keys()))
            out_low = (stdout_s + "\n" + stderr_s).lower()
            if not raw_got and JUDGES[judge_key]["family"] == "claude" and ("hit your limit" in out_low or "rate limit" in out_low):
                with lock:
                    if shared_p_idx[0] == p_idx and shared_p_idx[0] + 1 < len(claude_profiles):
                        shared_p_idx[0] += 1
                    new_idx = shared_p_idx[0]
                print(f"[{judge_key}] b{bid:02d} quota failover -> profile idx {new_idx}", flush=True)
                continue
            got = {alias_to_tid[a]: p for a, p in raw_got.items()}
            with lock:
                n_calls[0] += 1
                with out_file.open("a", encoding="utf-8") as fh:
                    for tid, _ in left:
                        if tid in got and tid not in done:
                            fh.write(
                                json.dumps(
                                    {
                                        "task_id": tid,
                                        "judge": judge_key,
                                        "batch_id": bid,
                                        "registration_commit": reg_commit,
                                        "p": got[tid],
                                        "attempt": attempt,
                                    }
                                )
                                + "\n"
                            )
                            done.add(tid)
                tot = len(done)
            print(f"[{judge_key}] b{bid:02d}/{len(batches)} att {attempt}: {len(got)}/{len(left)} ({time.time()-t0:.1f}s) tot={tot}", flush=True)
            left = [(tid, txt) for tid, txt in left if tid not in got]

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(process_batch, bid, bt) for bid, bt in batches]
        for fut in as_completed(futs):
            fut.result()

    return {"judge": judge_key, "valid": len(done), "calls": n_calls[0], "elapsed_s": round(time.time() - t_start, 1)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--judges", nargs="*", default=list(JUDGES.keys()))
    ap.add_argument("--texts-cache", default=str(TEXTS_CACHE))
    ap.add_argument("--workers-per-judge", type=int, default=2)
    args = ap.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import run_exp117 as R117
    reg = R117.verify_freeze(EXP117_DIR)
    reg_commit = str(reg["registration_commit"])

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = load_verified_texts(manifest, Path(args.texts_cache))
    batches = make_batches(manifest["tasks"])

    # Run 3 independent company lanes in parallel (within each lane, run judges sequentially to be quota-friendly)
    lanes: list[list[str]] = []
    for fam in ("codex", "claude", "agy"):
        js = [j for j in args.judges if JUDGES[j]["family"] == fam]
        if js:
            lanes.append(js)

    def run_lane(js: list[str]) -> list[dict]:
        return [run_one_judge(j, batches, texts, FORECAST_DIR, reg_commit, workers=args.workers_per_judge) for j in js]

    summary = []
    with ThreadPoolExecutor(max_workers=len(lanes)) as ex:
        futs = [ex.submit(run_lane, lane) for lane in lanes]
        for f in as_completed(futs):
            summary.extend(f.result())

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
