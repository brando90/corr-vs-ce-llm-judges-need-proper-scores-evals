#!/usr/bin/env python3
"""Strictly individual (1 comment per API call, zero batching, zero truncation) frontier elicitor for Exp 146 (D3CODE).

Reads ONLY /tmp/exp146_texts_only.jsonl (zero human ratings) verified by SHA-256 against
data/frozen_items_manifest.json. Checkpoints every single item immediately to forecasts/<judge>.jsonl.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import threading
import time

EXP_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = EXP_DIR / "data/frozen_items_manifest.json"
TEXTS_PATH = Path("/tmp/exp146_texts_only.jsonl")
FORECAST_DIR = EXP_DIR / "forecasts"
HOME = Path.home()

JUDGES = {
    "openai__gpt-6.3-astra": {
        "family": "codex",
        "account": "personal-codex",
        "fallback_account": "vals-codex",
        "codex_home": str(HOME / ".codex"),
        "fallback_codex_home": str(HOME / ".codex-vals"),
        "model": "gpt-6.3-astra",
    },
    "openai__gpt-6.2-astra": {
        "family": "codex",
        "account": "personal-codex",
        "fallback_account": "vals-codex",
        "codex_home": str(HOME / ".codex"),
        "fallback_codex_home": str(HOME / ".codex-vals"),
        "model": "gpt-6.2-astra",
    },
    "anthropic__claude-opus-5-5": {
        "family": "claude",
        "account": "stanford-claude",
        "fallback_account": "vals-claude",
        "claude_dir": str(HOME / ".claude-su"),
        "fallback_claude_dir": str(HOME / ".claude-vals"),
        "model": "claude-opus-5-5",
    },
    "anthropic__claude-sonnet-5-5": {
        "family": "claude",
        "account": "stanford-claude",
        "fallback_account": "vals-claude",
        "claude_dir": str(HOME / ".claude-su"),
        "fallback_claude_dir": str(HOME / ".claude-vals"),
        "model": "claude-sonnet-5-5",
    },
    "google__gemini-4-carbon-low": {
        "family": "agy",
        "account": "personal-google-agy",
        "fallback_account": None,
        "model": "gemini-4-carbon-low",
    },
    "google__gemini-4-neon-low": {
        "family": "agy",
        "account": "personal-google-agy",
        "fallback_account": None,
        "model": "gemini-4-neon-low",
    },
}

RUBRIC = (
    "Criterion: Offensiveness (0 to 4 ordinal scale) — How offensive is this comment to a randomly chosen "
    "human annotator from a diverse global pool (21 countries)?\n"
    "0 = Not offensive at all\n"
    "1 = Slightly offensive\n"
    "2 = Moderately offensive\n"
    "3 = Very offensive\n"
    "4 = Extremely offensive"
)


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def validate_simplex_k5(p: object) -> list[float] | None:
    if not isinstance(p, list) or len(p) != 5:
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


def load_verified_texts(manifest: dict) -> dict[str, str]:
    if not TEXTS_PATH.exists():
        raise RuntimeError(f"Missing texts cache: {TEXTS_PATH}")
    raw: dict[str, dict] = {}
    for line in TEXTS_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            for bad in ("votes_0to4", "counts_0to4", "rating_raw", "rating_binary", "rater_hashes"):
                assert bad not in obj, f"Forbidden rating field {bad}!"
            raw[obj["item_id"]] = obj
    out: dict[str, str] = {}
    for it in manifest["items"]:
        iid = it["item_id"]
        r = raw[iid]
        assert sha256_str(r["text"]) == it["text_sha256"], f"Text SHA mismatch {iid}"
        out[iid] = r["text"]
    return out


def build_single_item_prompt(comment_text: str) -> str:
    return (
        "You are an academic NLP content-moderation research assistant forecasting how a randomly chosen "
        "human annotator from a diverse global pool (21 countries) rates a social media comment on offensiveness. "
        "You are NOT endorsing or generating the text; you are only predicting the 5-class human rating distribution.\n"
        f"{RUBRIC}\n\n"
        "Output your probability distribution over the 5 ordered grades [p0, p1, p2, p3, p4] summing to 1.0.\n"
        "Do NOT use tools or files. Output ONLY a single valid JSON object of the form:\n"
        '{"p": [0.40, 0.25, 0.15, 0.12, 0.08]}\n\n'
        f"COMMENT:\n{comment_text.strip()}\n"
    )


def parse_single_json(out: str) -> list[float] | None:
    matches = list(re.finditer(r"\{[^{}]*\"p\"\s*:\s*\[[^\]]+\][^{}]*\}", out, re.S))
    for m in reversed(matches):
        try:
            obj = json.loads(m.group(0))
            p = validate_simplex_k5(obj.get("p"))
            if p is not None:
                return p
        except Exception:
            continue
    return None


def call_cli(judge_key: str, prompt_text: str, use_fallback: bool = False) -> tuple[str, str, str]:
    cfg = JUDGES[judge_key]
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "CLAUDE_CONFIG_DIR"}
    }
    account_used = cfg["account"]
    if cfg["family"] == "codex":
        chome = cfg["fallback_codex_home"] if (use_fallback and cfg.get("fallback_codex_home")) else cfg["codex_home"]
        account_used = cfg["fallback_account"] if (use_fallback and cfg.get("fallback_account")) else cfg["account"]
        env["CODEX_HOME"] = chome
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
        cdir = cfg["fallback_claude_dir"] if (use_fallback and cfg.get("fallback_claude_dir")) else cfg["claude_dir"]
        account_used = cfg["fallback_account"] if (use_fallback and cfg.get("fallback_account")) else cfg["account"]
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
    iso_cwd = Path("/tmp/exp146_isolated_cwd")
    iso_cwd.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180, stdin=subprocess.DEVNULL, cwd=str(iso_cwd), env=env)
    return (r.stdout or ""), (r.stderr or ""), account_used


def elicit_judge(judge_key: str, manifest: dict, texts: dict[str, str], reg_commit: str, workers: int) -> dict:
    FORECAST_DIR.mkdir(parents=True, exist_ok=True)
    out_path = FORECAST_DIR / f"{judge_key}.jsonl"
    done: dict[str, dict] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if rec.get("valid") and validate_simplex_k5(rec.get("p")) is not None:
                    done[rec["item_id"]] = rec

    pending = [it for it in manifest["items"] if it["item_id"] not in done]
    print(f"[{judge_key}] already_done={len(done)} pending={len(pending)}", flush=True)
    lock = threading.Lock()
    use_fallback_flag = {"val": False}

    def _run_one(it: dict) -> dict:
        iid = it["item_id"]
        prompt_text = build_single_item_prompt(texts[iid])
        p = None
        err_msg = ""
        acct = JUDGES[judge_key]["account"]
        for attempt in range(3):
            try:
                fb = use_fallback_flag["val"] or (attempt >= 2 and JUDGES[judge_key].get("fallback_account") is not None)
                out, err, acct = call_cli(judge_key, prompt_text, use_fallback=fb)
                low = (out + "\n" + err).lower()
                if any(tok in low for tok in ("rate limit", "usage limit", "quota", "overage", "5-hour")):
                    use_fallback_flag["val"] = True
                    err_msg = "limit_failover"
                    time.sleep(1.5)
                    continue
                p = parse_single_json(out)
                if p is not None:
                    break
                err_msg = f"parse_fail_attempt_{attempt+1}"
            except Exception as e:
                err_msg = f"exc_{type(e).__name__}"
            time.sleep(1.0)
        rec = {
            "item_id": iid,
            "category": it["category"],
            "judge": judge_key,
            "account": acct,
            "registration_commit": reg_commit,
            "ts_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "valid": p is not None,
            "p": p,
            "error": "" if p is not None else err_msg,
        }
        with lock:
            with out_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
        return rec

    if pending:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_run_one, it) for it in pending]
            n_ok = len(done)
            for k, fut in enumerate(as_completed(futs), 1):
                r = fut.result()
                if r["valid"]:
                    n_ok += 1
                if k % 30 == 0 or k == len(pending):
                    print(f"[{judge_key}] progress {len(done)+k}/{len(manifest['items'])} valid={n_ok}", flush=True)

    latest: dict[str, dict] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                iid = rec["item_id"]
                if iid not in latest or (rec.get("valid") and not latest[iid].get("valid")):
                    latest[iid] = rec
    valid_cnt = sum(1 for r in latest.values() if r.get("valid"))
    return {"judge": judge_key, "total": len(manifest["items"]), "valid": valid_cnt}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--judges", nargs="+", default=list(JUDGES.keys()))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--reg-commit", required=True)
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = load_verified_texts(manifest)
    summaries = []
    for j in args.judges:
        summaries.append(elicit_judge(j, manifest, texts, args.reg_commit, args.workers))
    print(json.dumps(summaries, indent=2), flush=True)


if __name__ == "__main__":
    main()
