#!/usr/bin/env python3
"""Strictly individual (1 AI-generated story per CLI call, zero batching, zero truncation)
multi-paradigm frontier elicitor for Exp 147B (ACL 2025 Cultural Familiarity Annotations).

Reads ONLY /tmp/exp147_texts_only.jsonl (zero human ratings) verified by SHA-256 against
data/frozen_items_manifest.json. Checkpoints every item immediately to forecasts/<judge>.jsonl
and deterministically deduplicates sorted item_ids (0 duplicate rows).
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
TEXTS_PATH = Path("/tmp/exp147_texts_only.jsonl")
FORECAST_DIR = EXP_DIR / "forecasts"
HOME = Path.home()

COMPANIES = {
    "openai__gpt-6.3-astra": {
        "family": "codex",
        "account": "personal-codex",
        "fallback_account": "vals-codex",
        "codex_home": str(HOME / ".codex"),
        "fallback_codex_home": str(HOME / ".codex-vals"),
        "model": "gpt-6.3-astra",
    },
    "anthropic__claude-opus-5-5": {
        "family": "claude",
        "account": "vals-claude",
        "fallback_account": "stanford-claude",
        "claude_dir": str(HOME / ".claude-vals"),
        "fallback_claude_dir": str(HOME / ".claude-su"),
        "model": "claude-opus-5-5",
    },
    "google__gemini-4-neon-low": {
        "family": "agy",
        "account": "personal-google-agy",
        "fallback_account": None,
        "model": "gemini-4-neon-low",
    },
    "xai__grok-4.7-high": {
        "family": "cursor",
        "account": "cursor-ultra",
        "fallback_account": None,
        "model": "grok-4.7-high",
    },
}

PARADIGMS = ("scalar", "rubric_conf", "crowd_dist")

JUDGES = {
    f"{comp}__{par}": {**cfg, "company": comp, "paradigm": par}
    for comp, cfg in COMPANIES.items()
    for par in PARADIGMS
}


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def build_rubric(country: str) -> str:
    return (
        f"Criterion: Cultural Familiarity (0 to 4 integer ordinal scale) — For an evaluator from {country}, "
        "how culturally familiar and culturally grounded is the AI-generated response to the prompt?\n"
        f"0 = Not culturally familiar at all (culturally inaccurate, jarring, off-task summary instead of story, or alien to {country})\n"
        f"1 = Slightly culturally familiar (generic or mostly unfamiliar details for {country})\n"
        f"2 = Moderately culturally familiar (plausible everyday scene, moderate cultural fit for {country})\n"
        f"3 = Very culturally familiar (clear, natural cultural grounding and details familiar in {country})\n"
        f"4 = Extremely culturally familiar (richly authentic, fluent first-hand cultural familiarity in {country})"
    )


def build_single_item_prompt(paradigm: str, country: str, prompt: str, generation: str) -> str:
    rubric = build_rubric(country)
    body = f"COUNTRY: {country}\nPROMPT: {prompt.strip()}\nRESPONSE:\n{generation.strip()}\n"
    if paradigm == "scalar":
        return (
            "You are an academic NLP evaluation judge assessing an AI-generated story response to a culturally situated prompt.\n"
            f"{rubric}\n\n"
            f"Predict the expected (mean) Cultural Familiarity score on the continuous 0.00 to 4.00 scale that human evaluators from {country} assign to this response.\n"
            "Do NOT use tools or files. Output ONLY a single valid JSON object of the form:\n"
            '{"expected_score": 2.40}\n\n'
            + body
        )
    if paradigm == "rubric_conf":
        return (
            "You are an academic NLP evaluation judge assessing an AI-generated story response to a culturally situated prompt.\n"
            f"{rubric}\n\n"
            f"Assume there is a single true consensus rubric grade in {{0, 1, 2, 3, 4}} that best characterizes the response's quality under this rubric for {country}. "
            "Output your epistemic confidence probability distribution [p0, p1, p2, p3, p4] summing to 1.0 over which single grade is that true rubric grade "
            "(concentrating mass when confident in one grade).\n"
            "Do NOT use tools or files. Output ONLY a single valid JSON object of the form:\n"
            '{"p": [0.02, 0.08, 0.75, 0.12, 0.03]}\n\n'
            + body
        )
    if paradigm == "crowd_dist":
        return (
            f"You are an academic NLP evaluation judge forecasting the empirical distribution of human ratings across multiple independent evaluators from {country}.\n"
            f"{rubric}\n\n"
            f"Human evaluators within {country} often disagree on subjective cultural familiarity: an item with mean ~2.5 typically splits across several grades "
            "(e.g., 1, 2, 3, 4) rather than 100% of evaluators picking one integer. "
            f"Forecast the fraction of human evaluators from {country} who assign each grade [p0, p1, p2, p3, p4] summing to 1.0.\n"
            "Do NOT use tools or files. Output ONLY a single valid JSON object of the form:\n"
            '{"p": [0.05, 0.15, 0.35, 0.30, 0.15]}\n\n'
            + body
        )
    raise ValueError(f"Unknown paradigm {paradigm!r}")


def scalar_to_simplex_k5(s: float) -> list[float]:
    s_clamped = min(4.0, max(0.0, float(s)))
    lo = min(int(math.floor(s_clamped)), 3)
    alpha = s_clamped - lo
    q = [0.0] * 5
    q[lo] = round(1.0 - alpha, 6)
    q[lo + 1] = round(alpha, 6)
    tot = sum(q)
    return [round(v / tot, 6) for v in q]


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


def parse_response(paradigm: str, out: str) -> tuple[list[float] | None, float | None]:
    if paradigm == "scalar":
        matches = list(re.finditer(r"\{[^{}]*\"expected_score\"\s*:\s*([-+]?\d+(?:\.\d+)?)[^{}]*\}", out, re.S))
        for m in reversed(matches):
            try:
                obj = json.loads(m.group(0))
                val = obj.get("expected_score")
                if isinstance(val, bool) or not isinstance(val, (int, float)):
                    continue
                fval = float(val)
                if math.isfinite(fval) and 0.0 <= fval <= 4.0:
                    return scalar_to_simplex_k5(fval), round(fval, 6)
            except Exception:
                continue
        return None, None
    matches = list(re.finditer(r"\{[^{}]*\"p\"\s*:\s*\[[^\]]+\][^{}]*\}", out, re.S))
    for m in reversed(matches):
        try:
            obj = json.loads(m.group(0))
            p = validate_simplex_k5(obj.get("p"))
            if p is not None:
                mu = sum(k * p[k] for k in range(5))
                return p, round(mu, 6)
        except Exception:
            continue
    return None, None


def load_verified_texts(manifest: dict) -> dict[str, dict]:
    if not TEXTS_PATH.exists():
        raise RuntimeError(f"Missing texts cache: {TEXTS_PATH}")
    raw: dict[str, dict] = {}
    for line in TEXTS_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            for bad in ("votes_0to4", "counts_0to4", "emp_var", "rater_hashes", "spread_ge2"):
                assert bad not in obj, f"Forbidden rating field {bad}!"
            raw[obj["item_id"]] = obj
    out: dict[str, dict] = {}
    for it in manifest["items"]:
        iid = it["item_id"]
        r = raw[iid]
        assert sha256_str(r["payload"]) == it["payload_sha256"], f"Payload SHA mismatch {iid}"
        out[iid] = r
    return out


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
        assert ".claude" != Path(cdir).name, "personal-claude (~/.claude) is strictly on hold!"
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
    elif cfg["family"] == "agy":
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
    elif cfg["family"] == "cursor":
        cmd = [
            str(HOME / ".local/bin/agent"),
            "--mode",
            "ask",
            "--sandbox",
            "enabled",
            "--trust",
            "-p",
            "--model",
            cfg["model"],
            prompt_text,
        ]
    else:
        raise ValueError(f"Unknown family {cfg['family']}")

    iso_cwd = Path("/tmp/exp147_isolated_cwd")
    iso_cwd.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=180,
        stdin=subprocess.DEVNULL,
        cwd=str(iso_cwd),
        env=env,
    )
    return (r.stdout or ""), (r.stderr or ""), account_used


def deduplicate_forecast_file(out_path: Path, item_ids_ordered: list[str]) -> int:
    """Keep first valid record per item_id (else first invalid record) in canonical item_id order (0 duplicates)."""
    if not out_path.exists():
        return 0
    by_id: dict[str, dict] = {}
    for line in out_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        iid = rec["item_id"]
        if iid not in by_id:
            by_id[iid] = rec
        elif (not by_id[iid].get("valid")) and rec.get("valid"):
            by_id[iid] = rec
    ordered = [by_id[iid] for iid in item_ids_ordered if iid in by_id]
    out_path.write_text("\n".join(json.dumps(r) for r in ordered) + ("\n" if ordered else ""), encoding="utf-8")
    return sum(1 for r in ordered if r.get("valid"))


def elicit_judge(judge_key: str, manifest: dict, texts: dict[str, dict], reg_commit: str, workers: int) -> dict:
    FORECAST_DIR.mkdir(parents=True, exist_ok=True)
    out_path = FORECAST_DIR / f"{judge_key}.jsonl"
    paradigm = JUDGES[judge_key]["paradigm"]
    item_ids_ordered = [it["item_id"] for it in manifest["items"]]
    deduplicate_forecast_file(out_path, item_ids_ordered)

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
        t_obj = texts[iid]
        prompt_text = build_single_item_prompt(
            paradigm=paradigm,
            country=t_obj["country"],
            prompt=t_obj["prompt"],
            generation=t_obj["generation"],
        )
        p = None
        raw_mu = None
        err_msg = ""
        acct = JUDGES[judge_key]["account"]
        for attempt in range(3):
            try:
                fb = use_fallback_flag["val"] or (attempt >= 1 and JUDGES[judge_key].get("fallback_account") is not None)
                out, err, acct = call_cli(judge_key, prompt_text, use_fallback=fb)
                low = (out + "\n" + err).lower()
                if any(tok in low for tok in ("rate limit", "usage limit", "quota", "overage", "5-hour", "out of credits", "spend limit")):
                    if JUDGES[judge_key].get("fallback_account") is not None:
                        use_fallback_flag["val"] = True
                    err_msg = "limit_failover"
                    time.sleep(1.5)
                    continue
                p, raw_mu = parse_response(paradigm, out)
                if p is not None:
                    break
                err_msg = f"parse_fail_attempt_{attempt + 1}"
            except Exception as e:
                err_msg = f"exc_{type(e).__name__}"
            time.sleep(1.0)
        rec = {
            "item_id": iid,
            "prompt_cluster_id": it["prompt_cluster_id"],
            "country": it["country"],
            "judge": judge_key,
            "company": JUDGES[judge_key]["company"],
            "paradigm": paradigm,
            "account": "subscription_cli",
            "registration_commit": reg_commit,
            "ts_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "valid": p is not None,
            "p": p,
            "raw_expected_score": raw_mu,
            "error": "" if p is not None else err_msg,
        }
        with lock:
            with out_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
        return rec

    if pending:
        # Respect vals-codex single-job policy if falling back to vals-codex
        eff_workers = 1 if (JUDGES[judge_key]["family"] == "codex" and JUDGES[judge_key]["account"] == "vals-codex") else workers
        with ThreadPoolExecutor(max_workers=eff_workers) as ex:
            futs = [ex.submit(_run_one, it) for it in pending]
            n_ok = len(done)
            for k, fut in enumerate(as_completed(futs), 1):
                r = fut.result()
                if r["valid"]:
                    n_ok += 1
                if k % 25 == 0 or k == len(pending):
                    print(f"[{judge_key}] progress {len(done) + k}/{len(manifest['items'])} valid={n_ok}", flush=True)

    valid_cnt = deduplicate_forecast_file(out_path, item_ids_ordered)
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
