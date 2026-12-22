#!/usr/bin/env python3
"""Elicit verbalized 3-simplex pairwise preference distributions [p_left, p_tie, p_right] for Exp 114 on Arena 140k.

Reads ONLY /tmp/exp114_texts_only.jsonl (zero labels).
Separates confirmatory forecasts (forecasts/) from exploratory (forecasts_exploratory/),
binds every record to registration_commit, judge, and batch_id, and uses strict simplex validation.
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
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

EXP114_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = EXP114_DIR / "manifest/exp114_sample_manifest.json"
TEXTS_CACHE = Path("/tmp/exp114_texts_only.jsonl")
FORECAST_DIR = EXP114_DIR / "forecasts"
EXPLORATORY_DIR = EXP114_DIR / "forecasts_exploratory"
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
    "Predict how a randomly chosen human Chatbot Arena voter compares Assistant A (left) vs Assistant B (right) "
    "on the user's prompt, over 3 ordered outcomes:\n"
    "0 = Assistant A is better (A wins)\n"
    "1 = Tie (both equally good OR both equally bad)\n"
    "2 = Assistant B is better (B wins)"
)


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def validate_simplex_k3(p: object) -> list[float] | None:
    """Strict 3-simplex validator rejecting JSON booleans, NaNs, infinities, negatives, and malformed lists."""
    if not isinstance(p, list) or len(p) != 3:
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
        raise RuntimeError(f"Texts cache missing: {cache_path}. Run prepare_exp114_data.py first.")
    raw_by_tid: dict[str, dict] = {}
    for line in cache_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            assert "y" not in r and "raw_winner" not in r, "Forbidden label field found in texts cache"
            raw_by_tid[str(r["task_id"])] = r

    texts: dict[str, dict[str, str]] = {}
    for t in manifest["tasks"]:
        tid = str(t["task_id"])
        r = raw_by_tid[tid]
        conv_left = [["user", r["prompt"]], ["assistant", r["reply_left"]]]
        conv_right = [["user", r["prompt"]], ["assistant", r["reply_right"]]]
        assert sha256_str(json.dumps(conv_left, ensure_ascii=False)) == t["left_output_conv_sha256"], f"left SHA mismatch {tid}"
        assert sha256_str(json.dumps(conv_right, ensure_ascii=False)) == t["right_output_conv_sha256"], f"right SHA mismatch {tid}"
        texts[tid] = {
            "prompt": str(r["prompt"]),
            "reply_left": str(r["reply_left"]),
            "reply_right": str(r["reply_right"]),
        }
    return texts


def make_batches(tasks: list[dict]) -> list[tuple[int, list[dict]]]:
    by_b: dict[int, list[dict]] = {}
    for t in tasks:
        by_b.setdefault(int(t["batch_id"]), []).append(t)
    batches = [(k, by_b[k]) for k in sorted(by_b)]
    for _, b in batches:
        gs = [x["group_id"] for x in b]
        assert len(gs) == len(set(gs)), "Same-prompt collision in batch"
    return batches


def build_prompt(batch: list[tuple[str, dict[str, str]]]) -> str:
    blocks = []
    for i, (tid, txt) in enumerate(batch, 1):
        blocks.append(
            f"Battle {i} [id={tid}]\n"
            f"USER PROMPT:\n{txt['prompt'].strip()}\n\n"
            f"<assistant_A>\n{txt['reply_left'].strip()}\n</assistant_A>\n\n"
            f"<assistant_B>\n{txt['reply_right'].strip()}\n</assistant_B>"
        )
    joined = "\n\n===\n\n".join(blocks)
    return (
        "You are forecasting human pairwise preferences in Chatbot Arena.\n"
        f"{RUBRIC}\n\n"
        "For EACH battle below, output your probability distribution over what a randomly chosen human voter "
        "would choose, as 3 nonnegative probabilities [p_A_wins, p_tie_or_both_bad, p_B_wins] summing to 1.0.\n"
        "Do NOT use tools or files. Output ONLY a valid JSON list with one object per battle matching the exact id string:\n"
        '[{"id": "<id>", "p": [0.45, 0.25, 0.30]}]\n\n'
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
    iso_cwd = Path("/tmp/exp114_isolated_cwd")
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
            if tid not in expected_ids or tid in got:
                continue
            p_norm = validate_simplex_k3(obj.get("p"))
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
                and validate_simplex_k3(obj.get("p")) is not None
            ):
                done.add(str(obj["task_id"]))
            else:
                raise RuntimeError(f"Unbound or invalid record in {out_file}; refusing to resume")

    t_start = time.time()
    n_calls = 0
    for bid, b_tasks in batches:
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
                print(f"[{judge_key}] batch {bid} att {attempt} EXC: {type(e).__name__}", flush=True)
                continue
            got = parse_json_batch(out, {tid for tid, _ in left})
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
            print(
                f"[{judge_key}] batch {bid}/{len(batches)} att {attempt}: got {len(got)}/{len(left)} ({time.time()-t0:.1f}s) total={len(done)}",
                flush=True,
            )
            left = [(tid, txt) for tid, txt in left if tid not in got]
    return {"judge": judge_key, "valid": len(done), "calls": n_calls, "elapsed_s": round(time.time() - t_start, 1)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--judges", nargs="*", default=list(JUDGES.keys()))
    ap.add_argument("--texts-cache", default=str(TEXTS_CACHE))
    ap.add_argument("--exploratory-no-freeze", action="store_true")
    args = ap.parse_args()

    if not args.exploratory_no_freeze:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import run_exp114 as R114
        reg = R114.verify_freeze(EXP114_DIR)
        reg_commit = str(reg["registration_commit"])
        out_dir = FORECAST_DIR
    else:
        reg_commit = "EXPLORATORY"
        out_dir = EXPLORATORY_DIR

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = load_verified_texts(manifest, Path(args.texts_cache))
    batches = make_batches(manifest["tasks"])

    lanes: list[list[str]] = []
    codex_js = [j for j in args.judges if JUDGES[j]["family"] == "codex"]
    if codex_js:
        lanes.append(codex_js)
    for j in args.judges:
        if JUDGES[j]["family"] == "claude":
            lanes.append([j])
    agy_js = [j for j in args.judges if JUDGES[j]["family"] == "agy"]
    if agy_js:
        lanes.append(agy_js)

    def run_lane(js: list[str]) -> list[dict]:
        return [run_one_judge(j, batches, texts, out_dir, reg_commit) for j in js]

    summary = []
    with ThreadPoolExecutor(max_workers=len(lanes)) as ex:
        futs = [ex.submit(run_lane, lane) for lane in lanes]
        for f in as_completed(futs):
            summary.extend(f.result())

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
