#!/usr/bin/env python3
"""Exp 114b (POST HOC EXPLORATORY 3-COMPANY FRONTIER-5 SENSITIVITY):
Completes anthropic__claude-opus-5-5's missing Arena 140k items in smaller sub-batches (6 battles/batch,
--setting-sources "") into exp114b_frontier5_sensitivity/ WITHOUT touching frozen Exp 114 files or forecasts/.
Then scores the 3-company Frontier-5 pool (OpenAI + Anthropic + Google) using run_exp114.py's exact scorer.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

EXP114_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = EXP114_DIR / "exp114b_frontier5_sensitivity"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import elicit_frontier_exp114 as E114  # noqa: E402
import run_exp114 as R114  # noqa: E402


def call_claude_isolated(prompt_text: str) -> str:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "CLAUDE_CONFIG_DIR"}
    }
    cmd = [
        str(Path.home() / ".local/bin/claude"),
        "--dangerously-skip-permissions",
        "--model",
        "claude-opus-5-5",
        "--effort",
        "low",
        "--tools",
        "",
        "--setting-sources",
        "",
        "-p",
        prompt_text,
    ]
    iso = Path("/tmp/exp114_isolated_cwd")
    iso.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=240, stdin=subprocess.DEVNULL, cwd=str(iso), env=env)
    return (r.stdout or "") + "\n" + (r.stderr or "")


def elicit_missing(batch_size: int = 6) -> Path:
    reg = R114.verify_freeze(EXP114_DIR)
    reg_commit = str(reg["registration_commit"])
    manifest = json.loads(E114.MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = E114.load_verified_texts(manifest, E114.TEXTS_CACHE)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    complete_p = OUT_DIR / "anthropic__claude-opus-5-5_complete.jsonl"

    # Seed from frozen forecasts/anthropic__claude-opus-5-5.jsonl (read-only) + any existing complete_p
    got: dict[str, dict] = {}
    for src in (EXP114_DIR / "forecasts/anthropic__claude-opus-5-5.jsonl", complete_p):
        if src.exists():
            for line in src.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                tid = str(obj["task_id"])
                if tid not in got and E114.validate_simplex_k3(obj.get("p")) is not None:
                    got[tid] = obj

    # Write deduplicated seed
    with complete_p.open("w", encoding="utf-8") as fh:
        for obj in got.values():
            fh.write(json.dumps(obj) + "\n")

    missing = [t for t in manifest["tasks"] if t["task_id"] not in got]
    print(f"[Exp 114b] Seeded {len(got)}/540; eliciting {len(missing)} missing items in batches of {batch_size}", flush=True)
    for i in range(0, len(missing), batch_size):
        chunk = missing[i : i + batch_size]
        left = [(t["task_id"], texts[t["task_id"]]) for t in chunk]
        bid_map = {t["task_id"]: int(t["batch_id"]) for t in chunk}
        for att in range(2):
            if not left:
                break
            t0 = time.time()
            try:
                out = call_claude_isolated(E114.build_prompt(left))
            except Exception as e:
                print(f"[Exp 114b] chunk {i//batch_size} att {att} EXC: {type(e).__name__}", flush=True)
                continue
            parsed = E114.parse_json_batch(out, {tid for tid, _ in left})
            with complete_p.open("a", encoding="utf-8") as fh:
                for tid, _ in left:
                    if tid in parsed and tid not in got:
                        rec = {
                            "task_id": tid,
                            "judge": "anthropic__claude-opus-5-5",
                            "batch_id": bid_map[tid],
                            "registration_commit": reg_commit,
                            "p": parsed[tid],
                            "attempt": att,
                            "source": "exp114b_posthoc_completion",
                        }
                        fh.write(json.dumps(rec) + "\n")
                        got[tid] = rec
            print(f"[Exp 114b] chunk {i//batch_size} att {att}: got {len(parsed)}/{len(left)} ({time.time()-t0:.1f}s) total={len(got)}/540", flush=True)
            left = [(tid, txt) for tid, txt in left if tid not in parsed]
    return complete_p


def score_frontier5() -> None:
    reg = R114.verify_freeze(EXP114_DIR)
    reg_commit = str(reg["registration_commit"])
    manifest = json.loads(E114.MANIFEST_PATH.read_text(encoding="utf-8"))
    audit = json.loads(R114.AUDIT_PATH.read_text(encoding="utf-8"))

    # Load verified labels
    raw_by_tid = {}
    for line in R114.LABELS_CACHE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            raw_by_tid[str(r["task_id"])] = r
    tasks = [
        {"task_id": str(t["task_id"]), "group_id": str(t["group_id"]), "y": int(raw_by_tid[str(t["task_id"])]["y"]), "raw_winner": str(raw_by_tid[str(t["task_id"])]["raw_winner"])}
        for t in manifest["tasks"]
    ]
    y = np.array([t["y"] for t in tasks], dtype=np.int64)
    h = np.eye(3, dtype=np.float64)[y]

    f5_judges = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-opus-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    q_list = []
    valid_counts = {}
    for j in f5_judges:
        fp = (OUT_DIR / "anthropic__claude-opus-5-5_complete.jsonl") if j == "anthropic__claude-opus-5-5" else (EXP114_DIR / "forecasts" / f"{j}.jsonl")
        preds = {}
        for line in fp.read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                pv = R114.validate_simplex_k3(obj.get("p"))
                if pv is not None and str(obj["task_id"]) not in preds:
                    preds[str(obj["task_id"])] = pv
        valid_counts[j] = len(preds)
        assert len(preds) / len(tasks) >= 0.95, f"{j} below 95%: {len(preds)}/540"
        mat = np.array([preds.get(t["task_id"], [1.0 / 3.0] * 3) for t in tasks], dtype=np.float64)
        q_list.append(R114.floor_renorm(mat))

    Q = np.stack(q_list, axis=0)
    judge_rows, ref = R114.compute_judge_table(f5_judges, Q, y, h)
    dom = R114.compute_joint_dominance(Q, y, h)
    res = R114.run_bootstrap_block(Q, y, h, budgets=(25, 50, 100, 200), reps=1000, splits=50, seed=202612114, run_recal_cv=True)
    p100 = res["primary_as_is"]["100"]
    verdict = R114.apply_verdict(p100["vs_spearman_nrps_sp"], p100["vs_pearson_nrps_sp"])

    out = {
        "schema_version": "exp114b-posthoc-frontier5-v1",
        "status": "POST_HOC_EXPLORATORY_SENSITIVITY",
        "frozen_exp114_registration_commit": reg_commit,
        "frozen_exp114_intact": True,
        "headline_verdict_n100": verdict,
        "joint_dominance_frac": dom,
        "valid_counts": valid_counts,
        "reference": ref,
        "judges": judge_rows,
        "primary_as_is": res["primary_as_is"],
        "val_filtered_above_base": res["val_filtered_above_base"],
        "secondary_agreement_n100": res["secondary_agreement_n100"],
        "secondary_downstream_n100": res["secondary_downstream_n100"],
        "secondary_recal_n100": res["secondary_recal_n100"],
        "pick_shares_n100": {sel: {f5_judges[i]: sh for i, sh in enumerate(arr)} for sel, arr in res["pick_shares_n100"].items()},
    }
    (OUT_DIR / "exp114b_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"EXP 114b (POST HOC Frontier-5, 3 cos.) VERDICT: {verdict}")
    print(f"  Judges > base: {ref['n_judges_above_base']}/5, dom: {100*dom:.2f}%")
    print(f"  vs Sp: {p100['vs_spearman_nrps_sp']['mean']:+.2f} [{p100['vs_spearman_nrps_sp']['lo']:+.2f}, {p100['vs_spearman_nrps_sp']['hi']:+.2f}] (p_Holm={p100['vs_spearman_nrps_sp']['p_holm']:.4f})")
    print(f"  vs Pe: {p100['vs_pearson_nrps_sp']['mean']:+.2f} [{p100['vs_pearson_nrps_sp']['lo']:+.2f}, {p100['vs_pearson_nrps_sp']['hi']:+.2f}] (p_Holm={p100['vs_pearson_nrps_sp']['p_holm']:.4f})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--elicit-only", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()
    if not args.score_only:
        elicit_missing(batch_size=6)
    if not args.elicit_only:
        score_frontier5()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
